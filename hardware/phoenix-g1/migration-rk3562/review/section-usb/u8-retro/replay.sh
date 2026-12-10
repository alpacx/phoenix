#!/usr/bin/env bash
# Run from the repository root with the server KiCad runtime.
set -euo pipefail
umask 077
kit=$(cd "$(dirname "$0")" && pwd)
d=hardware/phoenix-g1/migration-rk3562
p="$d/experiments/phy-power-parallel"
w=$(mktemp -d "${TMPDIR:-/tmp}/usb-u8-back.XXXXXX")
echo "$w"
mkdir "$w/tmp" "$w/input" "$w/historical"
git archive f05e79f160033bfa8e4c2653f5d75797ff6f0c64 "$d/kicad" \
    "$d/experiments/emmc-system/system/kicad" "$d/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$p/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" "$p/hanrun-reviewed.pretty" "$p/layout-c1612-r1503.json" "$p/runs/c1612-r1503" \
    "$d/experiments/usb-current-selector" hardware/phoenix-g1/tools/drc_regression.py | tar x -C "$w"
git show "288c9431d5270cd740e84e2abfc3b3111c5060c2:$d/review/section-usb/cc2-giunzione/combined/phy-joint.kicad_pcb" > "$w/input/phy-joint.kicad_pcb"
git show "a866e42a643904e2e7eee5986d79f2fc295232f9:$d/review/section-usb/u8-tx2/combined/phy-joint.kicad_pcb" > "$w/historical/phy-joint.kicad_pcb"
cp "$kit/../u8-tx2/combined/fp-lib-table" "$w/historical/"
cp "$kit/../c1663/"{coupon,planes,mechanical,package,cam,cc_artwork}.py "$w/"
cp "$kit/../c1663/verify.py" "$w/coupon_verify.py"
cp "$kit/../tx1-centro-n/"{artwork,run,batch}.py "$w/"
cp "$kit/../cc-out2-antipad/trial.py" "$kit/../tx1-ritorno-comune/copper_plot.py" "$w/"
cp "$kit/../u7-uscite-tx1/"{u7,audit_u7}.py "$kit/../u7-ritorni-separati/"{misure,prova}.py "$w/"
cp "$kit/../evidence.json" "$w/prior-usb.json"
cp "$kit/../cc2-giunzione/junction.py" "$kit/../u8-tx2/"{tx2,verify_tx2}.py "$kit/"*.py "$w/"
git show "b01aa057744a5709bcc184cd026555ba2ce89b4a:$d/review/section-memory-k3-annulus/export_geometry.py" > "$w/export_geometry.py"
root=${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}
unshare -Urmpf bash -eu -c '
    mount --make-rprivate /
    mount --rbind /dev "$1/dev"
    mount --bind /proc "$1/proc"
    mount --bind "$2/tmp" "$1/tmp"
    mount --bind "$2" "$1/work"
    exec chroot "$1" env -i HOME=/work LC_ALL=C.UTF-8 PATH=/usr/bin:/bin KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints /usr/bin/python3 -B /work/back.py
' _ "$root" "$w"
python3 -B "$kit/interfaces.py" "$w"
for name in evidence.zip artwork.zip summary.json interfaces.json; do
    cmp "$w/$name" "$kit/$name"
done
for name in p n combined; do
    for f in phy-joint.kicad_pcb phy-joint.kicad_pro phy-joint.kicad_dru; do
        cmp "$w/$name/$f" "$kit/$name/$f"
    done
    cmp "$kit/$name/fp-lib-table" "$kit/../u8-tx2/combined/fp-lib-table"
done
