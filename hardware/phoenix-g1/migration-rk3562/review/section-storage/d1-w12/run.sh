#!/usr/bin/env bash
# From the repository root with an empty CAD_SCRATCH.
set -euo pipefail
out=$(realpath "${CAD_SCRATCH:?}")
m=${CAD_MOUNT:-$out}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
rel=hardware/phoenix-g1/migration-rk3562/review/section-storage/d1-w12
kit=$PWD/$rel
prev=$kit/../d1-a4
bash "$kit/../reset-in3/setup.sh"
cp "$kit/"{delta,verify,measure,collect}.py "$out/"
cp "$kit/parent-edges.json" "$out/"
cp "$prev/"{trial,groups,cam}.py "$out/"
cp "$prev/batch.json" "$out/d1-batch.json"
cp "$kit/../reset-in3/collect.py" "$out/reset_checks.py"
mkdir "$out/temp" "$out/A"
test "$("$cli" version)" = '10.0.7'
cp "$prev/combined/phy-joint.kicad_pcb" "$out/A/"
cp "$out/prior-combined/"{phy-joint.kicad_dru,phy-joint.kicad_pro,fp-lib-table} "$out/A/"
for ext in dru pro; do cmp "$out/A/phy-joint.kicad_$ext" "$prev/combined/phy-joint.kicad_$ext"; done
"$cli" pcb drc --format json -o "$m/A/drc.json" "$m/A/phy-joint.kicad_pcb"
for case in cut B inverse; do
    "$py" -B "$m/delta.py" "$case" "$m"
    board="$m/$case/phy-joint.kicad_pcb"
    "$cli" pcb drc --refill-zones --save-board --format json -o "$m/$case/refill.json" "$board"
    "$cli" pcb drc --format json -o "$m/$case/drc.json" "$board"
done
"$py" -B "$m/verify.py" verify "$m"
bash "$kit/../d0-pwm/export.sh" A B
python3 -B "$out/measure.py" "$out"
mkdir -p "$out/$rel/combined"
cp "$kit/combined/"* "$out/$rel/combined/"
for ext in dru pro pcb; do cmp "$out/B/phy-joint.kicad_$ext" "$out/$rel/combined/phy-joint.kicad_$ext"; done
"$cli" pcb drc --format json -o "$m/package-drc.json" "$m/$rel/combined/phy-joint.kicad_pcb"
"$py" -B "$m/collect.py" collect "$m"
cmp "$out/batch.json" "$kit/batch.json"
