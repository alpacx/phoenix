"""Reload and verify the unchanged RXD2 strap checkpoint after the peripheral screens."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import tempfile

import pcbnew as pcb

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from drc_regression import signatures
from make_join_checkpoint import island_pads, pad_of

CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def plane_snapshot(board):
    report = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        sets = []
        for zone in board.Zones():
            if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
                fills = zone.GetFilledPolysList(layer)
                sets.append({"outlines": fills.OutlineCount(), "area_mm2": fills.Area() / 1e12})
        report[board.GetLayerName(layer)] = sets
    return report


def main():
    checkpoint_path = Path(sys.argv[1]).resolve()
    checkpoint = read(checkpoint_path)
    board_path = checkpoint_path.parent / checkpoint["board"]
    assert digest(board_path) == checkpoint["sha256"]
    board = pcb.LoadBoard(str(board_path))
    board.BuildConnectivity()
    pairs = checkpoint["verified_pairs"]
    for a, z in pairs:
        assert z in island_pads(board, pad_of(board, a)), (a, z)
    initial = read(checkpoint_path.parent / checkpoint["drc"])
    selector = checkpoint_path.parents[1] / "usb-current-selector" / "verify_layout_delta.py"
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        drc_path = temp / "native-drc.json"
        subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(drc_path), str(board_path)],
                       check=True, capture_output=True)
        actual = read(drc_path)
        assert signatures(actual) == signatures(initial)
        assert len(actual["unconnected_items"]) == checkpoint["remaining_minimum_joins"]
        open_nets = {re.search(r"\[(.*?)\]", item["items"][0]["description"])[1]
                     for item in actual["unconnected_items"]}
        assert len(open_nets) == checkpoint["open_nets"]
        usb_path = temp / "usb.json"
        subprocess.run([sys.executable, str(selector), str(checkpoint_path), "--output", str(usb_path)],
                       check=True, capture_output=True)
        usb = read(usb_path)
    assert digest(board_path) == checkpoint["sha256"]
    data = {"source_sha256": checkpoint["sha256"],
            "existing_pairs": len(pairs), "remaining_minimum_joins": len(actual["unconnected_items"]),
            "open_nets": len(open_nets), "native_drc_signatures_preserved": True,
            "drc_counts": dict(Counter(item["type"] for item in actual["violations"])),
            "planes_in_unchanged_board": plane_snapshot(board),
            "rules_sha256": digest(board_path.with_suffix(".kicad_dru")),
            "project_sha256": digest(board_path.with_suffix(".kicad_pro")),
            "usb": usb, "adopted_changes": []}
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
