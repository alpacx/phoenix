"""Replay the front-side RXD2 strap layout on the integrated RXD2 checkpoint."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess

import pcbnew as pcb

from audit_mount_component_reservations import screen
from drc_regression import signatures
from make_join_checkpoint import copper, pad_of
from pcb_preservation import verify_preservation
from rebuild_eth_rxd2_local import (
    CLI, LAYOUT, apply_geometry, digest, identifier, open_counts, verify_pairs,
)

SAVED = LAYOUT / "runs/eth-rxd2-strap"
LOCAL = [
    ("U5.23", "R509.2"), ("U5.23", "R524.1"), ("R509.2", "R524.1"),
    ("R524.2", "C517.2"), ("C517.2", "U5.41"), ("U5.24", "R508.2"),
    ("R508.2", "R525.1"), ("R512.2", "R522.1"),
]


def polygon(item, layer, mode):
    outline = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(outline, layer, 0, 500, mode)
    return outline


def ground(board, layer):
    fill = pcb.SHAPE_POLY_SET()
    for z in board.Zones():
        if z.GetNetname() == "GND" and z.HasFilledPolysForLayer(layer):
            fill.BooleanAdd(z.GetFilledPolysList(layer))
    assert fill.Area() > 0
    return fill


def ground_difference(old, new):
    results = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        before, after = ground(old, layer), ground(new, layer)
        lost, gained = pcb.SHAPE_POLY_SET(before), pcb.SHAPE_POLY_SET(after)
        lost.BooleanSubtract(after)
        gained.BooleanSubtract(before)
        assert not lost.Area() and not gained.Area()
        results[new.GetLayerName(layer)] = {"lost_mm2": 0, "gained_mm2": 0}
    return results


def linked(board, first, second):
    board.BuildConnectivity()
    return identifier(pad_of(board, second)) in {
        identifier(item) for item in board.GetConnectivity().GetConnectedItems(pad_of(board, first))
    }


def verify_candidate(seed, target, baseline_drc, candidate_drc, parent, geometry):
    baseline, saved = pcb.LoadBoard(str(seed)), pcb.LoadBoard(str(target))
    assert signatures(baseline_drc) == signatures(candidate_drc)
    assert open_counts(baseline_drc) - open_counts(candidate_drc) == {"PHY_RXD2": 1}
    assert not open_counts(candidate_drc) - open_counts(baseline_drc)
    previous = copper(baseline)
    actual = copper(saved)
    assert all(actual[key] == value for key, value in previous.items())
    added_ids = set(actual) - set(previous)
    new_copper = [t for t in saved.GetTracks() if identifier(t) in added_ids]
    assert all(t.GetLayer() == pcb.F_Cu and t.GetWidth() == 200000
               and not isinstance(t, pcb.PCB_VIA) for t in new_copper)
    assert added_ids == {row["uuid"] for row in geometry["added_copper"]}
    preservation = verify_preservation(baseline, saved)
    verify_pairs(saved, parent["verified_pairs"] + LOCAL)
    reservations = lambda b: {(r["reservation"], r["ref"]) for r in screen(b)}
    assert reservations(baseline) == reservations(saved)

    planes = ground_difference(baseline, saved)
    branch = [t for t in new_copper if t.GetNetname() == "PHY_RXD2"]
    return_branch = [t for t in new_copper if t.GetNetname() == "GND"]
    foil = pcb.SHAPE_POLY_SET()
    for t in branch:
        foil.BooleanAdd(polygon(t, pcb.F_Cu, pcb.ERROR_OUTSIDE))
    foil.BooleanSubtract(ground(saved, pcb.In1_Cu))
    assert not foil.Area(), foil.Area()
    contacts = {}
    for key, tracks in (("R524.1", branch), ("R509.2", branch),
                        ("R524.2", return_branch), ("C517.2", return_branch)):
        pad = polygon(pad_of(saved, key), pcb.F_Cu, pcb.ERROR_INSIDE)
        approach = pcb.SHAPE_POLY_SET()
        for t in tracks:
            approach.BooleanAdd(polygon(t, pcb.F_Cu, pcb.ERROR_INSIDE))
        pad.BooleanIntersection(approach)
        assert pad.Area() > 0
        contacts[key] = pad.Area() / 1e12

    saved.Remove(max(branch, key=lambda t: t.GetLength()))
    assert not linked(saved, "R524.1", "R509.2")
    assert linked(saved, "U5.23", "R509.2")
    saved.Remove(next(t for t in return_branch if t.GetStart() == pad_of(saved, "R524.2").GetPosition()))
    assert not linked(saved, "R524.2", "C517.2")
    assert linked(saved, "C517.2", "U5.41")
    return {
        "parent_sha256": digest(seed), "sha256": digest(target),
        "remaining_minimum_joins": len(candidate_drc["unconnected_items"]),
        "open_nets": len(open_counts(candidate_drc)),
        "previous_pairs_verified": len(parent["verified_pairs"]),
        "local_pairs_verified": LOCAL, "preservation": preservation,
        "plane_differences": planes, "new_signal_uncovered_in1_mm2": 0,
        "native_drc_signatures_unchanged": True, "new_through_vias": 0,
        "pad_overlap_lower_bound_mm2": contacts,
        "signal_length_mm": sum(pcb.ToMM(t.GetLength()) for t in branch),
        "ground_length_mm": sum(pcb.ToMM(t.GetLength()) for t in return_branch),
        "cut_tests": {"strap_signal": True, "strap_return": True},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    run = args.run.resolve()
    assert run.parent == LAYOUT / "runs" and args.checkpoint.resolve().parent == LAYOUT
    assert not args.checkpoint.exists()
    geometry = json.loads((SAVED / "geometry.json").read_text())
    parent = json.loads((LAYOUT / geometry["parent_checkpoint"]).read_text())
    seed = LAYOUT / parent["board"]
    assert digest(seed) == geometry["parent_sha256"] == parent["sha256"]
    run.mkdir(exist_ok=True)
    assert not any(run.iterdir())
    for name in ("phy-joint.kicad_pro", "phy-joint.kicad_dru", "fp-lib-table"):
        shutil.copy2(seed.parent / name, run / name)
    board = pcb.LoadBoard(str(seed))
    removed = apply_geometry(board, geometry)
    assert not removed
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    target = run / seed.name
    pcb.SaveBoard(str(target), board)
    drc = run / "drc.json"
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(drc), str(target)],
                   check=True, capture_output=True)
    old_drc = json.loads((LAYOUT / parent["drc"]).read_text())
    new_drc = json.loads(drc.read_text())
    proof = verify_candidate(seed, target, old_drc, new_drc, parent, geometry)
    proof_file = run / "verification.json"
    proof_file.write_text(json.dumps(proof, indent=2) + "\n")
    checkpoint = {
        "board": str(target.relative_to(LAYOUT)), "drc": str(drc.relative_to(LAYOUT)),
        "verification": str(proof_file.relative_to(LAYOUT)),
        "sha256": proof["sha256"], "parent_checkpoint": geometry["parent_checkpoint"],
        "parent_sha256": parent["sha256"], "remaining_minimum_joins": proof["remaining_minimum_joins"],
        "parent_remaining_minimum_joins": parent["remaining_minimum_joins"],
        "open_nets": proof["open_nets"], "drc_counts": dict(Counter(v["type"] for v in new_drc["violations"])),
        "new_drc": [], "closed_joins": [{"net": "PHY_RXD2", "pads": ["R509.2", "R524.1"],
                                       "width": .2, "length_mm": proof["signal_length_mm"], "via_count": 0}],
        "verified_pairs": parent["verified_pairs"] + [["R509.2", "R524.1"]],
        "assembly_ready": False,
        "scope": "Native CAD strap continuity and reference planes only. RGMII timing, strap power-up, and fab await qualification.",
    }
    args.checkpoint.write_text(json.dumps(checkpoint, indent=2) + "\n")
    print(json.dumps({"sha256": proof["sha256"], "remaining_minimum_joins": proof["remaining_minimum_joins"]}))


if __name__ == "__main__":
    main()
