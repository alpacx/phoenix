#!/bin/bash
set -euo pipefail
out=$(mktemp -d /tmp/phoenix-uart-replay.XXXXXX)
echo "$out" >&2
project=hardware/phoenix-g1/migration-rk3562
layout="$project/experiments/phy-power-parallel"
parent="$layout/runs/c1612-r1503"
selector="$project/experiments/usb-current-selector"
kit="$project/review/section-peripherals/uart"
ki=${KICAD_PYTHON:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3}
export KICAD_CLI=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
# Export only the runtime dependencies for the parent and USB comparison.
git archive 40750420 "$project/experiments/emmc-system/system/kicad"     "$project/experiments/phy-compact-inductor/Phoenix_Compact.pretty"     "$layout/hanrun-reviewed.pretty" "$layout/layout-pmic-image-c468.json"     "$layout/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb"     "$selector" hardware/phoenix-g1/tools/drc_regression.py | tar -x -C "$out"
mkdir -p "$out/$parent" "$out/refill"
cp "$layout/layout-c1612-r1503.json" "$out/$layout/"
cp "$parent/"* "$out/$parent/"
cp "$parent/"* "$out/refill/"
python3 - "$out" "$project" "$selector" <<'PY'
from pathlib import Path
import re
import sys
out, project, selector = map(Path, sys.argv[1:])
libraries = {p.name: p for p in (out / project).rglob("*.pretty")}
for table in (out / "refill/fp-lib-table", out / selector / "fp-lib-table"):
    def resolve(match):
        if match[1].startswith("${KICAD10_FOOTPRINT_DIR}"):
            return match[0]
        return f'(uri "{libraries[Path(match[1]).name]}")'
    table.write_text(re.sub(r'\(uri "([^"]+)"\)', resolve, table.read_text()))
PY
"$KICAD_CLI" pcb drc --refill-zones --save-board --format json \
    -o "$out/refill/drc.json" "$out/refill/phy-joint.kicad_pcb" >&2
"$ki" "$out/$selector/verify_layout_delta.py" "$out/$layout/layout-c1612-r1503.json" \
    --output "$out/usb.json"
PYTHONPATH="$out/$selector" "$ki" "$kit/check_parent.py" "$out/$parent" "$out/refill" "$out/usb.json"
