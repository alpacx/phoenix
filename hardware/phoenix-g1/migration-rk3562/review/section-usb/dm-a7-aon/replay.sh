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
cp "$s/a6-u9/"{a6,metrology}.py "$s/u9-margine/u9.py" "$kit/"{coupon_a7,inspect_a7,contours}.py "$w/"
git show "b01aa057744a5709bcc184cd026555ba2ce89b4a:$d/review/section-memory-k3-annulus/export_geometry.py" > "$w/export_geometry.py"
cp "$s/evidence.json" "$w/prior-usb.json"
cp -r "$s/dp-in2/combined" "$w/control"
cp "$s/dp-in2/evidence.zip" "$w/previous.zip"
cp "$s/dp-in2/artwork.zip" "$w/previous-art.zip"
root=${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}
mount --rbind /dev "$root/dev"
mount --bind /proc "$root/proc"
mount --bind "$w/tmp" "$root/tmp"
mount --bind "$w" "$root/work"
for script in coupon_a7 inspect_a7; do
    chroot "$root" env -i HOME=/work LC_ALL=C.UTF-8 PATH=/usr/bin:/bin KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints /usr/bin/python3 -B "/work/$script.py"
done
# Relative library URIs in the delivery are valid at the same depth as the source.
for stage in rail combined; do cp "$s/dp-in2/combined/fp-lib-table" "$w/$stage/"; done
for f in {rail,combined}/{phy-joint.kicad_{pcb,pro,dru},fp-lib-table} summary.json geometry.json evidence.zip artwork.zip; do
    if [[ -n $out ]]; then
        mkdir -p "$out/$(dirname "$f")"
        cp "$w/$f" "$out/$f"
    else
        cmp "$w/$f" "$kit/$f"
    fi
done
