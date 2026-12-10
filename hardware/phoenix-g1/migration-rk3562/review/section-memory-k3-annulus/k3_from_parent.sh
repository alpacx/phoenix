#!/usr/bin/env bash
# Replay the delivered K3 path and GND return from the adopted parent before comparison.
set -euo pipefail
w=$(realpath "${1:?private scratch}")
m=${CAD_MOUNT:-$w}
py=${KICAD_PYTHON:-python3}
r=hardware/phoenix-g1/migration-rk3562/review/section-memory-f3-margin
cp "$r/"{corridor,lands,ground,coupons}.py "$r/evidence/g3-j3-before.json" "$w/"
# Reuse the saved, dimensioned K3 polyline from the previous review.
python3 - "$r/evidence/k3-delta.json" "$w/g3-j3-cut.json" <<'PYTHON'
import json
from pathlib import Path
import sys
src,dst=map(Path,sys.argv[1:])
route,=json.loads(src.read_text())['rail_paths']
dst.write_text(json.dumps({'screen':[{'pads':[{'pad':'U2.K3','path_to_L403_2':route}]}]}))
PYTHON
"$py" "$m/corridor.py" "$m" k3
"$py" "$m/lands.py" "$m" k3-registered
cmp "$w/k3-registered/phy-joint.kicad_pcb" "$r/boards/k3-only.kicad_pcb"
cmp "$w/k3-registered/returns.json" "$r/evidence/k3-registered-returns.json"
