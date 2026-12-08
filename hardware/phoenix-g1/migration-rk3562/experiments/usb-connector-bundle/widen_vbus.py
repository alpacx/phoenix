#!/usr/bin/env python3
"""Create and verify the local VBUS_RAW width coupon from a routed checkpoint."""
import argparse
from collections import Counter
import hashlib
import json
import os
import shutil
import subprocess
import sys

import pcbnew as pcb

from screen import CLI, EXPERIMENTS, BASE, TOOLS, group

sys.path.insert(0, str(TOOLS))
from drc_regression import introduced
from pcb_preservation import verify_preservation

SOURCE_NAME = "layout-batch13-pwr-local.json"
CANDIDATE_NAME = "layout-batch13-usb-vbus-width.json"
TRACK_UUID = "18219404-7e9c-46d5-aaef-6ca97da32c19"
INPUT_PADS = ("U24.9", "U24.10", "U24.11", "U24.12", "U24.13")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, payload):
    path.write_text(json.dumps(payload, indent=2) + "\n")


def load(path):
    return pcb.LoadBoard(str(path))


def find_track(board):
    return next(t for t in board.GetTracks() if t.m_Uuid.AsString() == TRACK_UUID)


def ground_plane(board, layer):
    united = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            united.BooleanAdd(zone.GetFilledPolysList(layer))
    return united


def check_cut(path):
    board = load(path)
    board.Remove(find_track(board))
    board.BuildConnectivity()
    from_connector = group(board, ["J1.A4", "C1901.1", *INPUT_PADS], "VBUS_RAW")
    from_guard = group(board, INPUT_PADS, "VBUS_RAW")
    assert set(from_connector["missing"]) == set(INPUT_PADS)
    assert not from_guard["missing"]
    return {"cut_connectivity": from_connector, "guard_bank_after_cut": from_guard}


def verify_candidate(source, folder):
    target = folder / source.name
    original, candidate = load(source), load(target)
    old_track, new_track = find_track(original), find_track(candidate)
    before, after = (pcb.ToMM(t.GetWidth()) for t in (old_track, new_track))
    length = pcb.ToMM(new_track.GetLength())
    assert (before, after) == (.5, .7)
    preservation = verify_preservation(original, candidate, replaced_copper=[TRACK_UUID])
    input_path = group(candidate, ["J1.A4", "C1901.1", *INPUT_PADS], "VBUS_RAW")
    assert not input_path["missing"]
    planes = []
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        old, new = ground_plane(original, layer), ground_plane(candidate, layer)
        lost, added = pcb.SHAPE_POLY_SET(old), pcb.SHAPE_POLY_SET(new)
        lost.BooleanSubtract(new)
        added.BooleanSubtract(old)
        assert new.OutlineCount() == old.OutlineCount() == 1
        assert not lost.Area() and not added.Area()
        planes.append({"layer": candidate.GetLayerName(layer),
                       "outlines": new.OutlineCount(), "lost_mm2": 0, "added_mm2": 0})
    shape = pcb.SHAPE_POLY_SET()
    new_track.TransformShapeToPolygon(shape, pcb.F_Cu, 0, 500, pcb.ERROR_OUTSIDE)
    projected_area = shape.Area()
    shape.BooleanSubtract(ground_plane(candidate, pcb.In1_Cu))
    resistance_factor = 1.724e-8 / (35e-6) * 1000
    resistance = {"assumed_copper_um": 35.0, "imposed_temperature_c": 20,
                  "before_mohm": resistance_factor * length / before,
                  "after_mohm": resistance_factor * length / after}
    resistance["delta_drop_mv_at_3a"] = (resistance["before_mohm"] - resistance["after_mohm"]) * 3
    return {
        "track_uuid": TRACK_UUID, "net": new_track.GetNetname(),
        "layer": candidate.GetLayerName(new_track.GetLayer()), "length_mm": length,
        "width_before_mm": before, "width_after_mm": after, "retained_vbus_path": input_path,
        "planes": planes, "track_reference_projected_mm2": projected_area / 1e12,
        "track_reference_void_mm2": shape.Area() / 1e12, "resistance": resistance,
        **check_cut(target), "preservation": preservation,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", default=SOURCE_NAME, help="Checkpoint JSON filename in phy-power-parallel")
    parser.add_argument("--name", default=CANDIDATE_NAME.removeprefix("layout-").removesuffix(".json"),
                        help="Candidate checkpoint suffix and run directory")
    args = parser.parse_args()
    source_checkpoint = BASE / args.parent
    source_config = json.loads(source_checkpoint.read_text())
    source = BASE / source_config["board"]
    assert digest(source) == source_config["sha256"]
    folder = BASE / "runs" / args.name
    folder.mkdir(exist_ok=True)
    for name in ("phy-joint.kicad_pro", "phy-joint.kicad_dru", "fp-lib-table"):
        shutil.copy2(source.with_name(name), folder / name)
    target = folder / source.name
    # Load project rules from the target directory before filling.
    shutil.copy2(source, target)
    board = load(target)
    track = find_track(board)
    assert track.GetWidth() == pcb.FromMM(.5) and track.GetNetname() == "VBUS_RAW"
    track.SetWidth(pcb.FromMM(.7))
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    pcb.SaveBoard(str(target), board)

    verification = verify_candidate(source, folder)
    drc_path = folder / "drc.json"
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(drc_path),
                    str(target)], check=True, capture_output=True)
    drc = json.loads(drc_path.read_text())
    baseline = json.loads(source.with_name("drc.json").read_text())
    assert not introduced(baseline, drc) and not introduced(drc, baseline)
    joins = len(drc["unconnected_items"])
    assert joins == source_config["remaining_minimum_joins"]
    checkpoint = BASE / f"layout-{args.name}.json"
    write(folder / "verification.json", {
        "parent_sha256": digest(source), "board_sha256": digest(target),
        "drc_counts": dict(Counter(v["type"] for v in drc["violations"])),
        "remaining_minimum_joins": joins, **verification,
    })
    def relative(path):
        return str(path.relative_to(BASE))

    write(checkpoint, {
        "parent_checkpoint": args.parent, "parent_sha256": digest(source),
        "board": relative(target), "sha256": digest(target),
        "closed_joins": [], "parent_remaining_minimum_joins": joins,
        "remaining_minimum_joins": joins, "open_nets": source_config["open_nets"],
        "drc": relative(drc_path), "drc_counts": dict(Counter(v["type"] for v in drc["violations"])),
        "new_drc": [], "verification": relative(folder / "verification.json"),
        "verified_pairs": source_config["verified_pairs"],
        "scope": "VBUS_RAW C1901/U24 front copper width coupon",
        "assembly_ready": False,
    })
    subprocess.run([sys.executable, str(EXPERIMENTS / "usb-current-selector/verify_layout_delta.py"),
                    str(checkpoint), "--output", str(folder / "usb.json")],
                   check=True, capture_output=True)
    usb = json.loads((folder / "usb.json").read_text())
    assert usb["validated_layout_pairs"] == len(source_config["verified_pairs"])
    assert usb["validated_selector_pairs"] == 4
    assert usb["layout_sha256"] == digest(target)
    print(checkpoint)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
