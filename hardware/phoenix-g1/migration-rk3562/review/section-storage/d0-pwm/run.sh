#!/usr/bin/env bash
# Replay from repository root with an empty private CAD_SCRATCH.
set -euo pipefail
out=$(realpath "${CAD_SCRATCH:?}")
m=${CAD_MOUNT:-$out}
cli=${KICAD_CLI:-kicad-cli}
py=${KICAD_PYTHON:-python3}
kit=$(cd "$(dirname "$0")" && pwd)
prev="$kit/../reset-in3"
bash "$prev/setup.sh"
cp "$kit/"{trial,geometry,cam,refill_bounds,collect}.py "$out/"
cp "$prev/collect.py" "$out/reset_checks.py"
cp "$prev/plane_export.py" "$out/"
mkdir "$out/temp" "$out/prior"
cp "$prev/combined/phy-joint.kicad_pcb" "$out/prior/"
cp "$out/prior-combined/"{phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table} "$out/prior/"
test "$("$cli" version)" = '10.0.7'
"$cli" pcb drc --format json -o "$m/fresh.json" "$m/phy-joint.kicad_pcb"
"$py" -B "$m/geometry.py" inventory "$m"
bash "$kit/cases.sh" cut-pwm long-pwm long-cut-d0 long-d0 pwm cut-d0 d0 pwm-usb usb rollback
bash "$kit/export.sh" . d0 prior usb
for name in d0 usb; do
    "$py" -B "$m/geometry.py" reference "$m" "$name"
done
python3 -B "$out/cam.py" "$out" d0 .
python3 -B "$out/cam.py" "$out" usb prior
python3 -B "$out/refill_bounds.py" "$out"
python3 -B "$out/collect.py" "$out"
rel=hardware/phoenix-g1/migration-rk3562/review/section-storage/d0-pwm/combined
mkdir -p "$out/$rel"
cp "$kit/combined/"* "$out/$rel/"
for ext in pcb pro dru; do cmp "$out/$rel/phy-joint.kicad_$ext" "$out/usb/phy-joint.kicad_$ext"; done
"$cli" pcb drc --format json -o "$m/package.json" "$m/$rel/phy-joint.kicad_pcb"
"$py" -B - verify "$m" "$rel" <<'PYTHON'
from collections import Counter
import sys
sys.path.insert(0,sys.argv[2])
import trial as t
import replay as cad
import coupon
actual,parent=[cad.read(cad.root/report) for report in ('package.json','fresh.json')]
assert cad.signatures(actual)==cad.signatures(parent)
assert Counter(map(cad.net,actual['unconnected_items']))==Counter(map(cad.net,parent['unconnected_items']))
b=cad.load(t.path(sys.argv[3]))
cad.check_connectivity(b,cad.read(cad.layout/'layout-c1612-r1503.json')['verified_pairs'])
assert coupon.groups(b)==coupon.groups(cad.load(t.path('prior')))
assert cad.retained(b,t.LINKS)==2
PYTHON
cmp "$out/batch-d0.json" "$kit/batch.json"
