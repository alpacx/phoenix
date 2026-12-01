#!/usr/bin/env python3
"""Widen verified series segments in the USB VBUS protection chain."""
import argparse
from collections import Counter
import json
import os
import shutil
import subprocess
import sys

import pcbnew as pcb

from screen import BASE, CLI, EXPERIMENTS, group
from widen_vbus import digest, ground_plane, introduced, verify_preservation, write

SEGMENTS = (
    ("18219404-7e9c-46d5-aaef-6ca97da32c19", "VBUS_RAW", "C1901.1",
     ("U24.9", "U24.10", "U24.11", "U24.12", "U24.13")),
    ("35bcb7b9-4a74-4e1e-b56a-e80809f631cb", "VBUS_PROTECTED", "C1902.1",
     ("U24.4", "U24.5", "U24.6", "U24.7", "U24.8")),
)

U15_SEGMENT = ("34469ae4-43e9-46b3-a601-928e028775b1", "VBUS_PROTECTED",
               "C1902.1", ("U15.3", "U15.4"))
SHOULDER_WIDTH = .5
SHOULDER_X = 4.85


def split_u15_shoulder(board, track):
    end = pcb.VECTOR2I(*tuple(track.GetEnd()))
    point = pcb.VECTOR2I(pcb.FromMM(SHOULDER_X), track.GetStart().y)
    assert tuple(track.GetStart()) == (3980000, 32250000)
    assert tuple(end) == (5050000, 32250000)
    track.SetEnd(point)
    neck = pcb.PCB_TRACK(board)
    neck.SetStart(point)
    neck.SetEnd(end)
    neck.SetWidth(pcb.FromMM(SHOULDER_WIDTH))
    neck.SetLayer(pcb.F_Cu)
    board.Add(neck)
    neck.SetNetCode(track.GetNetCode())
    return neck.m_Uuid.AsString()


def minimum_clearance(first, second):
    lower, upper = 0, pcb.FromMM(1)
    assert first.Collide(second, upper)
    while upper - lower > 1:
        trial = (upper + lower) // 2
        if first.Collide(second, trial):
            upper = trial
        else:
            lower = trial
    return pcb.ToMM(lower)


def summarize_cut(target, spec):
    uid, net, anchor, detached = spec
    board = pcb.LoadBoard(str(target))
    copper = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == uid)
    board.Remove(copper)
    board.BuildConnectivity()
    loss = group(board, [anchor, *detached], net)
    retained = group(board, detached, net)
    report = {"primary_segment_cut": loss, "retained_target_bank": retained}
    if uid == U15_SEGMENT[0]:
        shoulder = next(t for t in board.GetTracks()
                        if t.GetNetname() == net and t.GetLayer() == pcb.F_Cu
                        and tuple(t.GetStart()) == (pcb.FromMM(SHOULDER_X), 32250000)
                        and tuple(t.GetEnd()) == (5050000, 32250000))
        board.Remove(shoulder)
        board.BuildConnectivity()
        loss = group(board, [anchor, *detached], net)
        retained = group(board, detached, net)
    assert set(loss["missing"]) == set(detached) and not retained["missing"]
    report.update(detached_from_source=loss, retained_target_bank=retained)
    print(json.dumps(report), flush=True)
    os._exit(0)


def verify_planes(parent, candidate):
    rows = []
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        old, new = ground_plane(parent, layer), ground_plane(candidate, layer)
        lost, added = pcb.SHAPE_POLY_SET(old), pcb.SHAPE_POLY_SET(new)
        lost.BooleanSubtract(new)
        added.BooleanSubtract(old)
        assert new.OutlineCount() == old.OutlineCount() == 1
        assert not lost.Area() and not added.Area()
        rows.append({"layer": candidate.GetLayerName(layer), "outlines": new.OutlineCount(),
                     "lost_mm2": 0, "added_mm2": 0})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", default="layout-peripheral-rxd0-emmc-vccq.json")
    parser.add_argument("--name", default="peripheral-emmc-usb-vbus-chain")
    parser.add_argument("--u15-shoulder", action="store_true")
    parser.add_argument("--cut", type=int, choices=range(len(SEGMENTS) + 1), help=argparse.SUPPRESS)
    args = parser.parse_args()
    selected = (*SEGMENTS, U15_SEGMENT) if args.u15_shoulder else SEGMENTS
    checkpoint = BASE / args.parent
    meta = json.loads(checkpoint.read_text())
    source = BASE / meta["board"]
    assert digest(source) == meta["sha256"]
    run = BASE / "runs" / args.name
    target = run / source.name
    if args.cut is not None:
        summarize_cut(target, selected[args.cut])

    run.mkdir(exist_ok=True)
    for name in (source.name, "phy-joint.kicad_pro", "phy-joint.kicad_dru", "fp-lib-table"):
        shutil.copy2(source.with_name(name), run / name)
    board = pcb.LoadBoard(str(target))
    indexed = {t.m_Uuid.AsString(): t for t in board.GetTracks()}
    shoulder_uid = None
    for uid, net, _, _ in selected:
        t = indexed[uid]
        assert t.GetNetname() == net and t.GetWidth() == pcb.FromMM(.5)
        assert t.GetLayer() == pcb.F_Cu
        t.SetWidth(pcb.FromMM(.7))
        if uid == U15_SEGMENT[0]:
            shoulder_uid = split_u15_shoulder(board, t)
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    pcb.SaveBoard(str(target), board)

    parent, candidate = pcb.LoadBoard(str(source)), pcb.LoadBoard(str(target))
    before = json.loads(source.with_name("drc.json").read_text())
    report_path = run / "drc.json"
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(report_path),
                    str(target)], check=True, capture_output=True)
    after = json.loads(report_path.read_text())
    assert not introduced(before, after) and not introduced(after, before)
    joins = len(after["unconnected_items"])
    assert joins == meta["remaining_minimum_joins"]
    drc_counts = dict(Counter(v["type"] for v in after["violations"]))
    preservation = verify_preservation(parent, candidate, replaced_copper=[spec[0] for spec in selected])
    planes = verify_planes(parent, candidate)
    plane = ground_plane(candidate, pcb.In1_Cu)
    candidate_tracks = {t.m_Uuid.AsString(): t for t in candidate.GetTracks()}
    rows = []
    for index, (uid, net, anchor, detached) in enumerate(selected):
        t = candidate_tracks[uid]
        assert t.GetWidth() == pcb.FromMM(.7)
        connectivity = group(candidate, [anchor, *detached], net)
        assert not connectivity["missing"]
        cut_command = [sys.executable, __file__, "--parent", args.parent,
                       "--name", args.name, "--cut", str(index)]
        if args.u15_shoulder:
            cut_command.append("--u15-shoulder")
        cut = subprocess.run(cut_command, check=True, capture_output=True, text=True)
        cut = json.loads(next(line for line in cut.stdout.splitlines() if line.startswith("{")))
        polygon = pcb.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(polygon, pcb.F_Cu, 0, 500, pcb.ERROR_OUTSIDE)
        neck_length = 0.0
        clearance = {}
        if uid == U15_SEGMENT[0]:
            neck = candidate_tracks[shoulder_uid]
            assert neck.GetNetname() == net and neck.GetWidth() == pcb.FromMM(SHOULDER_WIDTH)
            neck_length = pcb.ToMM(neck.GetLength())
            assert neck.GetLength() == pcb.FromMM(.2) and t.GetLength() == pcb.FromMM(.87)
            neck_shape = pcb.SHAPE_POLY_SET()
            neck.TransformShapeToPolygon(neck_shape, pcb.F_Cu, 0, 500, pcb.ERROR_OUTSIDE)
            polygon.BooleanAdd(neck_shape)
            ground = candidate.FindFootprintByReference("U15").FindPadByNumber("9")
            ground_shape = ground.GetEffectiveShape(pcb.F_Cu)
            clearance = {label: minimum_clearance(part.GetEffectiveShape(pcb.F_Cu), ground_shape)
                         for label, part in (("wide", t), ("neck", neck))}
            assert min(clearance.values()) >= .2
        area = polygon.Area()
        polygon.BooleanSubtract(plane)
        length = pcb.ToMM(t.GetLength())
        factor = 1.724e-8 / (35e-6) * 1000
        rows.append({
            "uuid": uid, "net": net, "layer": "F.Cu", "length_mm": length + neck_length,
            "length_at_new_width_mm": length, "u15_neck_length_mm": neck_length,
            "original_width_mm": .5, "new_width_mm": .7,
            "resistance_20c_35um_copper_mohm_before": factor * (length + neck_length) / .5,
            "resistance_20c_35um_copper_mohm_after": factor * (length / .7 + neck_length / SHOULDER_WIDTH),
            "reference_projected_mm2": area / 1e12, "reference_void_mm2": polygon.Area() / 1e12,
            "continuity": connectivity, "cut": cut,
            **({"clearance_to_u15_9_mm": clearance, "u15_neck_width_mm": SHOULDER_WIDTH}
               if clearance else {}),
        })
    candidate_checkpoint = BASE / f"layout-{args.name}.json"
    verified = run / "verification.json"
    write(verified, {"parent_sha256": digest(source), "board_sha256": digest(target),
                     "drc_counts": drc_counts, "remaining_minimum_joins": joins,
                     "planes": planes, "preservation": preservation, "segments": rows})

    def relative(path):
        return str(path.relative_to(BASE))

    write(candidate_checkpoint, {
        "parent_checkpoint": args.parent, "parent_sha256": digest(source),
        "board": relative(target), "sha256": digest(target),
        "closed_joins": [], "parent_remaining_minimum_joins": joins,
        "remaining_minimum_joins": joins, "open_nets": meta["open_nets"],
        "drc": relative(report_path), "drc_counts": drc_counts, "new_drc": [],
        "verification": relative(verified), "verified_pairs": meta["verified_pairs"],
        "scope": "Width coupon for verified series front copper in VBUS_RAW and VBUS_PROTECTED",
        "assembly_ready": False,
    })
    usb_path = run / "usb.json"
    subprocess.run([sys.executable, str(EXPERIMENTS / "usb-current-selector/verify_layout_delta.py"),
                    str(candidate_checkpoint), "--output", str(usb_path)], check=True, capture_output=True)
    usb = json.loads(usb_path.read_text())
    assert usb["layout_sha256"] == digest(target)
    assert usb["validated_layout_pairs"] == len(meta["verified_pairs"])
    assert usb["validated_selector_pairs"] == 4
    (run / "phy-joint.kicad_prl").unlink(missing_ok=True)
    print(candidate_checkpoint, flush=True)
    os._exit(0)


if __name__ == "__main__":
    main()
