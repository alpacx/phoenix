#!/usr/bin/env python3
"""Stage the checkpoint and its project-local footprint libraries in a private directory."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import sys


def prepare(work):
    layout = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
    manifest = layout / "layout-eth-cfg-ext-lcsc.json"
    data = json.loads(manifest.read_text())
    parent_manifest = json.loads((layout / data["parent_checkpoint"]).read_text())
    parent_pcb = layout / parent_manifest["board"]
    assert hashlib.sha256(parent_pcb.read_bytes()).hexdigest() == data["parent_sha256"]
    source = (layout / data["board"]).parent
    work = work.resolve()
    shutil.copyfile(manifest, work / "manifest.json")
    shutil.copyfile(source / "drc.json", work / "baseline-drc.json")
    for suffix in ("pcb", "pro", "dru"):
        name = f"phy-joint.kicad_{suffix}"
        shutil.copyfile(source / name, work / name)

    def stage_library(match):
        library = (source / match[1]).resolve(strict=True)
        shutil.copytree(library, work / "libs" / library.name, dirs_exist_ok=True)
        return "${KIPRJMOD}/libs/" + library.name

    table = re.sub(r'\$\{KIPRJMOD\}/([^"]+)', stage_library, (source / "fp-lib-table").read_text())
    (work / "fp-lib-table").write_text(table)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
