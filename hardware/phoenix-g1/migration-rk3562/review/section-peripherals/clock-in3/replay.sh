#!/bin/bash
set -euo pipefail
out=$(realpath "${1:?directory vuota}")
test -d "$out" && test -z "$(ls -A "$out")"
s=hardware/phoenix-g1/migration-rk3562/review/section-peripherals
d=$s/clock-in3
cli=${KICAD_CLI:-kicad-cli}
ki=${KICAD_PYTHON:-python3}
view=${CAD_REPLAY_ROOT:-$out}
test "$("$cli" version)" = 10.0.7
mkdir "$out/temp"
bash "$s/j3-rx/prepare.sh" "$out"
cp "$s/gpio0-rx/"{inventory,verify_gpio,pose}.py "$s/cs0-clock/"{route_cs,measure_cam,verify_cs}.py \
    "$s/tx-spi-sda/"{route,escape,plots}.py "$d/"*.py "$out/"
for stage in base gap candidate undo; do
    mkdir "$out/$stage"
    cp "$out/rail-usb/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$out/$stage/"
done
cp "$s/cs0-clock/shoulders/phy-joint.kicad_pcb" "$out/base/"
drc() {
    "$cli" pcb drc --refill-zones --save-board --format json -o "$view/$1/drc.json" "$view/$1/phy-joint.kicad_pcb"
}
drc parent
"$ki" "$view/inventory.py"
cmp "$out/parent-groups.json" "$s/gpio0-rx/parent-groups.json"
drc base
cmp "$out/base/phy-joint.kicad_pcb" "$s/cs0-clock/shoulders/phy-joint.kicad_pcb"
for stage in gap candidate undo; do
    "$ki" "$view/clock.py" "$stage"
    cmp "$out/$stage/before.json" "$d/evidenze/$stage-before.json"
    drc "$stage"
done
for ext in kicad_pcb kicad_pro kicad_dru; do
    cmp "$out/candidate/phy-joint.$ext" "$d/combinato/phy-joint.$ext"
done
cmp "$d/combinato/fp-lib-table" "$s/cs0-clock/shoulders/fp-lib-table"
cmp "$out/undo/phy-joint.kicad_pcb" "$out/base/phy-joint.kicad_pcb"
"$ki" "$view/verify.py"
for stage in base candidate; do
    cmp "$out/$stage/minimal/phy-joint.drl" "$s/cs0-clock/evidenze/fori.drl"
    "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,Edge.Cuts \
        -o "$view/$stage/gerber" "$view/$stage/phy-joint.kicad_pcb"
    "$cli" pcb export drill -o "$view/$stage/drill/" "$view/$stage/phy-joint.kicad_pcb"
done
python3 "$out/plot_clock.py"
for item in checks.json cam.json cam.zip; do
    cmp "$out/$item" "$d/evidenze/$item"
done
