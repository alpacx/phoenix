#!/usr/bin/env bash
set -euo pipefail
m=${CAD_MOUNT:-${CAD_SCRATCH:?}}
cli=${KICAD_CLI:-kicad-cli}
py=${KICAD_PYTHON:-python3}
for name in "$@"; do
    "$py" -B "$m/trial.py" prepare "$m" "$name"
    board="$m/$name/phy-joint.kicad_pcb"
    "$cli" pcb drc --refill-zones --save-board --format json -o "$m/$name/refill.json" "$board"
    "$cli" pcb drc --format json -o "$m/$name/drc.json" "$board"
    "$py" -B "$m/trial.py" verify "$m" "$name"
done
