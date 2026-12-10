#!/usr/bin/env bash
# Run from the repository root with an empty private CAD_SCRATCH.
set -euo pipefail
out=$(realpath "${CAD_SCRATCH:?}")
m=${CAD_MOUNT:-$out}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
rel=hardware/phoenix-g1/migration-rk3562/review/section-storage/d1-a4
kit=$PWD/$rel
prev=$kit/../d0-pwm
bash "$kit/../reset-in3/setup.sh"
cp "$kit/"{trial,cam,groups,collect}.py "$kit/parent-edges.json" "$out/"
cp "$kit/../reset-in3/collect.py" "$out/reset_checks.py"
mkdir "$out/temp" "$out/A"
test "$("$cli" version)" = '10.0.7'
cp "$prev/combined/phy-joint.kicad_pcb" "$out/A/"
cp "$out/prior-combined/"{phy-joint.kicad_dru,phy-joint.kicad_pro,fp-lib-table} "$out/A/"
for ext in dru pro; do cmp "$out/A/phy-joint.kicad_$ext" "$prev/combined/phy-joint.kicad_$ext"; done
"$cli" pcb drc --format json -o "$m/A/drc.json" "$m/A/phy-joint.kicad_pcb"
for case in B inverse; do
    "$py" -B "$m/trial.py" "$case" "$m"
    board="$m/$case/phy-joint.kicad_pcb"
    "$cli" pcb drc --refill-zones --save-board --format json -o "$m/$case/refill.json" "$board"
    "$cli" pcb drc --format json -o "$m/$case/drc.json" "$board"
done
"$py" -B "$m/trial.py" verify "$m"
"$py" -B "$m/groups.py" groups "$m"
bash "$prev/export.sh" A B
python3 -B "$out/cam.py" "$out"
mkdir -p "$out/$rel/combined"
cp "$kit/combined/"* "$out/$rel/combined/"
for ext in pcb pro dru; do cmp "$out/B/phy-joint.kicad_$ext" "$kit/combined/phy-joint.kicad_$ext"; done
"$cli" pcb drc --format json -o "$m/package-drc.json" "$m/$rel/combined/phy-joint.kicad_pcb"
"$py" -B "$m/collect.py" collect "$m"
cmp "$out/batch.json" "$kit/batch.json"
