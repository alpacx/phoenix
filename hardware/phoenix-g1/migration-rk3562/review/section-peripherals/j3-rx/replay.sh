#!/bin/bash
set -euo pipefail
out=$(realpath "${1:?directory di replay vuota}")
test -d "$out" && test -z "$(ls -A "$out")"
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals/j3-rx
ki=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
view=${CAD_REPLAY_ROOT:-$out}
bash "$kit/prepare.sh" "$out"
mkdir -p "$out/temp"
for stage in parent cut rail rx rollback usb rail-usb; do
    if test "$stage" != parent; then "$ki" "$view/delta.py" "$stage"; fi
    "$cli" pcb drc --refill-zones --save-board --format json -o "$view/$stage/drc.json" "$view/$stage/phy-joint.kicad_pcb"
done
for stage in parent rx; do
    "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu -o "$view/$stage/gerber" "$view/$stage/phy-joint.kicad_pcb"
    "$cli" pcb export drill -o "$view/$stage/drill/" "$view/$stage/phy-joint.kicad_pcb"
done
python3 "$out/cam.py"
"$ki" "$view/audit.py"
"$ki" "$view/screen.py"
"$ki" "$view/return_screen.py"
"$ki" "$view/objects.py"
cmp "$out/rail-usb/phy-joint.kicad_pcb" "$kit/dorsale-usb/phy-joint.kicad_pcb"
for report in cam verification objects open-nets screen return-screen sweep-before; do
    if test -f "$kit/evidenze/$report.json"; then cmp "$out/$report.json" "$kit/evidenze/$report.json"; fi
done
