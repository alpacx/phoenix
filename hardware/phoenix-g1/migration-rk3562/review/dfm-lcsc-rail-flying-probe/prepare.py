#!/usr/bin/env python3
"""Stage the pinned checkpoint and resolve its project libraries in a private directory."""
from pathlib import Path
import re
import shutil
import sys


def prepare(review, work):
    checkpoint = review.parents[1] / "experiments" / "phy-power-parallel"
    source = checkpoint / "runs" / "eth-cfg-ext-lcsc"
    shutil.copyfile(checkpoint / "layout-eth-cfg-ext-lcsc.json",
                    work / "layout-eth-cfg-ext-lcsc.json")
    for suffix in ("pcb", "pro", "dru"):
        name = f"phy-joint.kicad_{suffix}"
        shutil.copyfile(source / name, work / name)
    shutil.copyfile(source / "drc.json", work / "baseline-drc.json")
    shutil.copyfile(review / "audit.py", work / "audit.py")
    libraries = work / "libs"
    libraries.mkdir()

    def stage_library(match):
        library = (source / match[1]).resolve(strict=True)
        shutil.copytree(library, libraries / library.name)
        return "${KIPRJMOD}/libs/" + library.name

    table = (source / "fp-lib-table").read_text()
    table = re.sub(r'\$\{KIPRJMOD\}/([^"]+)', stage_library, table)
    (work / "fp-lib-table").write_text(table)


if __name__ == "__main__":
    prepare(Path(__file__).resolve().parent, Path(sys.argv[1]).resolve())
