#!/usr/bin/env bash
set -euo pipefail
out=${CAD_SCRATCH:?}
m=${CAD_MOUNT:-$out}
cli=${KICAD_CLI:-kicad-cli}
"$cli" pcb export drill --excellon-separate-th -o "$m/parent-drill/" "$m/phy-joint.kicad_pcb"
"$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu -o "$m/parent-gerber/" "$m/phy-joint.kicad_pcb"
for v in reset m6; do
    "$cli" pcb export drill --excellon-separate-th -o "$m/$v/drill/" "$m/$v/phy-joint.kicad_pcb"
    "$cli" pcb export gerbers --no-protel-ext --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu -o "$m/$v/gerber/" "$m/$v/phy-joint.kicad_pcb"
done
