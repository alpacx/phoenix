"""Replay the reviewed PHY RXD2 CAD delta on batch13-pwr-local."""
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
from check_changed_via_returns import compare
from drc_regression import signatures
from make_join_checkpoint import copper, pad_of
from pcb_preservation import verify_preservation

LAYOUT = (Path(__file__).resolve().parents[1]
          / "migration-rk3562/experiments/phy-power-parallel")
SAVED = LAYOUT / "runs/eth-rxd2-local"
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
LAYERS = {"F.Cu": pcb.F_Cu, "B.Cu": pcb.B_Cu}
LOCAL_PAIRS = (
    ("U5.23", "R509.2"), ("U5.24", "R508.2"), ("R508.2", "R525.1"),
    ("U5.28", "C517.1"), ("U5.41", "C517.2"), ("R530.2", "R525.2"),
    ("U5.27", "R512.2"), ("R512.2", "R522.1"),
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identifier(item):
    return item.m_Uuid.AsString()


def apply_geometry(board, geometry):
    removed = [item for item in board.GetTracks()
               if identifier(item) in geometry["removed_copper"]]
    assert {identifier(item) for item in removed} == set(geometry["removed_copper"])
    for item in removed:
        board.Remove(item)
    for pose in geometry["component_placements"]:
        part = board.FindFootprintByReference(pose["reference"])
        layer = LAYERS[pose["side"]]
        if part.GetLayer() != layer:
            part.Flip(part.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
        part.SetOrientationDegrees(pose["angle_deg"])
        part.SetPosition(pcb.VECTOR2I(*pose["at_nm"]))
    for line in geometry["added_copper"]:
        if line["kind"] == "via":
            item = pcb.PCB_VIA(board)
            item.SetViaType(pcb.VIATYPE_THROUGH)
            item.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
            item.SetPosition(pcb.VECTOR2I(*line["at_nm"]))
            item.SetWidth(line["diameter_nm"])
            item.SetDrill(line["drill_nm"])
        else:
            item = pcb.PCB_TRACK(board)
            item.SetLayer(LAYERS[line["layer"]])
            item.SetStart(pcb.VECTOR2I(*line["start_nm"]))
            item.SetEnd(pcb.VECTOR2I(*line["end_nm"]))
            item.SetWidth(line["width_nm"])
        item.SetUuid(pcb.KIID(line["uuid"]))
        item.SetNetCode(board.GetNetcodeFromNetname(line["net"]))
        board.Add(item)
    return removed


def open_counts(drc):
    return Counter(re.search(r"\[(.*?)\]", item["items"][0]["description"]).group(1)
                   for item in drc["unconnected_items"])


def verify_pairs(board, pairs):
    board.BuildConnectivity()
    islands = {}
    for first, second in pairs:
        if first not in islands:
            neighbors = board.GetConnectivity().GetConnectedItems(pad_of(board, first))
            islands[first] = {identifier(item) for item in neighbors}
        assert identifier(pad_of(board, second)) in islands[first], (first, second)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    parser.add_argument("checkpoint", type=Path)
    args = parser.parse_args()
    run = args.run_directory.resolve()
    assert run.parent == LAYOUT / "runs" and args.checkpoint.resolve().parent == LAYOUT
    assert not args.checkpoint.exists()
    run.mkdir(exist_ok=True)
    assert not any(run.iterdir()), run
    geometry = json.loads((SAVED / "geometry.json").read_text())
    parent = json.loads((LAYOUT / geometry["parent_checkpoint"]).read_text())
    original = LAYOUT / parent["board"]
    assert digest(original) == geometry["parent_sha256"] == parent["sha256"]

    for name in ("phy-joint.kicad_pro", "phy-joint.kicad_dru", "fp-lib-table"):
        shutil.copy2(SAVED / name, run / name)
    board = pcb.LoadBoard(str(original))
    retained_handles = apply_geometry(board, geometry)
    assert len(retained_handles) == len(geometry["removed_copper"])
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    target = run / original.name
    pcb.SaveBoard(str(target), board)
    drc_file = run / "drc.json"
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(drc_file), str(target)],
                   check=True, capture_output=True)
    before = json.loads((LAYOUT / parent["drc"]).read_text())
    after = json.loads(drc_file.read_text())
    assert signatures(before) == signatures(after)
    assert open_counts(before) - open_counts(after) == Counter(geometry["open_delta"])
    assert not open_counts(after) - open_counts(before)

    old, new = pcb.LoadBoard(str(original)), pcb.LoadBoard(str(target))
    frozen = pcb.LoadBoard(str(SAVED / original.name))
    assert copper(new) == copper(frozen)
    preservation = verify_preservation(old, new, replaced_copper=geometry["removed_copper"])
    inherited = parent["verified_pairs"]
    verify_pairs(new, inherited + list(LOCAL_PAIRS))
    collisions = lambda model: {(r["reservation"], r["ref"]) for r in screen(model)}
    assert collisions(new) == collisions(old)
    returns = compare(old, new)
    assert all(not row["lost"] for row in returns["samples_by_net_and_layer"].values())

    verification = {
        "sha256": digest(target), "parent_sha256": digest(original),
        "previous_pairs_verified": len(inherited), "local_pairs_verified": len(LOCAL_PAIRS),
        "preservation": preservation, "sampled_returns": returns,
        "native_drc_signatures_unchanged": True, "copper_identical_to_reviewed_candidate": True,
    }
    verification_path = run / "verification.json"
    verification_path.write_text(json.dumps(verification, indent=2) + "\n")
    checkpoint = json.loads((LAYOUT / "layout-eth-rxd2-local.json").read_text())
    checkpoint.update({
        "sha256": verification["sha256"], "board": str(target.relative_to(LAYOUT)),
        "drc": str(drc_file.relative_to(LAYOUT)),
        "verification": str(verification_path.relative_to(LAYOUT)),
    })
    args.checkpoint.write_text(json.dumps(checkpoint, indent=2) + "\n")
    print(json.dumps({"sha256": verification["sha256"], "remaining_minimum_joins": 293}))


if __name__ == "__main__":
    main()
