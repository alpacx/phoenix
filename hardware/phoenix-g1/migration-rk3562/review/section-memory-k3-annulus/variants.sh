#!/usr/bin/env bash
# Execute from repository root after the isolated F3 replay in the same scratch tree.
set -euo pipefail
w=$(realpath "${1:?private scratch}")
m=${CAD_MOUNT:-$w}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
r=hardware/phoenix-g1/migration-rk3562/review
d=$r/section-memory-k3-annulus
s=hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector/verify_layout_delta.py
cmp "$w/F3/phy-joint.kicad_pcb" "$r/section-memory-f3/f3-only.kicad_pcb"
test "$("$cli" version)" = 10.0.7
mkdir "$w/control"
cp "$r/section-memory-f3-margin/boards/k3-only.kicad_pcb" "$w/control/phy-joint.kicad_pcb"
echo "d2282f8049819cf93f9d485ba1f4fd2d726314c5a892a0be32273f4a3e2ac388  $w/control/phy-joint.kicad_pcb" | sha256sum -c
cp "$w/"{phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table} "$w/control/"
cp "$r/section-memory-f3-margin/"{coupons,selector}.py "$d/resize.py" "$w/"
for v in k3-470 k3-500 k3-470-repeat k3-500-repeat; do
    mkdir "$w/$v"
    cp "$w/"{phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table} "$w/$v/"
    "$py" "$m/resize.py" "$m" "$v"
done
for v in k3-470 k3-500; do
    cmp "$w/$v/phy-joint.kicad_pcb" "$w/$v-repeat/phy-joint.kicad_pcb"
    cmp "$w/$v/delta.json" "$w/$v-repeat/delta.json"
    cp "$r/section-memory-f3-margin/evidence/k3-registered-returns.json" "$w/$v/returns.json"
    "$cli" pcb drc --format json -o "$m/$v/drc.json" "$m/$v/phy-joint.kicad_pcb"
    "$py" "$m/selector.py" "$m" "$v"
    "$py" "$m/$s" "$m/$v/selector-manifest.json" --write-temporary-board "$m/$v-usb/phy-joint.kicad_pcb"
    "$cli" pcb drc --format json -o "$m/$v-usb/drc.json" "$m/$v-usb/phy-joint.kicad_pcb"
    "$py" "$m/$s" "$m/$v/selector-manifest.json" --check-temporary-board "$m/$v-usb/phy-joint.kicad_pcb"
done
for v in control k3-470 k3-500; do
    "$cli" pcb export drill --excellon-separate-th -o "$m/$v/drill/" "$m/$v/phy-joint.kicad_pcb"
    "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu -o "$m/$v/gerber/" "$m/$v/phy-joint.kicad_pcb"
done
