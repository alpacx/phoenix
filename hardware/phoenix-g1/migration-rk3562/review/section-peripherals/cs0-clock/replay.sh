#!/bin/bash
set -euo pipefail
out=$(realpath "${1:?directory vuota esistente}")
test -d "$out" && test -z "$(ls -A "$out")"
section=hardware/phoenix-g1/migration-rk3562/review/section-peripherals
kit=$section/cs0-clock
cli=${KICAD_CLI:-kicad-cli}
ki=${KICAD_PYTHON:-python3}
view=${CAD_REPLAY_ROOT:-$out}
test "$("$cli" version)" = 10.0.7
mkdir "$out/temp"
bash "$section/j3-rx/prepare.sh" "$out"
cp "$section/gpio0-rx/"{inventory,pose,verify_gpio}.py "$out/"
cp "$section/tx-spi-sda/"{plots,route,escape}.py "$out/"
cp "$kit/"*.py "$out/"
for stage in base gap candidate undo shoulders undo2; do
    mkdir "$out/$stage"
    cp "$out/rail-usb/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$out/$stage/"
done
cp "$section/tx-spi-sda/combinato/phy-joint.kicad_pcb" "$out/base/"
drc() {
    "$cli" pcb drc --refill-zones --save-board --format json -o "$view/$1/drc.json" "$view/$1/phy-joint.kicad_pcb"
}
drc parent
"$ki" "$view/inventory.py"
cmp "$out/parent-groups.json" "$section/gpio0-rx/parent-groups.json"
drc base
for stage in gap candidate undo shoulders undo2; do
    "$ki" "$view/route_cs.py" "$stage"
    cmp "$out/$stage/before.json" "$kit/evidenze/$stage-before.json"
    drc "$stage"
done
for stage in candidate shoulders; do
    for ext in kicad_pcb kicad_dru kicad_pro; do
        cmp "$out/$stage/phy-joint.$ext" "$kit/$stage/phy-joint.$ext"
    done
done
for stage in undo undo2; do
    cmp "$out/$stage/phy-joint.kicad_pcb" "$out/base/phy-joint.kicad_pcb"
done
"$ki" "$view/verify_cs.py"
"$ki" "$view/continuation.py"
for stage in base candidate shoulders; do
    cmp "$out/$stage/minimal/phy-joint.drl" "$kit/evidenze/fori.drl"
    "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,Edge.Cuts \
        -o "$view/$stage/gerber" "$view/$stage/phy-joint.kicad_pcb"
    "$cli" pcb export drill -o "$view/$stage/drill/" "$view/$stage/phy-joint.kicad_pcb"
done
python3 "$out/measure_cam.py"
for item in checks.json continuation.json cam.json cam.zip; do
    cmp "$out/$item" "$kit/evidenze/$item"
done
