#!/usr/bin/env python3
"""Stage the pinned LCSC project and the preceding six-layer audit in a private directory."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

review = Path(__file__).resolve().parent
migration = review.parents[1]
checkpoint = migration / "experiments" / "phy-power-parallel"
source = checkpoint / "runs" / "eth-cfg-ext-lcsc"
work = Path(sys.argv[1]).resolve(strict=True)
if any(work.iterdir()):
    raise SystemExit("Use an empty private work directory.")
predecessor = "17814a2439ef18a858fc27c6e1fccbf5f58fb191"
path = "hardware/phoenix-g1/migration-rk3562/review/dfm-lcsc-rail-flying-probe/audit.py"
(work / "predecessor.py").write_bytes(
    subprocess.check_output(["git", "show", f"{predecessor}:{path}"], cwd=review))
shutil.copyfile(review / "topology.py", work / "topology.py")
shutil.copyfile(checkpoint / "layout-eth-cfg-ext-lcsc.json",
                work / "layout-eth-cfg-ext-lcsc.json")
for suffix in ("pcb", "pro", "dru"):
    name = f"phy-joint.kicad_{suffix}"
    shutil.copyfile(source / name, work / name)
shutil.copyfile(source / "drc.json", work / "baseline-drc.json")
(work / "libs").mkdir()


def stage_library(match):
    library = (source / match[1]).resolve(strict=True)
    shutil.copytree(library, work / "libs" / library.name, dirs_exist_ok=True)
    return "${KIPRJMOD}/libs/" + library.name


table = (source / "fp-lib-table").read_text()
(work / "fp-lib-table").write_text(re.sub(r'\$\{KIPRJMOD\}/([^"]+)', stage_library, table))
