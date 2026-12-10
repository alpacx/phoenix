#!/usr/bin/env bash
# Run from the repository root with KiCad CLI and the Python pcbnew bindings.
set -euo pipefail

output="$(mktemp -d "${1:-/tmp}/phoenix-section-usb.XXXXXX")"
echo "$output"
project=hardware/phoenix-g1/migration-rk3562
layout="$project/experiments/phy-power-parallel"
parent="$layout/runs/c1612-r1503"
reservation=f05e79f160033bfa8e4c2653f5d75797ff6f0c64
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
"${KICAD_PYTHON:-python3}" -B "$kit/replay.py" screen "$output"
for name in refill selector; do
    kicad-cli pcb drc --refill-zones --save-board --format json \
        -o "$output/$name/drc.json" "$output/$name/phy-joint.kicad_pcb"
done
"${KICAD_PYTHON:-python3}" -B "$kit/replay.py" verify "$output" > "$output/evidence.json"
