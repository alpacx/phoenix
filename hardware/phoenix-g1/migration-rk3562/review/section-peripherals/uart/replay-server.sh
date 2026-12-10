#!/bin/bash
set -euo pipefail

out=$(realpath "$1")
test -d "$out"
test -z "$(ls -A "$out")"
cad_out=${CAD_REPLAY_ROOT:-$out}
ki=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
project=hardware/phoenix-g1/migration-rk3562
tools=hardware/phoenix-g1/tools
layout="$project/experiments/phy-power-parallel"
parent="$layout/runs/c1612-r1503"
selector="$project/experiments/usb-current-selector"
kit="$project/review/section-peripherals/uart"

git archive a6e7287 "$parent" "$layout/layout-c1612-r1503.json" \
    "$layout/layout-pmic-image-c468.json" "$layout/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" \
    "$layout/hanrun-reviewed.pretty" "$selector" "$project/experiments/emmc-system/system/kicad" \
    "$project/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$tools/drc_regression.py" "$tools/screen_exp_sda_soc.py" "$tools/pcb_bounds.py" | tar -x -C "$out"

mkdir "$out/refill" "$out/combined"
cp "$out/$parent/"* "$out/refill/"
cp "$out/$parent/phy-joint.kicad_pcb" "$out/"
cp "$out/$selector/phy-joint.kicad_pro" "$out/$selector/phy-joint.kicad_dru" \
    "$out/$selector/fp-lib-table" "$out/combined/"
cp "$kit/verify_server.py" "$out/"
python3 "$kit/screen_server.py" "$out/$tools" "$out"

python3 - "$out" "$cad_out" "$project" <<'PY'
from pathlib import Path
import re
import sys

out, cad_out, project = map(Path, sys.argv[1:])
libraries = {p.name: cad_out / p.relative_to(out) for p in (out / project).rglob("*.pretty")}
for table in (out / "refill/fp-lib-table", out / "combined/fp-lib-table"):
    table.write_text(re.sub(r'\(uri "([^"]+)"\)',
                            lambda m: f'(uri "{libraries.get(Path(m[1]).name, m[1])}")',
                            table.read_text()))
PY

"$cli" pcb drc --refill-zones --save-board --format json -o "$cad_out/refill/drc.json" \
    "$cad_out/refill/phy-joint.kicad_pcb"
"$ki" "$cad_out/$selector/verify_layout_delta.py" "$cad_out/$layout/layout-c1612-r1503.json" \
    --write-temporary-board "$cad_out/combined/phy-joint.kicad_pcb"
"$cli" pcb drc --format json -o "$cad_out/combined/drc.json" "$cad_out/combined/phy-joint.kicad_pcb"
"$ki" "$cad_out/verify_server.py" "$cad_out/$parent" "$cad_out/refill" "$cad_out/combined" \
    "$cad_out/$selector" > "$out/replay-server.json"

{
for pad in U1.Y26 U1.Y25 J3.25 J3.26; do
    for width in nominal diagnostic; do
        "$ki" "$cad_out/uart_fixed.py" "$pad" "$width"
    done
done
for pad in U10.B1 U10.A3; do
    "$ki" "$cad_out/uart_fixed.py" "$pad" nominal
done
} | jq -s 'map(.sites |= map({length_mm, via_nm: .path_nm[-1]}) |
               .single_obstacle_candidates |= map(del(.path_nm)))' > "$out/screen-server.json"
