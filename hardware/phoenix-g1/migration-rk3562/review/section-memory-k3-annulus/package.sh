#!/usr/bin/env bash
# Open the actual delivery filenames with their matching project, rules and library table.
set -euo pipefail
w=$(realpath "${1:?private scratch}")
m=${CAD_MOUNT:-$w}
cli=${KICAD_CLI:-kicad-cli}
r=hardware/phoenix-g1/migration-rk3562/review
d=$r/section-memory-k3-annulus
dst=$w/$d/boards
mkdir -p "$dst"
cp "$r/section-memory-f3-margin/boards/fp-lib-table" "$dst/"
for v in k3-470 k3-500; do
    for ext in pcb pro dru; do
        cp "$w/$v/phy-joint.kicad_$ext" "$dst/$v.kicad_$ext"
    done
    "$cli" pcb drc --format json -o "$m/$v/packaged.json" "$m/$d/boards/$v.kicad_pcb"
done
