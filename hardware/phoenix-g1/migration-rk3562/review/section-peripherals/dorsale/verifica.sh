#!/bin/bash
set -euo pipefail
out=$1
base=hardware/phoenix-g1/migration-rk3562
run="$base/experiments/phy-power-parallel/runs/c1612-r1503"
board="$run/phy-joint.kicad_pcb"
checkpoint="$run/../../layout-c1612-r1503.json"
ki=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3
cli=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
router=hardware/phoenix-g1/tools/route_open_join.py
for lane in sda scl; do
  case "$lane" in
    sda) a=R415.1; b=R417.2; rip=4933eb36; keepout='74.70,33.60,75.65,33.90' ;;
    scl) a=R414.1; b=R416.2; rip=185c59ce; keepout='78.25,30.60,79.18,30.90' ;;
  esac
  mkdir -p "$out/$lane"
  cp "$run"/phy-joint.kicad_{pro,dru} "$run/fp-lib-table" "$out/$lane/"
  python3 - "$run" "$out/$lane" <<'PYLIB'
from pathlib import Path
import sys
src, dst = map(Path, sys.argv[1:])
table = (src / "fp-lib-table").read_text().replace("${KIPRJMOD}", str(src.resolve()))
(dst / "fp-lib-table").write_text(table)
PYLIB
  status=0
  "$ki" "$router" "$board" "$out/$lane/phy-joint.kicad_pcb" --a "$a" --b "$b" \
      --rip "$rip" --layers F --keepout "$keepout" --grid .025 --margin .95 > "$out/$lane/route.json" || status=$?
  if [[ "$status" = 2 || "$status" = 3 ]]; then continue; fi
  test "$status" = 0
  "$cli" pcb drc --format json -o "$out/$lane/drc.json" "$out/$lane/phy-joint.kicad_pcb"
  python3 - "$checkpoint" "$out/$lane" <<'PYMANIFEST'
from pathlib import Path
import hashlib, json, sys
src, dst = map(Path, sys.argv[1:])
manifest = json.loads(src.read_text())
board = (dst / "phy-joint.kicad_pcb").resolve()
manifest.update(board=str(board), sha256=hashlib.sha256(board.read_bytes()).hexdigest())
(dst / "manifest.json").write_text(json.dumps(manifest))
PYMANIFEST
  "$ki" "$base/experiments/usb-current-selector/verify_layout_delta.py" "$out/$lane/manifest.json" --output "$out/$lane/usb.json"
done
"$ki" "$base/experiments/usb-current-selector/verify_layout_delta.py" "$checkpoint" --output "$out/usb-parent.json"
PYTHONPATH="$base/experiments/usb-current-selector" "$ki" "$(dirname "$0")/confronta.py" "$run" "$out" > "$out/confronto.json"
