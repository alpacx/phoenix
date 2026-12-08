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
board_name = "phy-joint.kicad_pcb"
source_board = source / board_name
assert hashlib.sha256(source_board.read_bytes()).hexdigest() == (
    "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
)
trials = {
    "direct": (.20, []),
    "east": (.20, [(26.95, 11.925), (27.2, 12.175)]),
    "west": (.20, [(26.4, 12.225), (26.75, 12.575)]),
}
for name, (width, bends) in trials.items():
    folder = output / name
    folder.mkdir(parents=True, exist_ok=True)
    for project_file in ("phy-joint.kicad_pro", "phy-joint.kicad_dru"):
        shutil.copyfile(source / project_file, folder / project_file)
    libraries = (source / "fp-lib-table").read_text()
    (folder / "fp-lib-table").write_text(libraries.replace("${KIPRJMOD}", str(source)))
    board = pcb.LoadBoard(str(source_board))
    memory = board.FindFootprintByReference("U2")
    first = memory.FindPadByNumber("T2")
    last = memory.FindPadByNumber("U3")
    assert first.GetNetname() == last.GetNetname() == "+1V1_LPDDR4"
    points = [first.GetPosition(), *(
        pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y)) for x, y in bends
    ), last.GetPosition()]
    for point in points:
        x, y = pcb.ToMM(point.x), pcb.ToMM(point.y)
        radius = width / 2
        assert 26.15 <= x - radius <= x + radius <= 27.50
        assert 11.65 <= y - radius <= y + radius <= 12.85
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
            uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/MEM-U2-T2-U3-MAC/{name}/{index}")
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

def drc(board_path, report):
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(report), str(board_path)],
                   capture_output=True, check=True)
    return json.loads(report.read_text())

def pad(board, key):
    ref, number = key.split(".")
    return board.FindFootprintByReference(ref).FindPadByNumber(number)

def connected(board, first, second):
    connection = board.GetConnectivity()
    return any(item.m_Uuid.AsString() == pad(board, second).m_Uuid.AsString()
               for item in connection.GetConnectedItems(pad(board, first)))

def ground(board, layer):
    copper = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            copper.BooleanAdd(zone.GetFilledPolysList(layer))
    return copper

baseline = drc(source_board, output / "base.json")
parent = pcb.LoadBoard(str(source_board))
parent.BuildConnectivity()
assert not connected(parent, "U2.T2", "U2.U3")
assert len(baseline["unconnected_items"]) == 289
evidence = {"parent_t2_to_l403_2": connected(parent, "U2.T2", "L403.2"), "parent_u3_to_l403_2": connected(parent, "U2.U3", "L403.2"), "parent_sha256": manifest["sha256"], "parent_opens": 289, "parent_drc": 121, "trials": {}}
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
    assert connected(board, "U2.T2", "U2.U3")
    assert connected(board, "U2.T2", "L403.2")
    assert connected(board, "U2.U3", "L403.2")
    new_tracks = copper(board)
    assert all(new_tracks[key] == value for key, value in parent_tracks.items())
    added = sorted(new_tracks.keys() - parent_tracks.keys())
    assert len(added) == len(trials[name][1]) + 1
    assert all(new_tracks[key][:3] == ("track", "+1V1_LPDDR4", pcb.F_Cu) for key in added)
    returns = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        old, new = ground(parent, layer), ground(board, layer)
        assert old.Area() > 0 and new.Area() > 0
        lost, gained = pcb.SHAPE_POLY_SET(old), pcb.SHAPE_POLY_SET(new)
        lost.BooleanSubtract(new)
        gained.BooleanSubtract(old)
        returns[board.GetLayerName(layer)] = {"lost_mm2": lost.Area() / 1e12, "gained_mm2": gained.Area() / 1e12}
    usb = folder / "usb"
    usb.mkdir(exist_ok=True)
    for project_file in ("phy-joint.kicad_pro", "phy-joint.kicad_dru"):
        shutil.copyfile(selector / project_file, usb / project_file)
    (usb / "fp-lib-table").write_text((selector / "fp-lib-table").read_text().replace("${KIPRJMOD}", str(selector)))
    write_combined_layout(shared_parent, saved, selector_pcb, usb / board_name)
    combined = pcb.LoadBoard(str(usb / board_name))
    check_connectivity(combined, [*manifest["verified_pairs"], ["U2.T2", "U2.U3"], ["U2.U3", "L403.2"]])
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
    target = tuple(sorted(
        (pad(board, key).m_Uuid.AsString(),
         pcb.ToMM(pad(board, key).GetPosition().x),
         pcb.ToMM(pad(board, key).GetPosition().y))
        for key in ("U2.T2", "U2.U3")
    ))
    assert target in open_signatures(baseline) - open_signatures(report)
    evidence["trials"][name] = {
        "removed_target_marker": target,
        "sha256": hashlib.sha256(saved.read_bytes()).hexdigest(),
        "added_copper": {key: new_tracks[key] for key in added},
        "length_mm": sum(pcb.ToMM(t.GetLength()) for t in board.GetTracks()
                         if t.m_Uuid.AsString() in added),
        "open_joins": len(report["unconnected_items"]),
        "retained_drc_signatures": sum(old_signatures.values()),
        "missing_drc_signatures": list((signatures(baseline) - signatures(report)).elements()),
        "added_drc": violations,
        "previous_pairs": len(manifest["verified_pairs"]),
        "t2_to_u3": True,
        "t2_to_l403_2": connected(board, "U2.T2", "L403.2"),
        "u3_to_l403_2": connected(board, "U2.U3", "L403.2"),
        "usb_selector_pairs": 4,
        "saved_ground_plane_delta": returns,
    }
print(json.dumps(evidence, indent=2), flush=True)
