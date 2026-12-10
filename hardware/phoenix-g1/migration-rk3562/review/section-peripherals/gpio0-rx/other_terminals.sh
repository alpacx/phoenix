#!/bin/bash
set -euo pipefail
out=$1
view=$2
ki=$3
kit=hardware/phoenix-g1/migration-rk3562/review/section-peripherals
python3 "$kit/uart/screen_server.py" hardware/phoenix-g1/tools "$out"
python3 - "$out" <<'PY'
import sys
from pathlib import Path
w=Path(sys.argv[1])
p=w/"uart_fixed.py"
s=p.read_text()
a=s.index("cp = json.loads")
z=s.index("assert hashlib",a)
p.write_text(s[:a]+"""src = root / 'coupon/phy-joint.kicad_pcb'
cp = json.loads((root / 'verification-gpio.json').read_text())['stages']['coupon']
"""+s[z:])
PY
for pad in U1.Y25 U1.Y26 U10.B1 U10.A3; do
    "$ki" "$view/uart_fixed.py" "$pad" nominal > "$out/$pad.json"
done
python3 - "$out" <<'PY'
import json,sys
from pathlib import Path
w=Path(sys.argv[1])
rows=[]
for pad in ("U1.Y25","U1.Y26","U10.B1","U10.A3"):
    d=json.loads((w/(pad+".json")).read_text())
    rows.append({k:d[k] for k in ("parent_sha256","pin","net","source_pad_uuid","source_xy_mm",
                 "width_mm","grid_mm","via_mm","farthest_mm","reachable_positions","sites")})
(w/"other-terminals.json").write_text(json.dumps(rows,sort_keys=True,indent=2)+"\n")
PY
