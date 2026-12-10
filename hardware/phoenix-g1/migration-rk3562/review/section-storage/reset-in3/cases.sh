#!/usr/bin/env bash
set -euo pipefail
out=${CAD_SCRATCH:?}
mount=${CAD_MOUNT:-$out}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
for name in "$@"; do
    "$py" -B "$mount/access.py" prepare "$mount" "$name"
    board="$mount/$name/phy-joint.kicad_pcb"
    "$cli" pcb drc --refill-zones --save-board --format json -o "$mount/$name/refill.json" "$board"
    "$cli" pcb drc --format json -o "$mount/$name/drc.json" "$board"
    "$py" -B "$mount/access.py" verify "$mount" "$name"
done
