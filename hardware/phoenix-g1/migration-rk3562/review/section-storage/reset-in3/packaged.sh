#!/usr/bin/env bash
# Stage the delivered project at its real relative path in the archive and reopen.
set -euo pipefail
out=${CAD_SCRATCH:?}
m=${CAD_MOUNT:-$out}
cli=${KICAD_CLI:-kicad-cli}
kit=$(cd "$(dirname "$0")" && pwd)
variant=${1:?coupon}
case "$variant" in
    reset-usb) name=combined ;;
    m6-usb) name=m6-usb ;;
    *) exit 2 ;;
esac
rel=hardware/phoenix-g1/migration-rk3562/review/section-storage/reset-in3/$name
mkdir -p "$out/$rel"
cp "$kit/$name/"* "$out/$rel/"
cmp "$out/$rel/phy-joint.kicad_pcb" "$out/$variant/phy-joint.kicad_pcb"
for ext in pro dru; do cmp "$out/$rel/phy-joint.kicad_$ext" "$out/$variant/phy-joint.kicad_$ext"; done
"$cli" pcb drc --format json -o "$m/$variant/packaged.json" "$m/$rel/phy-joint.kicad_pcb"
py=${KICAD_PYTHON:-python3}
"$py" -B - verify "$m" "$rel" "$variant" <<'PYTHON'
from collections import Counter
import sys
from pathlib import Path
sys.path.insert(0,sys.argv[2])
import access
import coupon
import replay as cad
p=cad.root/sys.argv[3]/cad.source.name
board=cad.load(p)
a,b=[cad.read(cad.root/sys.argv[4]/path) for path in ('packaged.json','drc.json')]
assert cad.signatures(a)==cad.signatures(b)
assert Counter(map(cad.net,a['unconnected_items']))==Counter(map(cad.net,b['unconnected_items']))
reference=cad.load(cad.root/'prior-combined'/cad.source.name)
assert coupon.groups(board)==coupon.groups(reference)
cad.check_connectivity(board,access.pairs)
assert cad.retained(board,[coupon.reset]) and not cad.retained(board,[coupon.clock])
PYTHON
