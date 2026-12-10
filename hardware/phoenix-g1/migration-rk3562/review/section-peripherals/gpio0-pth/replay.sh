#!/bin/bash
set -euo pipefail
out=$(realpath "${1:?directory di output vuota}")
test -d "$out" && test -z "$(ls -A "$out")"
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals
cli=${KICAD_CLI:-kicad-cli}
ki=${KICAD_PYTHON:-python3}
view=${CAD_REPLAY_ROOT:-$out}
mkdir "$out/temp"
test "$("$cli" version)" = "10.0.7"
bash "$kit/j3-rx/prepare.sh" "$out"
cp "$kit/gpio0-rx/"{pose.py,verify_gpio.py,inventory.py} "$out/"
cp "$kit/gpio0-pth/"*.py "$out/"
for s in coupon reduced undo; do
    mkdir "$out/$s"
    cp "$out/rail-usb/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$out/$s/"
done
cp "$kit/gpio0-rx/coupon/phy-joint.kicad_pcb" "$out/coupon/"
for s in parent coupon reduced undo; do
    if [[ $s == reduced || $s == undo ]]; then "$ki" "$view/resize.py" "$s"; fi
    "$cli" pcb drc --refill-zones --save-board --format json -o "$view/$s/drc.json" "$view/$s/phy-joint.kicad_pcb"
    if [[ $s == reduced || $s == coupon ]]; then
        "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu -o "$view/$s/gerber" "$view/$s/phy-joint.kicad_pcb"
        "$cli" pcb export drill -o "$view/$s/drill/" "$view/$s/phy-joint.kicad_pcb"
    fi
done
"$ki" "$view/verify_pth.py"
"$ki" "$view/inventory.py"
"$ki" "$view/launches.py"
python3 "$out/verify_cam.py"
cmp "$out/parent-groups.json" "$kit/gpio0-rx/parent-groups.json"
cmp "$out/undo/phy-joint.kicad_pcb" "$kit/gpio0-rx/coupon/phy-joint.kicad_pcb"
cmp "$out/reduced/phy-joint.kicad_pcb" "$kit/gpio0-pth/combinato/phy-joint.kicad_pcb"
for f in verification.json preimages-pth.json launches.json cam-pth.json cam-pth.zip; do
    cmp "$out/$f" "$kit/gpio0-pth/$f"
done
