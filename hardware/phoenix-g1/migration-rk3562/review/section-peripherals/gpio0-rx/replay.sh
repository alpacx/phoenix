#!/bin/bash
set -euo pipefail
out=$(realpath "${1:?directory vuota}")
test -d "$out" && test -z "$(ls -A "$out")"
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals
cli=${KICAD_CLI:-kicad-cli}
ki=${KICAD_PYTHON:-python3}
view=${CAD_REPLAY_ROOT:-$out}
bash "$kit/j3-rx/prepare.sh" "$out"
cp "$kit/gpio0-rx/"*.py "$out/"
cp "$kit/inventario.json" "$out/inventory.json"
mkdir "$out/temp"
for s in base gap gpio coupon undo; do
    mkdir "$out/$s"
    cp "$out/rail-usb/"{fp-lib-table,phy-joint.kicad_dru,phy-joint.kicad_pro} "$out/$s/"
done
cp "$kit/j3-rx/dorsale-usb/phy-joint.kicad_pcb" "$out/base/"
for s in parent base gap gpio coupon undo; do
    if [[ $s != base && $s != parent ]]; then "$ki" "$view/pose.py" "$s"; fi
    "$cli" pcb drc --refill-zones --save-board --format json -o "$view/$s/drc.json" "$view/$s/phy-joint.kicad_pcb"
done
for s in gpio coupon; do
    "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu -o "$view/$s/gerber" "$view/$s/phy-joint.kicad_pcb"
    "$cli" pcb export drill -o "$view/$s/drill/" "$view/$s/phy-joint.kicad_pcb"
done
"$ki" "$view/verify_gpio.py"
"$ki" "$view/inventory.py"
python3 "$out/measure.py"
"$ki" "$view/tx_window.py"
bash "$kit/gpio0-rx/other_terminals.sh" "$out" "$view" "$ki"
cmp "$out/undo/phy-joint.kicad_pcb" "$kit/j3-rx/dorsale-usb/phy-joint.kicad_pcb"
for report in verification-gpio preimages cam-gpio tx-window other-terminals parent-groups; do
    if test -f "$kit/gpio0-rx/$report.json"; then cmp "$out/$report.json" "$kit/gpio0-rx/$report.json"; fi
done
if test -f "$kit/gpio0-rx/cam-plots.zip"; then cmp "$out/cam-plots.zip" "$kit/gpio0-rx/cam-plots.zip"; fi
for s in gpio coupon; do
    if test -f "$kit/gpio0-rx/$s/phy-joint.kicad_pcb"; then cmp "$out/$s/phy-joint.kicad_pcb" "$kit/gpio0-rx/$s/phy-joint.kicad_pcb"; fi
done
