#!/usr/bin/env bash
# Prepare an empty private directory with the original project and libraries.
set -euo pipefail
out=$(realpath "${CAD_SCRATCH:?}")
test -z "$(ls -A "$out")"
mount=${CAD_MOUNT:-$out}
kit=$(cd "$(dirname "$0")" && pwd)
proj=hardware/phoenix-g1/migration-rk3562
layout=$proj/experiments/phy-power-parallel
parent=0c3262e89f03c7a06e5e65ed87339e4f61a7fd26
git archive "$parent" "$proj/kicad" "$proj/experiments/emmc-system/system/kicad" \
    "$proj/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$proj/experiments/usb-current-selector" "$layout/hanrun-reviewed.pretty" \
    "$layout/layout-c1612-r1503.json" "$layout/runs/c1612-r1503" \
    "$layout/layout-pmic-image-c468.json" "$layout/runs/pmic-image-ldo-c468" \
    hardware/phoenix-g1/tools/drc_regression.py | tar -x -C "$out"
cp "$out/$layout/runs/c1612-r1503/"* "$out/"
cp "$kit/../replay.py" "$kit/../reset-in2/coupon.py" "$out/"
python3 - "$out" "$mount" <<'PY'
import re,sys
from pathlib import Path
out,mount=map(Path,sys.argv[1:])
libs={p.name:p.relative_to(out) for p in out.rglob("*.pretty")}
for table in (out/'fp-lib-table',next(out.rglob('usb-current-selector/fp-lib-table'))):
    def resolve(m):
        return m[0] if m[1].startswith('${KICAD10_FOOTPRINT_DIR}') else f'(uri "{mount/libs[Path(m[1]).name]}")'
    table.write_text(re.sub(r'\(uri "([^"]+)"\)',resolve,table.read_text()))
PY
mkdir "$out/prior-combined"
cp "$out/$proj/experiments/usb-current-selector/"{phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table} "$out/prior-combined/"
cp "$kit/../reset-in2/combined.kicad_pcb" "$out/prior-combined/phy-joint.kicad_pcb"
git show b01aa057744a5709bcc184cd026555ba2ce89b4a:hardware/phoenix-g1/migration-rk3562/review/section-memory-k3-annulus/export_geometry.py > "$out/export_geometry.py"
cp "$kit/"{access,window}.py "$out/"
cp "$kit/returns.py" "$out/reference_paths.py"
cp "$kit/fabrication.py" "$out/"
echo "808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277  $out/$layout/layout-c1612-r1503.json" | sha256sum -c
