#!/usr/bin/env bash
# Run from the repository root. An optional new directory receives the evidence.
set -euo pipefail
umask 077
kit=$(cd "$(dirname "$0")" && pwd)
if [[ ${1:-} != --private ]]; then
    out=${1:-}
    if [[ -n $out ]]; then mkdir -m 700 -- "$out"; out=$(realpath "$out"); fi
    work=$(mktemp -d)
    trap 'rmdir "$work"' EXIT
    unshare -Urmpf bash "$0" --private "$work" "$out"
    exit
fi
w=$2
out=$3
mount --make-rprivate /
mount -t tmpfs -o size=512m,mode=0700 tmpfs "$w"
mkdir "$w/tmp"
d=hardware/phoenix-g1/migration-rk3562
p="$d/experiments/phy-power-parallel"
s="$d/review/section-usb"
git archive f05e79f160033bfa8e4c2653f5d75797ff6f0c64 "$d/kicad" \
    "$d/experiments/emmc-system/system/kicad" "$d/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$p/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" "$p/hanrun-reviewed.pretty" "$p/layout-c1612-r1503.json" "$p/runs/c1612-r1503" \
    "$d/experiments/usb-current-selector" hardware/phoenix-g1/tools/drc_regression.py | tar x -C "$w"
cp "$s/c1663/"{coupon,planes,mechanical,package,cam,cc_artwork}.py "$w/"
cp "$s/c1663/verify.py" "$w/coupon_verify.py"
cp "$s/tx1-centro-n/"{artwork,run,batch}.py "$s/cc-out2-antipad/trial.py" "$s/tx1-ritorno-comune/copper_plot.py" "$w/"
cp "$s/u7-uscite-tx1/"{u7,audit_u7}.py "$s/u7-ritorni-separati/"{misure,prova}.py "$w/"
cp "$s/cc2-giunzione/junction.py" "$s/u8-tx2/"{tx2,verify_tx2}.py "$s/u8-retro/"{audit,back}.py "$s/rx2-accesso/"{access,measure}.py "$w/"
cp "$s/a6-u9/"{a6,metrology}.py "$s/u9-margine/u9.py" "$s/dm-a7-aon/"{coupon_a7,contours}.py "$kit/bridge.py" "$kit/geometry.py" "$w/"
git show "b01aa057744a5709bcc184cd026555ba2ce89b4a:$d/review/section-memory-k3-annulus/export_geometry.py" > "$w/export_geometry.py"
cp "$s/evidence.json" "$w/prior-usb.json"
python3 - "$s/u9-ritorno-040/combined/phy-joint.kicad_pcb" <<'PY_CHECK'
import os
import sys
from pathlib import Path
source=Path(sys.argv[1])
assert not list(source.parent.glob('~*.lck'))
for fd in Path('/proc').glob('[0-9]*/fd/*'):
    try:
        if os.path.samestat(fd.stat(),source.stat()):
            flags=(fd.parent.parent/'fdinfo'/fd.name).read_text().split('flags:')[1].split()[0]
            assert int(flags,8) & os.O_ACCMODE == os.O_RDONLY
    except (FileNotFoundError,PermissionError,ProcessLookupError):
        continue
PY_CHECK
cp -r "$s/u9-ritorno-040/combined" "$w/control"
cp "$s/u9-ritorno-040/evidence.zip" "$w/previous.zip"
cp "$s/u9-ritorno-040/artwork.zip" "$w/previous-art.zip"
root=${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}
mount --rbind /dev "$root/dev"
mount --bind /proc "$root/proc"
mount --bind "$w/tmp" "$root/tmp"
mount --bind "$w" "$root/work"
chroot "$root" env -i HOME=/work LC_ALL=C.UTF-8 PATH=/usr/bin:/bin KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints /usr/bin/python3 -B /work/bridge.py
mv "$w/combined" "$w/diagnostic"
mv "$w/dm" "$w/combined"
for board in combined diagnostic; do
    cp "$s/u9-ritorno-040/combined/fp-lib-table" "$w/$board/"
done
gzip -n -9 "$w/diagnostic/phy-joint.kicad_pcb"
for f in combined/phy-joint.kicad_pcb diagnostic/phy-joint.kicad_pcb.gz {combined,diagnostic}/{phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table} summary.json evidence.zip artwork.zip dm-artwork.zip; do
    if [[ -n $out ]]; then
        mkdir -p "$out/$(dirname "$f")"
        cp "$w/$f" "$out/$f"
    else
        cmp "$w/$f" "$kit/$f"
    fi
done
