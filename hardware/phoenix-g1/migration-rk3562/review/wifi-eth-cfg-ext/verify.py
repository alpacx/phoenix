"""Recheck the accepted board and USB selector using only temporary project copies."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import pcbnew as pcb

TOOLS = Path(__file__).resolve().parents[3] / "tools"
sys.path.insert(0, str(TOOLS))
from drc_regression import signatures
from make_join_checkpoint import island_pads, pad_of

CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def main():
    checkpoint_path = Path(sys.argv[1]).resolve()
    checkpoint = read(checkpoint_path)
    root = checkpoint_path.parent
    source = root / checkpoint["board"]
    sha_start = sha(source)
    assert sha_start == checkpoint["sha256"]
    baseline = read(root / checkpoint["drc"])
    usb_tool = root.parent / "usb-current-selector" / "verify_layout_delta.py"
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        for suffix in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            shutil.copy2(source.with_suffix(suffix), folder)
        table = (source.parent / "fp-lib-table").read_text()
        (folder / "fp-lib-table").write_text(table.replace("${KIPRJMOD}", str(source.parent)))
        board = folder / source.name
        output = folder / "drc.json"
        subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(output), str(board)],
                       check=True, capture_output=True)
        actual = read(output)
        assert signatures(actual) == signatures(baseline)
        assert len(actual["unconnected_items"]) == checkpoint["remaining_minimum_joins"]
        reloaded = pcb.LoadBoard(str(board))
        reloaded.BuildConnectivity()
        for a, b in checkpoint["verified_pairs"]:
            assert b in island_pads(reloaded, pad_of(reloaded, a)), (a, b)
        usb_path = folder / "usb.json"
        subprocess.run([sys.executable, "-B", str(usb_tool), str(checkpoint_path), "--output", str(usb_path)],
                       check=True, capture_output=True)
        usb = read(usb_path)
    assert sha(source) == sha_start
    data = {"source_sha256": sha_start, "minimum_joins": len(actual["unconnected_items"]),
            "open_nets": checkpoint["open_nets"], "exact_drc_signature_equal": True,
            "drc_counts": dict(Counter(item["type"] for item in actual["violations"])),
            "existing_pairs": len(checkpoint["verified_pairs"]), "usb": usb, "adopted": False}
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
