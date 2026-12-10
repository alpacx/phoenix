#!/usr/bin/env bash
set -euo pipefail
m=${CAD_MOUNT:-${CAD_SCRATCH:?}}
cli=${KICAD_CLI:-kicad-cli}
for name in "$@"; do
    dir="$m/$name"
    "$cli" pcb export drill --excellon-separate-th -o "$dir/drill/" "$dir/phy-joint.kicad_pcb"
    "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu \
        -o "$dir/gerber/" "$dir/phy-joint.kicad_pcb"
done
