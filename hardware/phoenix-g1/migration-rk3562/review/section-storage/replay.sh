#!/usr/bin/env bash
# Run from the feature checkout with native KiCad CLI and Python on PATH.
set -euo pipefail

if [[ -n ${CAD_SCRATCH:-} ]]; then
    output="$(realpath "$CAD_SCRATCH")"
    test -d "$output"
    test -z "$(ls -A "$output")"
else
    output="$(mktemp -d "${1:-/tmp}/phoenix-section-storage.XXXXXX")"
fi
mount=${CAD_MOUNT:-$output}
cli=${KICAD_CLI:-kicad-cli}
py=${KICAD_PYTHON:-python3}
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
cp "$kit/"{replay,resume}.py "$output/"
python3 - "$output" "$project" "$mount" <<'PY'
import re
import sys
from pathlib import Path

output, project, mount = map(Path, sys.argv[1:])
libraries = {p.name: p for p in (output / project).rglob('*.pretty')}
tables = [output / 'fp-lib-table',
          output / project / 'experiments/usb-current-selector/fp-lib-table']
for table in tables:
    def resolve(match):
        if match[1].startswith('${KICAD10_FOOTPRINT_DIR}'):
            return match[0]
        return f'(uri "{mount / libraries[Path(match[1]).name].relative_to(output)}")'
    table.write_text(re.sub(r'\(uri "([^"]+)"\)', resolve, table.read_text()))
PY

"$cli" pcb drc --format json -o "$mount/fresh.json" "$mount/phy-joint.kicad_pcb"
"$py" -B "$mount/replay.py" prepare "$mount"
for name in refill surface inner south offset returns usb; do
    "$cli" pcb drc --refill-zones --save-board --format json \
        -o "$mount/$name/drc.json" "$mount/$name/phy-joint.kicad_pcb"
done
"$py" -B "$mount/replay.py" combine-south "$mount"
"$cli" pcb drc --refill-zones --save-board --format json \
    -o "$mount/south-usb/drc.json" "$mount/south-usb/phy-joint.kicad_pcb"
"$py" -B "$mount/replay.py" verify "$mount" > "$output/evidence.json"

"$py" -B "$mount/resume.py" prepare "$mount"
refill_and_reload() {
    "$cli" pcb drc --refill-zones --save-board --format json \
        -o "$mount/$1/refill.json" "$mount/$1/phy-joint.kicad_pcb"
    "$cli" pcb drc --format json \
        -o "$mount/$1/drc.json" "$mount/$1/phy-joint.kicad_pcb"
}
for name in rotate-north rotate-south rotate-west south-return south-inset east-return; do
    refill_and_reload "$name"
done
"$py" -B "$mount/resume.py" combine "$mount" south-return
refill_and_reload south-return-usb
"$py" -B "$mount/resume.py" combine "$mount" south-inset
refill_and_reload south-inset-usb
"$py" -B "$mount/resume.py" verify "$mount" > "$output/resume-evidence.json"
