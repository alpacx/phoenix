"""Replay three native F.Cu coupons against the adopted LCSC checkpoint."""
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

source, output = (Path(arg).resolve() for arg in sys.argv[1:])
assert not output.is_relative_to(source), "Use a separate directory for the coupons"
board_name = "phy-joint.kicad_pcb"
source_board = source / board_name
assert hashlib.sha256(source_board.read_bytes()).hexdigest() == (
    "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
)
trials = {
    "direct": (.20, []),
    "south-offset": (.20, [(26.825, 10.35), (26.625, 10.35)]),
    "north-offset": (.20, [(27.20, 9.40), (26.825, 9.025), (26.15, 9.025)]),
}
for name, (width, bends) in trials.items():
    folder = output / name
    folder.mkdir(parents=True, exist_ok=True)
    for project_file in ("phy-joint.kicad_pro", "phy-joint.kicad_dru"):
        shutil.copyfile(source / project_file, folder / project_file)
    libraries = (source / "fp-lib-table").read_text()
    (folder / "fp-lib-table").write_text(libraries.replace("${KIPRJMOD}", str(source)))
    board = pcb.LoadBoard(str(source_board))
    tracks = {track.m_Uuid.AsString(): track for track in board.GetTracks()}
    first = board.FindFootprintByReference("U2").FindPadByNumber("N3")
    last = tracks["1b2f1596-cc97-4241-bc34-8b011ae4042d"]
    assert first.GetNetname() == last.GetNetname() == "+1V1_LPDDR4"
    points = [first.GetPosition(), *(
        pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y)) for x, y in bends
    ), last.GetStart()]
    for point in points:
        x, y = pcb.ToMM(point.x), pcb.ToMM(point.y)
        radius = width / 2
        assert 25.55 <= x - radius <= x + radius <= 28.85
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
            uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/MEM-U2-N3-RAIL-MAC/{name}/{index}")
        )
    pcb.SaveBoard(str(folder / board_name), board)

    saved = folder / board_name
    saved.write_text(re.sub("|".join(allocated), lambda match: allocated[match[0]], saved.read_text()))
    pcb.SaveBoard(str(saved), pcb.LoadBoard(str(saved)))

layout = source.parents[1]
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, write_combined_layout

manifest = json.loads((layout / "layout-eth-cfg-ext-lcsc.json").read_text())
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
assert len(baseline["unconnected_items"]) == 289
evidence = {"parent_n3_to_l403_2": connected(parent, "U2.N3", "L403.2"), "parent_sha256": manifest["sha256"], "parent_opens": 289, "parent_drc": 121, "trials": {}}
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
    assert all(new_tracks[key] == value for key, value in parent_tracks.items())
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
        "refilled_open_joins": len(refilled_report["unconnected_items"]),
        "refilled_base_open_joins": len(refilled_baseline["unconnected_items"]),
        "refilled_added_drc": sorted((signatures(refilled_report) - signatures(refilled_baseline)).elements()),
        "refilled_missing_drc": sorted((signatures(refilled_baseline) - signatures(refilled_report)).elements()),
        "new_route_in1_centerline_covered": covered,
        "new_route_in1_centerline_samples": samples,
    }
print(json.dumps(evidence, indent=2), flush=True)
