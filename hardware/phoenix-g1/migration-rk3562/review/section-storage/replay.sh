#!/usr/bin/env bash
# Run from the feature checkout with native KiCad CLI and Python on PATH.
set -euo pipefail

output="$(mktemp -d "${1:-/tmp}/phoenix-section-storage.XXXXXX")"
echo "$output"
project=hardware/phoenix-g1/migration-rk3562
layout="$project/experiments/phy-power-parallel"
parent="$layout/runs/c1612-r1503"
reservation=7dd9a0dd4138b018b25824b10686e0290630312f
kit="$(cd "$(dirname "$0")" && pwd)"

git archive "$reservation" "$project/kicad" \
    "$project/experiments/emmc-system/system/kicad" \
    "$project/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$project/experiments/usb-current-selector" \
    "$layout/hanrun-reviewed.pretty" "$layout/layout-c1612-r1503.json" \
    "$layout/layout-pmic-image-c468.json" "$layout/runs/pmic-image-ldo-c468" \
    "$parent" hardware/phoenix-g1/tools/drc_regression.py | tar -x -C "$output"
cp "$output/$parent/"* "$output/"
python3 - "$output" "$project" <<'PY'
import re
import sys
from pathlib import Path

output, project = map(Path, sys.argv[1:])
libraries = {p.name: p for p in (output / project).rglob('*.pretty')}
tables = [output / 'fp-lib-table',
          output / project / 'experiments/usb-current-selector/fp-lib-table']
for table in tables:
    def resolve(match):
        if match[1].startswith('${KICAD10_FOOTPRINT_DIR}'):
            return match[0]
        return f'(uri "{libraries[Path(match[1]).name]}")'
    table.write_text(re.sub(r'\(uri "([^"]+)"\)', resolve, table.read_text()))
PY

kicad-cli pcb drc --format json -o "$output/fresh.json" "$output/phy-joint.kicad_pcb"
"${KICAD_PYTHON:-python3}" -B "$kit/replay.py" prepare "$output"
for name in refill surface inner south offset returns usb; do
    kicad-cli pcb drc --refill-zones --save-board --format json \
        -o "$output/$name/drc.json" "$output/$name/phy-joint.kicad_pcb"
done
"${KICAD_PYTHON:-python3}" -B "$kit/replay.py" combine-south "$output"
kicad-cli pcb drc --refill-zones --save-board --format json \
    -o "$output/south-usb/drc.json" "$output/south-usb/phy-joint.kicad_pcb"
"${KICAD_PYTHON:-python3}" -B "$kit/replay.py" verify "$output" > "$output/evidence.json"
