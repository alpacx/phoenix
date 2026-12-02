from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

root = Path("/repo/hardware/phoenix-g1/migration-rk3562/experiments")
selector = root / "usb-current-selector"
layout = root / "phy-power-parallel"
base = json.loads((layout / "layout-eth-cfg-ext.json").read_text())
script = selector / "verify_layout_delta.py"
work = Path("/work")
for side in ("before", "after"):
    path = Path("/tmp/verify") / side / "phy-joint.kicad_pcb"
    checkpoint = dict(base, board=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    if side == "after":
        checkpoint["verified_pairs"] = [*base["verified_pairs"], ["J2.P10", "J2.SHIELD0"]]
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp)
        for name in ("phy-joint.kicad_pro", "phy-joint.kicad_dru"):
            shutil.copy2(selector / name, dest / name)
        source = layout / "runs" / "eth-cfg-ext"
        libraries = (source / "fp-lib-table").read_text().replace("${KIPRJMOD}", str(source))
        (dest / "fp-lib-table").write_text(libraries)
        candidate = dest / "checkpoint.json"
        candidate.write_text(json.dumps(checkpoint))
        board = dest / "phy-joint.kicad_pcb"
        for flag in ("--write-temporary-board", "--check-temporary-board"):
            subprocess.run([sys.executable, "-B", str(script), str(candidate), flag, str(board)], check=True)
        subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o",
                        str(work / f"drc-usb-{side}.json"), str(board)], check=True)
        shutil.copyfile(board, work / f"board-usb-{side}.kicad_pcb")
