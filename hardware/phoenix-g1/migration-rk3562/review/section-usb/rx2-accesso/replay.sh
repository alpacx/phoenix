#!/usr/bin/env bash
# Run from the repository root with the server KiCad runtime.
set -euo pipefail
umask 077
kit=$(cd "$(dirname "$0")" && pwd)
d=hardware/phoenix-g1/migration-rk3562
p="$d/experiments/phy-power-parallel"
w=$(mktemp -d "${TMPDIR:-/tmp}/usb-rx2-access.XXXXXX")
# The new directory belongs exclusively to this replay, including failed runs.
trap 'rm -rf -- "$w"' EXIT
echo "$w"
mkdir "$w/tmp" "$w/input"
git archive f05e79f160033bfa8e4c2653f5d75797ff6f0c64 "$d/kicad" \
    "$d/experiments/emmc-system/system/kicad" "$d/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$p/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" "$p/hanrun-reviewed.pretty" "$p/layout-c1612-r1503.json" "$p/runs/c1612-r1503" \
    "$d/experiments/usb-current-selector" hardware/phoenix-g1/tools/drc_regression.py | tar x -C "$w"
base=0ff9eb63d3546c62790550de5990fbbc78a96ebd
for f in phy-joint.kicad_pcb phy-joint.kicad_pro phy-joint.kicad_dru fp-lib-table; do
    git show "$base:$d/review/section-usb/u8-retro/combined/$f" > "$w/input/$f"
done
cp "$kit/../c1663/"{coupon,planes,mechanical,package,cam,cc_artwork}.py "$w/"
cp "$kit/../c1663/verify.py" "$w/coupon_verify.py"
cp "$kit/../tx1-centro-n/"{artwork,run,batch}.py "$w/"
cp "$kit/../cc-out2-antipad/trial.py" "$kit/../tx1-ritorno-comune/copper_plot.py" "$w/"
cp "$kit/../u7-uscite-tx1/"{u7,audit_u7}.py "$kit/../u7-ritorni-separati/"{misure,prova}.py "$w/"
cp "$kit/../evidence.json" "$w/prior-usb.json"
cp "$kit/../cc2-giunzione/junction.py" "$kit/../u8-tx2/"{tx2,verify_tx2}.py "$kit/../u8-retro/"{audit,back}.py "$kit/"*.py "$w/"
git show "b01aa057744a5709bcc184cd026555ba2ce89b4a:$d/review/section-memory-k3-annulus/export_geometry.py" > "$w/export_geometry.py"
root=${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}
unshare -Urmpf bash -eu -c '
    mount --make-rprivate /
    mount --rbind /dev "$1/dev"
    mount --bind /proc "$1/proc"
    mount --bind "$2/tmp" "$1/tmp"
    mount --bind "$2" "$1/work"
    exec chroot "$1" env -i HOME=/work LC_ALL=C.UTF-8 PATH=/usr/bin:/bin KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints /usr/bin/python3 -B /work/access.py
' _ "$root" "$w"
python3 -B "$kit/perimetro.py" "$w"
for f in summary.json evidence.zip artwork.zip perimetro.json; do
    cmp "$w/$f" "$kit/$f"
done
cmp "$w/combined/phy-joint.kicad_pcb" "$kit/combined/phy-joint.kicad_pcb"
for f in phy-joint.kicad_pro phy-joint.kicad_dru fp-lib-table; do
    cmp "$kit/combined/$f" "$kit/../u8-retro/combined/$f"
done
