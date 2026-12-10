#!/usr/bin/env bash
# From the repository root, using the server's KiCad 10.0.7 runtime.
set -euo pipefail
umask 077
kit=$(cd "$(dirname "$0")" && pwd)
d=hardware/phoenix-g1/migration-rk3562
p="$d/experiments/phy-power-parallel"
w=$(mktemp -d "${TMPDIR:-/tmp}/usb-cc2-junction.XXXXXX")
echo "$w"
mkdir "$w/tmp" "$w/input"
git archive f05e79f160033bfa8e4c2653f5d75797ff6f0c64 "$d/kicad" \
    "$d/experiments/emmc-system/system/kicad" "$d/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$p/hanrun-reviewed.pretty" "$p/layout-c1612-r1503.json" "$p/runs/c1612-r1503" \
    "$d/experiments/usb-current-selector" hardware/phoenix-g1/tools/drc_regression.py | tar x -C "$w"
git archive 3645fe4470d31afd684ccf1825eef752b13040d8 "$d/review/section-usb/u7-ritorni-separati/combined" | tar x --strip-components=7 -C "$w/input"
cp "$kit/../c1663/"{coupon,planes,mechanical,package,cam,cc_artwork}.py "$w/"
cp "$kit/../c1663/verify.py" "$w/coupon_verify.py"
cp "$kit/../tx1-centro-n/"{artwork,run,batch}.py "$w/"
cp "$kit/../cc-out2-antipad/trial.py" "$kit/../tx1-ritorno-comune/copper_plot.py" "$w/"
cp "$kit/../u7-uscite-tx1/"{u7,audit_u7}.py "$kit/../u7-ritorni-separati/"{misure,prova}.py "$w/"
cp "$kit/../u7-ritorni-separati/evidence.zip" "$w/control.zip"
cp "$kit/../u7-ritorni-separati/artwork.zip" "$w/control-artwork.zip"
cp "$kit/../evidence.json" "$w/prior-usb.json"
cp "$kit/"*.py "$w/"
git show "b01aa057744a5709bcc184cd026555ba2ce89b4a:$d/review/section-memory-k3-annulus/export_geometry.py" > "$w/export_geometry.py"
root=${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}
unshare -Urmpf bash -eu -c '
    mount --make-rprivate /
    mount --rbind /dev "$1/dev"
    mount --bind /proc "$1/proc"
    mount --bind "$2/tmp" "$1/tmp"
    mount --bind "$2" "$1/work"
    exec chroot "$1" env -i HOME=/work LC_ALL=C.UTF-8 PATH=/usr/bin:/bin KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints /usr/bin/python3 -B /work/junction.py
' _ "$root" "$w"
for name in evidence.zip artwork.zip summary.json; do
    if [[ -f "$kit/$name" ]]; then cmp "$kit/$name" "$w/$name"; fi
done
if [[ -f "$kit/combined/phy-joint.kicad_pcb" ]]; then cmp "$kit/combined/phy-joint.kicad_pcb" "$w/final/phy-joint.kicad_pcb"; fi
