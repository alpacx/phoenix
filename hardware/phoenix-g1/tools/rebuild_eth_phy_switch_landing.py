"""Rebuild and verify the RTL8211F switch landing from the frozen batch13 PCB.

Run using KiCad 10 Python. Supply a new empty directory under
phy-power-parallel/runs and the path for a new checkpoint beside batch13.
Use the USB selector verifier with the resulting checkpoint.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

import pcbnew as pcb

from audit_mount_component_reservations import screen
from drc_regression import signatures
from make_join_checkpoint import copper, pad_of
from pcb_bounds import inflated_box
from pcb_preservation import verify_preservation

CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
LAYOUT = (Path(__file__).resolve().parents[1]
          / "migration-rk3562/experiments/phy-power-parallel")
PARENT = LAYOUT / "layout-batch13.json"
NECK = "0a0fbf6d-eefc-4546-bada-4cdc39688e7c"
TRUNK = "af757493-03ec-4b52-8bf8-0738a0601add"
HEAD_NM = (60500000, 28040000)
FRONT = pcb.F_Cu
INTERIOR = (pcb.In1_Cu, pcb.In4_Cu)
COPPER_CHECKS = {
    "U5.30": ("L501.1",),
    "L501.2": ("C511.1", "C512.1", "C513.1", "C514.1", "C522.1",
               "U5.3", "U5.8", "U5.21", "U5.38"),
    "R530.2": ("C515.1", "C516.1", "C517.1", "C518.1", "C519.1",
               "U5.11", "U5.28", "U5.29", "U5.40", "R514.2"),
    "U5.12": ("R515.2", "R516.1", "C501.1"),
    "U5.41": ("C511.2", "C512.2", "C513.2", "C514.2", "C515.2",
               "C516.2", "C517.2", "C518.2", "C519.2", "C522.2"),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def uid(item):
    return item.m_Uuid.AsString()


def track(board, key):
    return next(item for item in board.GetTracks() if uid(item) == key)


def check_pairs(board, pairs):
    board.BuildConnectivity()
    islands = {}
    for first, second in pairs:
        if first not in islands:
            islands[first] = {uid(item) for item in
                              board.GetConnectivity().GetConnectedItems(pad_of(board, first))}
        assert uid(pad_of(board, second)) in islands[first], (first, second)


def polygon(item, mode):
    result = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(result, FRONT, 0, 500, mode)
    return result


def switch_area(board):
    result = pcb.SHAPE_POLY_SET()
    for item in (pad_of(board, "U5.30"), pad_of(board, "L501.1"),
                 *(t for t in board.GetTracks() if t.GetNetname() == "PHY_SW")):
        result.BooleanAdd(polygon(item, pcb.ERROR_OUTSIDE))
    return result.Area() / 1e12


def ground(board, layer):
    result = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            result.BooleanAdd(zone.GetFilledPolysList(layer))
    assert result.Area() > 0
    return result


def plane_delta(old, new):
    results = {}
    for layer in INTERIOR:
        before, after = ground(old, layer), ground(new, layer)
        lost, gained = pcb.SHAPE_POLY_SET(before), pcb.SHAPE_POLY_SET(after)
        lost.BooleanSubtract(after)
        gained.BooleanSubtract(before)
        results[new.GetLayerName(layer)] = {
            "lost_mm2": lost.Area() / 1e12, "gained_mm2": gained.Area() / 1e12,
        }
        assert not lost.Area() and not gained.Area(), results
    return results


def switch_clearance(board):
    segment = track(board, TRUNK)
    shape = segment.GetEffectiveShape(FRONT)
    box = inflated_box(segment, 3000000)
    foreign = [(t.GetNetname(), t) for t in board.GetTracks()]
    foreign.extend((f"{f.GetReference()}.{q.GetNumber()}", q)
                   for f in board.GetFootprints() for q in f.Pads())
    measurements = []
    for name, item in foreign:
        if (item.GetNetCode() == segment.GetNetCode() or not item.IsOnLayer(FRONT)
                or not box.Intersects(item.GetBoundingBox())):
            continue
        other = item.GetEffectiveShape(FRONT)
        if not shape.Collide(other, 3000000):
            continue
        lo, hi = 0, 3000000
        while hi - lo > 1:
            radius = (lo + hi) // 2
            if shape.Collide(other, radius):
                hi = radius
            else:
                lo = radius
        measurements.append({"object": name, "net": item.GetNetname(),
                             "uuid": uid(item), "clearance_lower_bound_mm": lo / 1e6})
    return sorted(measurements, key=lambda value: value["clearance_lower_bound_mm"])


def footprint_poses(board):
    return {f.GetReference(): (tuple(f.GetPosition()), f.GetLayer(), f.GetOrientationDegrees())
            for f in board.GetFootprints()}


def setup_project(source, path):
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(source.with_suffix(suffix), path.with_suffix(suffix))
    lib = (source.parent / "fp-lib-table").read_text()
    prefix = r'(?<=uri ")[^"]*/migration-rk3562/experiments/'
    (path.parent / "fp-lib-table").write_text(re.sub(prefix, "${KIPRJMOD}/../../../", lib))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    parser.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    run = args.run_directory.resolve()
    assert run.parent == LAYOUT / "runs" and args.checkpoint.resolve().parent == LAYOUT
    assert not args.checkpoint.exists()
    assert not run.exists() or not any(run.iterdir())
    run.mkdir(exist_ok=True)
    parent = json.loads(PARENT.read_text())
    source = LAYOUT / parent["board"]
    assert digest(source) == parent["sha256"]
    path = run / source.name
    setup_project(source, path)
    original, board = pcb.LoadBoard(str(source)), pcb.LoadBoard(str(source))
    wide, narrow = track(board, TRUNK), track(board, NECK)
    assert (wide.GetNetname(), narrow.GetNetname()) == ("PHY_SW", "PHY_SW")
    assert (wide.GetWidth(), narrow.GetWidth()) == (1550000, 200000)
    assert wide.GetEnd() == pad_of(board, "L501.1").GetPosition()
    wide.SetStart(pcb.VECTOR2I(*HEAD_NM))
    board.Remove(narrow)
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    pcb.SaveBoard(str(path), board)

    drc_file = run / "drc.json"
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(drc_file), str(path)],
                   check=True, capture_output=True)
    old_drc = json.loads((source.parent / "drc.json").read_text())
    new_drc = json.loads(drc_file.read_text())
    assert signatures(old_drc) == signatures(new_drc)
    def opens_by_net(report):
        return Counter(re.search(r"\[(.*?)\]", row["items"][0]["description"]).group(1)
                       for row in report["unconnected_items"])
    assert opens_by_net(old_drc) == opens_by_net(new_drc)

    saved = pcb.LoadBoard(str(path))
    preservation = verify_preservation(original, saved, replaced_copper=(NECK, TRUNK))
    assert set(copper(saved)) == set(copper(original)) - {NECK}
    assert footprint_poses(original) == footprint_poses(saved)
    assert screen(original) == screen(saved)
    native = [t for t in saved.GetTracks() if t.GetNetname() == "PHY_SW"]
    assert len(native) == 1 and native[0].GetLayer() == FRONT and native[0].GetWidth() == 1550000
    inherited = parent["verified_pairs"]
    local = [(first, second) for first, others in COPPER_CHECKS.items() for second in others]
    check_pairs(saved, inherited + local)

    pad_shape = polygon(pad_of(saved, "U5.30"), pcb.ERROR_INSIDE)
    pad_area = pad_shape.Area()
    pad_shape.BooleanIntersection(polygon(native[0], pcb.ERROR_INSIDE))
    assert pad_shape.Area() >= 15000000000
    reference = polygon(native[0], pcb.ERROR_OUTSIDE)
    reference.BooleanSubtract(ground(saved, pcb.In1_Cu))
    clearances = switch_clearance(saved)
    assert clearances[0]["clearance_lower_bound_mm"] >= .2, clearances[:3]
    verification = {
        "parent_sha256": parent["sha256"], "sha256": digest(path),
        "remaining_minimum_joins": len(new_drc["unconnected_items"]),
        "previous_pairs_verified": len(inherited), "local_pairs_verified": len(local),
        "preservation": preservation,
        "new_drc": [], "ground_plane_polygon_delta": plane_delta(original, saved),
        "new_mechanical_reservations": [], "changed_vias": [],
        "switch": {
            "width_mm": 1.55,
            "head_nm": HEAD_NM,
            "trunk_length_before_mm": track(original, TRUNK).GetLength() / 1e6,
            "trunk_length_after_mm": native[0].GetLength() / 1e6,
            "removed_neck_length_mm": track(original, NECK).GetLength() / 1e6,
            "pad_overlap_mm2_lower_bound": pad_shape.Area() / 1e12,
            "pad_area_mm2": pad_area / 1e12,
            "copper_union_area_before_mm2": switch_area(original),
            "copper_union_area_after_mm2": switch_area(saved),
            "in1_uncovered_copper_mm2": reference.Area() / 1e12,
            "nearest_foreign_objects": clearances[:8],
            "nearest_ethernet_signals": [row for row in clearances
                                         if row["net"].startswith(("ETH_", "PHY_"))][:8],
        },
    }
    candidate_hash = digest(path)
    saved.Remove(native[0])
    saved.BuildConnectivity()
    assert uid(pad_of(saved, "L501.1")) not in {uid(item) for item in
           saved.GetConnectivity().GetConnectedItems(pad_of(saved, "U5.30"))}
    assert digest(path) == candidate_hash
    verification["switch"]["isolated_cut_detected"] = True
    write_json(run / "verification.json", verification)
    checkpoint = {
        "board": str(path.relative_to(LAYOUT)),
        "drc": str(drc_file.relative_to(LAYOUT)),
        "verification": str((run / "verification.json").relative_to(LAYOUT)),
        "sha256": candidate_hash, "parent_checkpoint": PARENT.name,
        "parent_sha256": parent["sha256"], "remaining_minimum_joins": 295,
        "parent_remaining_minimum_joins": 295, "open_nets": parent["open_nets"],
        "drc_counts": dict(Counter(v["type"] for v in new_drc["violations"])),
        "new_drc": [], "closed_joins": [], "verified_pairs": inherited,
        "assembly_ready": False,
        "scope": ("Single front switch trace, no change in open joins. CAD geometry only. "
                  "Pin-current crowding, SW coupling, power integrity, RGMII timing "
                  "and manufacturing still require qualification."),
    }
    write_json(args.checkpoint, checkpoint)
    print(json.dumps({"checkpoint": str(args.checkpoint), "sha256": candidate_hash,
                      "remaining_minimum_joins": 295}, indent=2))


if __name__ == "__main__":
    main()
