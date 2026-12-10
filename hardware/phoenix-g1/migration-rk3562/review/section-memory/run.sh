#!/usr/bin/env bash
set -euo pipefail

# Execute from the repository root. W is a dedicated empty scratch directory.
w=$(realpath "${1:?directory di lavoro privata}")
test -d "$w"
test -z "$(ls -A "$w")"
m=hardware/phoenix-g1/migration-rk3562
f=$m/experiments/phy-power-parallel
selector=$m/experiments/usb-current-selector
r=$m/review/section-memory
git archive 6b7bf5c "$f/runs/c1612-r1503" "$f/layout-c1612-r1503.json" \
    "$f/layout-pmic-image-c468.json" "$f/hanrun-reviewed.pretty" "$selector" \
    "$m/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$m/experiments/emmc-system/system/kicad" "$m/kicad" hardware/phoenix-g1/tools |
    tar -x -C "$w"
original=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["board"])' \
    "$w/$f/layout-pmic-image-c468.json")
git archive 6b7bf5c "$f/$original" | tar -x -C "$w"
cp "$r/"*.py "$w/"
cp "$w/$f/runs/c1612-r1503/"phy-joint.kicad_{pcb,pro,dru} "$w/"
mkdir "$w/"{refill,usb,F3,U3,F3-shadow,U3-shadow,trimmed,alternate,initial-combined,west,combined,combined-repeat,combined-usb}

# Optional wrappers may map W to MOUNT inside a local KiCad environment.
mount=${CAD_MOUNT:-$w}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
"$py" "$mount/prepare_libraries.py" "$mount"
cp "$w/"phy-joint.kicad_{pcb,pro,dru} "$w/refill/"
cp "$w/$selector/"phy-joint.kicad_{pro,dru} "$w/usb/"
for dest in F3 U3 F3-shadow U3-shadow trimmed alternate initial-combined west combined combined-repeat; do
    cp "$w/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$w/$dest/"
done
cp "$w/usb/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$w/combined-usb/"
"$cli" version
"$cli" pcb drc --format json -o "$mount/baseline-fresh.json" "$mount/phy-joint.kicad_pcb"
"$cli" pcb drc --refill-zones --save-board --format json -o "$mount/refill/fill.json" \
    "$mount/refill/phy-joint.kicad_pcb"
check_drc() {
    "$cli" pcb drc --format json -o "$mount/$1/drc.json" "$mount/$1/phy-joint.kicad_pcb"
}
check_drc refill
manifest=$mount/$f/layout-c1612-r1503.json
"$py" "$mount/$selector/verify_layout_delta.py" "$manifest" \
    --write-temporary-board "$mount/usb/phy-joint.kicad_pcb"
check_drc usb
"$py" "$mount/check_parent.py" "$mount" > "$w/parent-audit.json"
"$py" "$mount/inventory.py" "$mount/phy-joint.kicad_pcb" "$mount/baseline-fresh.json" > "$w/inventory.json"
"$py" "$mount/screen.py" "$mount/phy-joint.kicad_pcb" > "$w/screen.json"

replay() {
    local dest=$1
    shift
    "$py" "$mount/replay.py" "$mount/phy-joint.kicad_pcb" "$mount/screen.json" \
        "$mount/$dest/phy-joint.kicad_pcb" "$@"
}
for pad in F3 U3; do
    replay "$pad" "U2.$pad"
done
replay F3-shadow U2.F3 --hypothesis 5
replay U3-shadow U2.U3 --hypothesis 5
replay initial-combined U2.F3 U2.U3
replay trimmed U2.F3 U2.U3 --hypothesis 5 --remove-unused-lands
replay alternate U2.F3 U2.U3 --hypothesis 7 --remove-unused-lands
replay west U2.F3 U2.U3 --hypothesis 8 --remove-unused-lands
"$py" "$mount/screen.py" "$mount/phy-joint.kicad_pcb" --north-pad-extra-nm 15000 > "$w/north-screen-15.json"
"$py" "$mount/screen.py" "$mount/phy-joint.kicad_pcb" --north-pad-extra-nm 25000 > "$w/north-screen-25.json"
for dest in combined combined-repeat; do
    "$py" "$mount/replay.py" "$mount/phy-joint.kicad_pcb" "$mount/north-screen-15.json" \
        "$mount/$dest/phy-joint.kicad_pcb" U2.F3 U2.U3 --hypothesis 0 --remove-unused-lands
done
cmp "$w/"{combined,combined-repeat}/phy-joint.kicad_pcb

audit() {
    local dest=$1
    shift
    check_drc "$dest"
    "$py" "$mount/verify.py" "$mount/phy-joint.kicad_pcb" "$mount/$dest/phy-joint.kicad_pcb" \
        "$mount/baseline-fresh.json" "$mount/$dest/drc.json" "$manifest" "$@" > "$w/$dest/audit.json"
}
audit F3 U2.F3
audit U3 U2.U3
audit F3-shadow U2.F3
audit U3-shadow U2.U3
audit initial-combined U2.F3 U2.U3
audit trimmed U2.F3 U2.U3
audit alternate U2.F3 U2.U3
audit west U2.F3 U2.U3
audit combined U2.F3 U2.U3
"$py" "$mount/barrels.py" "$mount/phy-joint.kicad_pcb" "$mount/combined/phy-joint.kicad_pcb" > "$w/barrels.json"
audit refill
python3 - "$w" "$f" "$mount" <<'PY'
import json
from pathlib import Path
import sys

w, f, mount = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
data = json.loads((w / f / "layout-c1612-r1503.json").read_text())
data["board"] = str(mount / "combined/phy-joint.kicad_pcb")
data["verified_pairs"] += [["U2.F3", "L403.2"], ["U2.U3", "L403.2"]]
(w / "coupon-manifest.json").write_text(json.dumps(data))
PY
"$py" "$mount/$selector/verify_layout_delta.py" "$mount/coupon-manifest.json" \
    --write-temporary-board "$mount/combined-usb/phy-joint.kicad_pcb"
check_drc combined-usb
"$py" "$mount/$selector/verify_layout_delta.py" "$mount/coupon-manifest.json" \
    --check-temporary-board "$mount/combined-usb/phy-joint.kicad_pcb"
python3 "$r/summary.py" "$w" > "$w/verification.json"
