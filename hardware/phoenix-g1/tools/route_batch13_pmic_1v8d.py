"""Close the RK809 digital bypass on a batch13 copy and verify the reloaded CAD."""
import argparse
import collections
import hashlib
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import pcbnew as pcb

from drc_regression import introduced
from pcb_preservation import verify_preservation

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / "migration-rk3562/experiments/phy-power-parallel"
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
BOARD = "phy-joint.kicad_pcb"
REPLACED = {
    "b52eef77", "92c8e80b", "62eae54e", "98440e80", "dafdd263", "16e17f9c",
    "7fe50ed4", "0a000bc1",
}
ROUTES = (
    ("PMIC_1V8D", 0.20, [(63.85, 7.25), (64.23, 7.25), (64.74, 6.74)]),
    ("GND", 0.20, [(64.74, 5.78), (64.77, 5.78), (65.30, 5.25)]),
    ("+3V3_SYS", 0.50, [(64.15, 8.30), (64.55, 7.90), (64.95, 7.50), (65.31, 7.50)]),
    ("+3V3_SYS", 0.65, [(65.31, 7.50), (66.05, 6.76)]),
    ("+3V3_SYS", 0.30, [(64.55, 7.90), (64.75, 8.10), (66.10, 8.10)]),
    ("GND", 0.50, [(67.95, 6.76), (67.95, 6.20), (67.45, 5.70)]),
)
TARGET = ["U4.48", "C415.1"]
RETURNS = [["C415.2", "U4.69"], ["C424.1", "U4.45"], ["C424.2", "U4.69"]]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def uid(item):
    return item.m_Uuid.AsString()


def point(coords):
    return pcb.VECTOR2I(*(pcb.FromMM(value) for value in coords))


def pad(board, label):
    ref, number = label.split(".")
    return board.FindFootprintByReference(ref).FindPadByNumber(number)


def check_pairs(board, pairs):
    board.BuildConnectivity()
    connected = {}
    for first, second in pairs:
        if first not in connected:
            connected[first] = {uid(o) for o in board.GetConnectivity().GetConnectedItems(pad(board, first))}
        assert uid(pad(board, second)) in connected[first], (first, second)


def net_plane(board, layer):
    plane = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if not zone.GetIsRuleArea() and zone.GetNetname() == "GND" and zone.IsOnLayer(layer):
            plane.BooleanAdd(zone.GetFilledPolysList(layer))
    return plane


def loss(original, candidate):
    residual = pcb.SHAPE_POLY_SET(original)
    residual.BooleanSubtract(candidate)
    return residual.Area() / 1e12


def add_routes(source, destination):
    board = pcb.LoadBoard(str(source))
    cap = board.FindFootprintByReference("C415")
    cap.SetPosition(point((64.74, 6.26)))
    cap.SetOrientationDegrees(90)
    board.FindFootprintByReference("C424").SetPosition(point((67.00, 6.76)))
    codes = {p.GetNetname(): p.GetNetCode() for f in board.GetFootprints() for p in f.Pads()}
    removed = [item for item in board.GetTracks() if uid(item)[:8] in REPLACED]
    assert len(removed) == len(REPLACED)
    added = []
    for net, width, path in ROUTES:
        for start, end in zip(path, path[1:]):
            track = pcb.PCB_TRACK(board)
            track.SetStart(point(start))
            track.SetEnd(point(end))
            track.SetWidth(pcb.FromMM(width))
            track.SetLayer(pcb.F_Cu)
            track.SetNetCode(codes[net])
            board.Add(track)
            added.append(uid(track))
    replaced = [uid(item) for item in removed]
    for item in removed:
        board.Remove(item)
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    assert pcb.SaveBoard(str(destination), board)
    return replaced, added


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=LAYOUT / "runs/batch13-pwr-local")
    parser.add_argument("--checkpoint", type=Path, default=LAYOUT / "layout-batch13-pwr-local.json")
    args = parser.parse_args()
    parent_path = LAYOUT / "layout-batch13.json"
    parent = json.loads(parent_path.read_text())
    source = LAYOUT / parent["board"]
    assert digest(source) == parent["sha256"]
    args.run.mkdir(parents=True, exist_ok=True)
    for filename in ("phy-joint.kicad_pro", "phy-joint.kicad_dru", "fp-lib-table"):
        shutil.copy2(source.with_name(filename), args.run / filename)
    destination = args.run / BOARD
    replaced, added = add_routes(source, destination)
    drc_path = args.run / "drc.json"
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(drc_path), str(destination)], check=True)
    prior_drc = json.loads(source.with_name("drc.json").read_text())
    drc = json.loads(drc_path.read_text())
    assert not introduced(prior_drc, drc) and not introduced(drc, prior_drc)
    assert len(drc["unconnected_items"]) == len(prior_drc["unconnected_items"]) - 1

    old = pcb.LoadBoard(str(source))
    saved = pcb.LoadBoard(str(destination))
    preservation = verify_preservation(old, saved, replaced_copper=replaced)
    old_positions = {uid(p): tuple(p.GetPosition()) for f in old.GetFootprints() for p in f.Pads()}
    pad_moves = {f.GetReference() for f in saved.GetFootprints()
                 if any(tuple(p.GetPosition()) != old_positions[uid(p)] for p in f.Pads())}
    assert pad_moves == {"C415", "C424"}
    check_pairs(saved, parent["verified_pairs"] + [TARGET] + RETURNS)
    planes = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        before, after = net_plane(old, layer), net_plane(saved, layer)
        planes[saved.GetLayerName(layer)] = {"lost_mm2": loss(before, after),
                                            "gained_mm2": loss(after, before)}
    assert all(max(areas.values()) < 1e-6 for areas in planes.values()), planes

    tracks = {uid(t): t for t in saved.GetTracks()}
    digital = pcb.SHAPE_POLY_SET()
    digital_inside = pcb.SHAPE_POLY_SET()
    for key in added:
        track = tracks[key]
        if track.GetNetname() == "PMIC_1V8D":
            assert track.GetLayer() == pcb.F_Cu
            shape = pcb.SHAPE_POLY_SET()
            track.TransformShapeToPolygon(shape, pcb.F_Cu, 0, 500, pcb.ERROR_OUTSIDE)
            digital.BooleanAdd(shape)
            shape_inside = pcb.SHAPE_POLY_SET()
            track.TransformShapeToPolygon(shape_inside, pcb.F_Cu, 0, 200, pcb.ERROR_INSIDE)
            digital_inside.BooleanAdd(shape_inside)
    pad_overlap = {}
    for label in TARGET:
        land = pcb.SHAPE_POLY_SET()
        pad(saved, label).TransformShapeToPolygon(land, pcb.F_Cu, 0, 200, pcb.ERROR_INSIDE)
        land.BooleanIntersection(digital_inside)
        pad_overlap[label] = land.Area() / 1e12
    assert all(area > 0 for area in pad_overlap.values())
    uncovered_area = loss(digital, net_plane(saved, pcb.In1_Cu))
    assert uncovered_area < 1e-6
    target_route = ROUTES[0][2]
    old_squares = (math.dist((64.15, 8.30), (64.5, 7.95)) + 0.4 +
                   math.dist((64.5, 7.55), (65.55, 6.50))) / 0.50
    new_squares = sum(sum(math.dist(start, end) for start, end in zip(path, path[1:])) / width
                      for _, width, path in ROUTES[2:4])
    assert new_squares <= old_squares
    ground_path = ROUTES[-1][2]
    old_ground_squares = 0.80 / 0.30
    new_ground_squares = sum(math.dist(a, z) for a, z in zip(ground_path, ground_path[1:])) / ROUTES[-1][1]
    assert new_ground_squares <= old_ground_squares
    report = {
        "positive_path_mm": sum(math.dist(a, z) for a, z in zip(target_route, target_route[1:])),
        "positive_contact_start_mm": target_route[0],
        "positive_pad_overlap_mm2": pad_overlap,
        "local_return_pairs": RETURNS,
        "input_capacitor_branch_squares_beyond_unchanged_qfn_neck": {"before": old_squares, "after": new_squares},
        "input_capacitor_return_branch_squares": {"before": old_ground_squares, "after": new_ground_squares},
        "planes": planes,
        "new_digital_trace_without_in1_ground_mm2": uncovered_area,
        "added_track_uuids": added,
        "new_vias": 0,
        "preservation": preservation,
    }
    (args.run / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    verification = (args.run / "verification.json").resolve().relative_to(args.checkpoint.resolve().parent)
    checkpoint = {
        "board": str(destination.resolve().relative_to(args.checkpoint.resolve().parent)),
        "drc": str(drc_path.resolve().relative_to(args.checkpoint.resolve().parent)),
        "verification": str(verification),
        "sha256": digest(destination),
        "parent_checkpoint": parent_path.name,
        "parent_sha256": parent["sha256"],
        "remaining_minimum_joins": len(drc["unconnected_items"]),
        "parent_remaining_minimum_joins": len(prior_drc["unconnected_items"]),
        "open_nets": len({re.search(r"\[(.*?)\]", u["items"][0]["description"]).group(1)
                          for u in drc["unconnected_items"]}),
        "drc_counts": dict(collections.Counter(v["type"] for v in drc["violations"])),
        "new_drc": [],
        "verified_pairs": parent["verified_pairs"] + [TARGET],
        "closed_joins": [{"net": "PMIC_1V8D", "pads": TARGET, "width_mm": 0.20,
                          "length_mm": report["positive_path_mm"], "segments_mm": target_route}],
        "assembly_ready": False,
        "scope": "CAD candidate. New bypass transient performance and moved input capacitor loop require bench qualification.",
    }
    args.checkpoint.write_text(json.dumps(checkpoint, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
