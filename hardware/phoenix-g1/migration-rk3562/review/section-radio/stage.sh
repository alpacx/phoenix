#!/usr/bin/env bash
# Run from the repository root. The optional second argument is the absolute
# scratch path as seen by KiCad when using a private container.
set -euo pipefail

work=$1
kicad_work=${2:-$work}
parent=294b5282be5d9ad37dc1f094461fe52a8d2107b6
hardware=hardware/phoenix-g1
migration=$hardware/migration-rk3562
layout=$migration/experiments/phy-power-parallel
selector=$migration/experiments/usb-current-selector
run=$layout/runs/c1612-r1503

mkdir -p "$work"
git archive "$parent" "$migration/kicad" \
    "$migration/experiments/emmc-system/system/kicad" \
    "$migration/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$layout/hanrun-reviewed.pretty" "$layout/layout-c1612-r1503.json" \
    "$layout/layout-pmic-image-c468.json" "$run" "$selector" \
    "$hardware/tools/drc_regression.py" | tar -x -C "$work"

ancestor=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["board"])' \
    "$work/$layout/layout-pmic-image-c468.json")
git archive "$parent" "$layout/$ancestor" | tar -x -C "$work"
for file in phy-joint.kicad_pcb phy-joint.kicad_pro phy-joint.kicad_dru drc.json fp-lib-table; do
    cp "$work/$run/$file" "$work/"
done
cp "$migration/review/section-radio/audit.py" "$work/"

python3 - "$work" "$kicad_work" "$migration" <<'PY'
from pathlib import Path
import re
import sys

work, target = map(Path, sys.argv[1:3])
migration = Path(sys.argv[3])
base = work / migration
experiments = base / "experiments"
libraries = (
    base / "kicad",
    experiments / "emmc-system/system/kicad",
    experiments / "phy-power-parallel",
    experiments / "phy-compact-inductor",
)


def resolve_uri(match):
    uri = match[1]
    if uri.startswith("${KICAD10_FOOTPRINT_DIR}"):
        return match[0]
    for folder in libraries:
        candidate = folder / Path(uri).name
        if candidate.is_dir():
            return f'(uri "{target / candidate.relative_to(work)}")'
    raise FileNotFoundError(uri)


for table in (work / "fp-lib-table", experiments / "usb-current-selector/fp-lib-table"):
    table.write_text(re.sub(r'\(uri "([^"]+)"\)', resolve_uri, table.read_text()))
PY
