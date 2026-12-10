#!/usr/bin/env bash
# Requires the private project prepared by section-storage/replay.sh (or the archive in README).
set -euo pipefail
out=${CAD_SCRATCH:?}
mount=${CAD_MOUNT:-$out}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
kit=$(cd "$(dirname "$0")" && pwd)
cp "$kit/coupon.py" "$out/"
for name in cut north south north-wide south-wide rollback usb rollback-usb; do
    if [[ $name == usb && -e "$out/usb/phy-joint.kicad_pcb" ]]; then
        test -f "$out/usb/drc.json"
    else
        "$py" -B "$mount/coupon.py" prepare "$mount" "$name"
    fi
    directory=reset-$name
    if [[ $name == usb ]]; then directory=usb; fi
    "$cli" pcb drc --refill-zones --save-board --format json -o "$mount/$directory/refill.json" "$mount/$directory/phy-joint.kicad_pcb"
    "$cli" pcb drc --format json -o "$mount/$directory/drc.json" "$mount/$directory/phy-joint.kicad_pcb"
done
"$py" -B "$mount/coupon.py" verify "$mount"

cp "$kit/surface.py" "$out/"
"$py" -B "$mount/surface.py" screen "$mount"
cp "$kit/margins.py" "$out/"
"$py" -B "$mount/margins.py" check "$mount"
cp "$kit/combined.py" "$out/"
"$py" -B "$mount/combined.py" prepare "$mount"
board="$mount/reset-combined/phy-joint.kicad_pcb"
"$cli" pcb drc --refill-zones --save-board --format json -o "$mount/reset-combined/refill.json" "$board"
"$cli" pcb drc --format json -o "$mount/reset-combined/drc.json" "$board"
"$py" -B "$mount/combined.py" verify "$mount"
