"""Replay native mid-board +1V1_LPDDR4 coupons against the adopted LCSC checkpoint."""
from collections import Counter
from math import hypot
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

source, output = (Path(arg).resolve() for arg in sys.argv[1:3])
assert not output.is_relative_to(source), "Use a separate directory for the coupons"
board_name = "phy-joint.kicad_pcb"
source_board = source / board_name
assert hashlib.sha256(source_board.read_bytes()).hexdigest() == (
    "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
)

width = .20
left_id = "160c7177-1892-41a0-9284-058be84aa066"
right_id = "4cdad6ad-61b0-422d-bfe7-33f02d353007"
rail_name = "+1V1_LPDDR4"
trials = {
    "north": [(34.75, 17.30), (37.80, 17.30), (38.55, 18.05), (39.75, 18.05)],
    "south": [(34.75, 18.575), (35.525, 19.35), (38.45, 19.35), (39.75, 18.05)],
}
for name, vertices in trials.items():
    folder = output / name
    folder.mkdir(parents=True)
    for project_file in ("phy-joint.kicad_pro", "phy-joint.kicad_dru"):
        shutil.copyfile(source / project_file, folder / project_file)
    libraries = (source / "fp-lib-table").read_text()
    (folder / "fp-lib-table").write_text(libraries.replace("${KIPRJMOD}", str(source)))
    board = pcb.LoadBoard(str(source_board))
    net = next(track.GetNet() for track in board.GetTracks() if track.m_Uuid.AsString() == left_id)
    allocated = {}
    for index, (start, end) in enumerate(zip(vertices, vertices[1:])):
        for x, y in (start, end):
            assert 34.50 <= x <= 40.00 and 16.80 <= y <= 19.55
        track = pcb.PCB_TRACK(board)
        track.SetNet(net)
        track.SetLayer(pcb.F_Cu)
        track.SetWidth(pcb.FromMM(width))
        track.SetStart(pcb.VECTOR2I(*(pcb.FromMM(value) for value in start)))
        track.SetEnd(pcb.VECTOR2I(*(pcb.FromMM(value) for value in end)))
        board.Add(track)
        allocated[track.m_Uuid.AsString()] = str(
            uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/MEM-RAIL-MID-FCU-MAC/{name}/{index}")
        )
    saved = folder / board_name
    pcb.SaveBoard(str(saved), board)
    saved.write_text(re.sub("|".join(allocated), lambda match: allocated[match[0]], saved.read_text()))
    pcb.SaveBoard(str(saved), pcb.LoadBoard(str(saved)))

layout = source.parents[1]
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, write_combined_layout

manifest = json.loads((layout / "layout-eth-cfg-ext-lcsc.json").read_text())
shared_parent = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
selector_pcb = selector / board_name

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


def fingerprint(report):
    return Counter(
        (marker["type"], marker["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"])
            for item in marker["items"]
        ))) for marker in report["violations"]
    )


def compare_drc(before, after):
    old, new = fingerprint(before), fingerprint(after)
    return {
        "before": sum(old.values()), "after": sum(new.values()),
        "added": sorted((new - old).elements()), "missing": sorted((old - new).elements()),
    }


def copper_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def connectivity_index(board):
    rail_tracks = {
        item.m_Uuid.AsString(): item for item in board.GetTracks()
        if item.GetNetname() == rail_name
    }
    connected_left = {
        item.m_Uuid.AsString()
        for item in board.GetConnectivity().GetConnectedItems(rail_tracks[left_id])
    }
    connected_right = {
        item.m_Uuid.AsString()
        for item in board.GetConnectivity().GetConnectedItems(rail_tracks[right_id])
    }
    source_id = pad(board, "L403.2").m_Uuid.AsString()
    return {
        "left_right": right_id in connected_left,
        "left_l403": source_id in connected_left,
        "right_l403": source_id in connected_right,
    }


def check_previous_pairs(board):
    board.BuildConnectivity()
    for first, last in manifest["verified_pairs"]:
        assert connected(board, first, last), (first, last)


def coverage(board, vertices):
    plane = ground(board, pcb.In1_Cu)
    covered, samples = 0, 0
    for (x1, y1), (x2, y2) in zip(vertices, vertices[1:]):
        steps = max(1, round(hypot(x2 - x1, y2 - y1) / .01))
        for index in range(steps + 1):
            t = index / steps
            covered += plane.Contains(pcb.VECTOR2I(
                pcb.FromMM(x1 + t * (x2 - x1)), pcb.FromMM(y1 + t * (y2 - y1))
            ))
            samples += 1
    return [covered, samples]


baseline = drc(source_board, output / "base.json")
parent = pcb.LoadBoard(str(source_board))
refilled_parent, refilled_baseline = reloaded_refill(source_board, output / "refill-base")
assert len(baseline["unconnected_items"]) == 289
assert len(baseline["violations"]) == 121
from make_join_checkpoint import copper
parent_tracks = copper(parent)
check_previous_pairs(parent)
check_previous_pairs(refilled_parent)
objective_pins = {left_id, right_id}
objective_markers = [marker for marker in baseline["unconnected_items"]
                     if {item["uuid"] for item in marker["items"]} == objective_pins]
assert len(objective_markers) == 1
evidence = {"parent_sha256": manifest["sha256"], "parent_connectivity": connectivity_index(parent),
            "previous_pairs": len(manifest["verified_pairs"]), "trials": {}}
assert not evidence["parent_connectivity"]["left_right"]
for name, vertices in trials.items():
    folder = output / name
    saved = folder / board_name
    report = drc(saved, folder / "drc.json")
    board = pcb.LoadBoard(str(saved))
    check_previous_pairs(board)
    local_pairs = connectivity_index(board)
    new_tracks = copper(board)
    assert all(new_tracks[key] == value for key, value in parent_tracks.items())
    added = sorted(new_tracks.keys() - parent_tracks.keys())
    assert len(added) == len(vertices) - 1
    assert all(new_tracks[key][:3] == ("track", "+1V1_LPDDR4", pcb.F_Cu) for key in added)
    refilled_board, refilled_report = reloaded_refill(saved, folder / "refill")
    check_previous_pairs(refilled_board)
    refilled_pairs = connectivity_index(refilled_board)
    usb = folder / "usb"
    usb.mkdir()
    write_combined_layout(shared_parent, saved, selector_pcb, usb / board_name)
    combined = pcb.LoadBoard(str(usb / board_name))
    check_connectivity(combined, manifest["verified_pairs"])
    combined.BuildConnectivity()
    assert connectivity_index(combined) == local_pairs
    length = sum(hypot(x2 - x1, y2 - y1) for (x1, y1), (x2, y2) in zip(vertices, vertices[1:]))
    evidence["trials"][name] = {
        "sha256": copper_hash(saved),
        "refilled_sha256": copper_hash(folder / "refill" / board_name),
        "added_copper": {key: new_tracks[key] for key in added},
        "width_mm": width, "length_mm": length,
        "resistance_mohm_at_35um_20C": 1.724e-8 * length / (width * 35e-6) * 1e3,
        "reload_connectivity": local_pairs, "refilled_connectivity": refilled_pairs,
        "usb_selector_pairs": 4,
        "drc": compare_drc(baseline, report),
        "refilled_drc": compare_drc(refilled_baseline, refilled_report),
        "objective_marker_removed": all(
            {item["uuid"] for item in marker["items"]} != objective_pins
            for marker in report["unconnected_items"]
        ),
        "open_joins": [len(baseline["unconnected_items"]), len(report["unconnected_items"])],
        "refilled_open_joins": [len(refilled_baseline["unconnected_items"]), len(refilled_report["unconnected_items"])],
        "saved_ground_plane_delta": ground_delta(parent, board),
        "refilled_ground_plane_delta": ground_delta(refilled_parent, refilled_board),
        "in1_centerline_coverage": coverage(board, vertices),
        "refilled_in1_centerline_coverage": coverage(refilled_board, vertices),
    }
(output / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
