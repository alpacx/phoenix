"""Replay a private F.Cu coupon and measure the fixed U2.N3 via barrier."""
from collections import Counter
import hashlib
import json
from math import dist
from time import perf_counter
import re
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

started = perf_counter()
source, output = (Path(arg).resolve() for arg in sys.argv[1:])
assert not output.is_relative_to(source), "Use a separate directory for the coupons"
board_name = "phy-joint.kicad_pcb"
source_board = source / board_name
assert hashlib.sha256(source_board.read_bytes()).hexdigest() == (
    "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
)
# The northern via pair controls the section even when the GND bend moves.
trials = {"north-return-repose": (.20, [(27.2, 9.40), (26.56, 9.34), (26.15, 9.45)])}
return_first = "4b67ec30-dfa3-4a0f-85b0-62f895396c9d"
return_second = "e4511c05-dd81-4d7d-a792-1d0a339463f2"
return_bend = (26.87, 9.625)
for name, (width, bends) in trials.items():
    folder = output / name
    folder.mkdir(parents=True, exist_ok=True)
    for project_file in ("phy-joint.kicad_pro", "phy-joint.kicad_dru"):
        shutil.copyfile(source / project_file, folder / project_file)
    libraries = (source / "fp-lib-table").read_text()
    (folder / "fp-lib-table").write_text(libraries.replace("${KIPRJMOD}", str(source)))
    board = pcb.LoadBoard(str(source_board))
    tracks = {track.m_Uuid.AsString(): track for track in board.GetTracks()}
    # Keep both ends and both original segment UUIDs.
    bend = pcb.VECTOR2I(*(pcb.FromMM(value) for value in return_bend))
    assert tracks[return_first].GetStart() == tracks[return_second].GetEnd()
    tracks[return_first].SetStart(bend)
    tracks[return_second].SetEnd(bend)
    first = board.FindFootprintByReference("U2").FindPadByNumber("N3")
    last = tracks["1b2f1596-cc97-4241-bc34-8b011ae4042d"]
    assert first.GetNetname() == last.GetNetname() == "+1V1_LPDDR4"
    points = [first.GetPosition(), *(
        pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y)) for x, y in bends
    ), last.GetStart()]
    for point in points:
        x, y = pcb.ToMM(point.x), pcb.ToMM(point.y)
        radius = width / 2
        assert 25.55 <= x - radius <= x + radius <= 27.45
        assert 8.85 <= y - radius <= y + radius <= 10.55
    allocated = {}
    for index, (start, end) in enumerate(zip(points, points[1:])):
        track = pcb.PCB_TRACK(board)
        track.SetNet(first.GetNet())
        track.SetLayer(pcb.F_Cu)
        track.SetWidth(pcb.FromMM(width))
        track.SetStart(start)
        track.SetEnd(end)
        board.Add(track)
        allocated[track.m_Uuid.AsString()] = str(
            uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/MEM-N3-RETURN-A1B-MAC/{name}/{index}")
        )
    pcb.SaveBoard(str(folder / board_name), board)

    saved = folder / board_name
    saved.write_text(re.sub("|".join(allocated), lambda match: allocated[match[0]], saved.read_text()))
    pcb.SaveBoard(str(saved), pcb.LoadBoard(str(saved)))

layout = source.parents[1]
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, write_combined_layout

manifest = json.loads((layout / "layout-c1612-r1503.json").read_text())
shared_parent = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
selector_pcb = selector / board_name

def signatures(report):
    return Counter((
        v["type"], v["severity"],
        tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in v["items"])),
    ) for v in report["violations"])

def open_signatures(report):
    return {
        tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in marker["items"]))
        for marker in report["unconnected_items"]
    }

def drc(board_path, report, *, refill=False):
    options = ["--refill-zones", "--save-board"] if refill else []
    subprocess.run([CLI, "pcb", "drc", *options, "--format", "json", "-o", str(report), str(board_path)],
                   capture_output=True, check=True)
    return json.loads(report.read_text())

def pad(board, key):
    ref, number = key.split(".")
    return board.FindFootprintByReference(ref).FindPadByNumber(number)

def group(board, key):
    return {item.m_Uuid.AsString() for item in board.GetConnectivity().GetConnectedItems(pad(board, key))}

def connected(board, first, second):
    return pad(board, second).m_Uuid.AsString() in group(board, first)

def ground(board, layer):
    copper = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            copper.BooleanAdd(zone.GetFilledPolysList(layer))
    return copper

def reloaded_refill(board_path, folder):
    folder.mkdir()
    for name in (board_name, "phy-joint.kicad_pro", "phy-joint.kicad_dru"):
        shutil.copyfile(board_path.parent / name, folder / name)
    libraries = (source / "fp-lib-table").read_text()
    (folder / "fp-lib-table").write_text(libraries.replace("${KIPRJMOD}", str(source)))
    report = drc(folder / board_name, folder / "drc.json", refill=True)
    return pcb.LoadBoard(str(folder / board_name)), report

def ground_delta(before, after):
    result = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        old, new = ground(before, layer), ground(after, layer)
        assert old.Area() > 0 and new.Area() > 0
        lost, gained = pcb.SHAPE_POLY_SET(old), pcb.SHAPE_POLY_SET(new)
        lost.BooleanSubtract(new)
        gained.BooleanSubtract(old)
        result[before.GetLayerName(layer)] = {
            "lost_mm2": lost.Area() / 1e12, "gained_mm2": gained.Area() / 1e12
        }
    return result

baseline = drc(source_board, output / "base.json")
parent = pcb.LoadBoard(str(source_board))
parent.BuildConnectivity()
assert not connected(parent, "U2.N3", "L403.2")
assert "1b2f1596-cc97-4241-bc34-8b011ae4042d" in group(parent, "L403.2")
refilled_parent, refilled_baseline = reloaded_refill(source_board, output / "refill-base")
assert len(baseline["unconnected_items"]) == 287
evidence = {"parent_n3_to_l403_2": connected(parent, "U2.N3", "L403.2"), "parent_sha256": manifest["sha256"], "parent_opens": 287, "parent_drc": 121, "trials": {}}
assert sum(signatures(baseline).values()) == 121
from make_join_checkpoint import copper
parent_tracks = copper(parent)
for name in trials:
    folder = output / name
    saved = folder / board_name
    report = drc(saved, folder / "drc.json")
    board = pcb.LoadBoard(str(saved))
    board.BuildConnectivity()
    for a, b in manifest["verified_pairs"]:
        assert connected(board, a, b), (a, b)
    assert connected(board, "U2.N3", "L403.2")
    new_tracks = copper(board)
    assert {key for key, value in parent_tracks.items() if new_tracks[key] != value} == {return_first, return_second}
    added = sorted(new_tracks.keys() - parent_tracks.keys())
    assert len(added) == len(trials[name][1]) + 1
    assert all(new_tracks[key][:3] == ("track", "+1V1_LPDDR4", pcb.F_Cu) for key in added)
    added_ids = set(added)
    route = [t for t in board.GetTracks() if t.m_Uuid.AsString() in added_ids]
    plane = ground(board, pcb.In1_Cu)
    covered, samples = 0, 0
    for track in route:
        start, end = track.GetStart(), track.GetEnd()
        steps = max(1, round(pcb.ToMM(track.GetLength()) / .01))
        for index in range(steps + 1):
            fraction = index / steps
            sample = pcb.VECTOR2I(
                round(start.x + fraction * (end.x - start.x)),
                round(start.y + fraction * (end.y - start.y)),
            )
            covered += plane.Contains(sample)
            samples += 1
    returns = ground_delta(parent, board)
    refilled_board, refilled_report = reloaded_refill(saved, folder / "refill")
    refilled_board.BuildConnectivity()
    for first, last in [*manifest["verified_pairs"], ["U2.N3", "L403.2"]]:
        assert connected(refilled_board, first, last), (first, last)
    refilled_returns = ground_delta(refilled_parent, refilled_board)
    a1_via = "7365480a-4f7a-4c8d-8879-f9bf121f7642"
    assert a1_via in group(refilled_parent, "U2.P2") & group(refilled_board, "U2.P2")
    assert connected(refilled_board, "U2.N2", "U4.69")
    assert all(key in group(refilled_board, "U4.69") for key in (return_first, return_second))
    assert signatures(refilled_baseline) == signatures(baseline)
    assert len(refilled_baseline["unconnected_items"]) == len(baseline["unconnected_items"])
    evidence["baseline_refill_marker_changes"] = {
        "removed": sorted(open_signatures(baseline) - open_signatures(refilled_baseline)),
        "added": sorted(open_signatures(refilled_baseline) - open_signatures(baseline)),
    }
    refilled_removed = sorted(open_signatures(refilled_baseline) - open_signatures(refilled_report))
    refilled_added = sorted(open_signatures(refilled_report) - open_signatures(refilled_baseline))
    usb = folder / "usb"
    usb.mkdir(exist_ok=True)
    for project_file in ("phy-joint.kicad_pro", "phy-joint.kicad_dru"):
        shutil.copyfile(selector / project_file, usb / project_file)
    (usb / "fp-lib-table").write_text((selector / "fp-lib-table").read_text().replace("${KIPRJMOD}", str(selector)))
    write_combined_layout(shared_parent, saved, selector_pcb, usb / board_name)
    combined = pcb.LoadBoard(str(usb / board_name))
    check_connectivity(combined, [*manifest["verified_pairs"], ["U2.N3", "L403.2"]])
    delta = signatures(report) - signatures(baseline)
    old_signatures = signatures(baseline) & signatures(report)
    violations = []
    for violation in report["violations"]:
        key, = signatures({"violations": [violation]})
        if delta[key]:
            delta[key] -= 1
            violation["items"].sort(key=lambda item: (item["uuid"], item["pos"]["x"], item["pos"]["y"]))
            violations.append(violation)
    violations.sort(key=lambda violation: json.dumps(violation, sort_keys=True))
    target = tuple(sorted((
        (pad(parent, "U2.N3").m_Uuid.AsString(), 27.2, 9.975),
        ("1b2f1596-cc97-4241-bc34-8b011ae4042d", 25.725, 9.45),
    )))
    assert target in open_signatures(baseline)
    removed_target = target in open_signatures(baseline) - open_signatures(report)
    length = sum(pcb.ToMM(t.GetLength()) for t in route)
    # First-order resistance of the added copper only, at 20 C.
    resistance = 1.724e-8 * length * 1e-3 / (trials[name][0] * 1e-3 * 35e-6)
    evidence["trials"][name] = {
        "target_marker": target,
        "removed_target_marker": removed_target,
        "sha256": hashlib.sha256(saved.read_bytes()).hexdigest(),
        "added_copper": {key: new_tracks[key] for key in added},
        "length_mm": length,
        "width_mm": trials[name][0],
        "resistance_mohm_at_35um_20C": resistance * 1e3,
        "open_joins": len(report["unconnected_items"]),
        "retained_drc_signatures": sum(old_signatures.values()),
        "missing_drc_signatures": list((signatures(baseline) - signatures(report)).elements()),
        "added_drc": violations,
        "previous_pairs": len(manifest["verified_pairs"]),
        "n3_to_l403_2": connected(board, "U2.N3", "L403.2"),
        "usb_selector_pairs": 4,
        "saved_ground_plane_delta": returns,
        "refilled_ground_plane_delta": refilled_returns,
        "refilled_removed_open_markers": refilled_removed,
        "refilled_added_open_markers": refilled_added,
        "a1b_p2_to_existing_via": True,
        "n2_and_reposed_return_to_u4_69": True,
        "refilled_open_joins": len(refilled_report["unconnected_items"]),
        "refilled_base_open_joins": len(refilled_baseline["unconnected_items"]),
        "refilled_added_drc": sorted((signatures(refilled_report) - signatures(refilled_baseline)).elements()),
        "refilled_missing_drc": sorted((signatures(refilled_baseline) - signatures(refilled_report)).elements()),
        "new_route_in1_centerline_covered": covered,
        "new_route_in1_centerline_samples": samples,
    }
# Even using the most permissive experimental spacing on both sides,
# the three fixed annuli exclude a continuous centerline across the window.
via_ids = (
    "090d6f11-44bc-4144-8612-c6686cf9afce",
    "2fd7295f-de1f-464e-9d2d-8de1d940ad8a",
    "7365480a-4f7a-4c8d-8879-f9bf121f7642",
)
tracks = {track.m_Uuid.AsString(): track for track in refilled_parent.GetTracks()}
circles = []
for key in via_ids:
    via = tracks[key]
    position = via.GetPosition()
    circles.append({
        "uuid": key,
        "net": via.GetNetname(),
        "xy_mm": [pcb.ToMM(position.x), pcb.ToMM(position.y)],
        "land_mm": pcb.ToMM(via.GetWidth(pcb.F_Cu)),
        "drill_mm": pcb.ToMM(via.GetDrillValue()),
    })
gaps = [
    dist(a["xy_mm"], b["xy_mm"]) - (a["land_mm"] + b["land_mm"]) / 2
    for a, b in zip(circles, circles[1:])
]
raw_required = .20 + 2 * .0762
edge_gaps = [
    circles[0]["xy_mm"][1] - circles[0]["land_mm"] / 2 - 8.85,
    10.55 - circles[-1]["xy_mm"][1] - circles[-1]["land_mm"] / 2,
]
assert all(gap < raw_required for gap in gaps)
assert all(gap < .20 + .0762 for gap in edge_gaps)
assert circles[0]["xy_mm"][0] > 25.725 and circles[-1]["xy_mm"][0] < 27.2
evidence["fixed_barrier"] = {
    "vias": circles,
    "raw_copper_gaps_mm": gaps,
    "north_and_south_edge_gaps_mm": edge_gaps,
    "required_between_obstacles_mm": raw_required,
    "required_at_window_edge_mm": .20 + .0762,
}
evidence["admissible_closures"] = 0
evidence["adopted_closures"] = 0
print(f"Replay elapsed: {perf_counter() - started:.2f} s", file=sys.stderr)
print(json.dumps(evidence, indent=2), flush=True)
