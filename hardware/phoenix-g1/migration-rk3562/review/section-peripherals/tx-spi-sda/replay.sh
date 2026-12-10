#!/bin/bash
set -euo pipefail
out=$(realpath "${1:?directory vuota}")
test -d "$out" && test -z "$(ls -A "$out")"
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals
cli=${KICAD_CLI:-kicad-cli}
ki=${KICAD_PYTHON:-python3}
view=${CAD_REPLAY_ROOT:-$out}
mkdir "$out/temp"
test "$("$cli" version)" = 10.0.7
bash "$kit/j3-rx/prepare.sh" "$out"
cp "$kit/gpio0-rx/"{pose.py,verify_gpio.py,inventory.py} "$out/"
cp "$kit/tx-spi-sda/"*.py "$out/"
for s in base gap pose coupon undo; do
    mkdir "$out/$s"
    cp "$out/rail-usb/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$out/$s/"
done
cp "$kit/gpio0-pth/combinato/phy-joint.kicad_pcb" "$out/base/"
drc() {
    "$cli" pcb drc --refill-zones --save-board --format json -o "$view/$1/drc.json" "$view/$1/phy-joint.kicad_pcb"
}
drc parent
"$ki" "$view/inventory.py"
cmp "$out/parent-groups.json" "$kit/gpio0-rx/parent-groups.json"
drc base
"$ki" "$view/route.py" gap base
drc gap
"$ki" "$view/route.py" pose gap
drc pose
"$ki" "$view/check.py" gap
"$ki" "$view/check.py" pose
"$ki" "$view/route.py" coupon pose
drc coupon
"$ki" "$view/check.py" coupon
"$ki" "$view/route.py" undo coupon
drc undo
"$ki" "$view/check.py" undo
cmp "$out/undo/phy-joint.kicad_pcb" "$kit/gpio0-pth/combinato/phy-joint.kicad_pcb"
cmp "$out/coupon/phy-joint.kicad_pcb" "$kit/tx-spi-sda/combinato/phy-joint.kicad_pcb"
"$ki" "$view/escape.py"
for s in base pose coupon; do
    "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,Edge.Cuts \
        -o "$view/$s/gerber" "$view/$s/phy-joint.kicad_pcb"
    "$cli" pcb export drill -o "$view/$s/drill/" "$view/$s/phy-joint.kicad_pcb"
done
python3 "$out/plots.py"
for item in escape.json cam-tx.json cam-tx.zip; do
    cmp "$out/$item" "$kit/tx-spi-sda/evidenze/$item"
done
for s in gap pose coupon undo; do
    cmp "$out/$s/before.json" "$kit/tx-spi-sda/evidenze/$s-before.json"
    cmp "$out/$s/checks.json" "$kit/tx-spi-sda/evidenze/$s-checks.json"
done
"$ki" "$view/inherited.py"
cmp "$out/inherited.json" "$kit/tx-spi-sda/evidenze/inherited.json"
