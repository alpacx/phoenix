#!/usr/bin/env bash
set -euo pipefail

# KiCad 10.0.7. Optional third-party wrappers map the scratch directory.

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
cp "$r-f3/"{audit,screen_alternatives}.py "$w/"
cp "$r/north-screen-15.json" "$w/"
cp "$w/$f/runs/c1612-r1503/"phy-joint.kicad_{pcb,pro,dru} "$w/"
mkdir "$w/"{refill,usb,F3,F3-repeat,F3-usb}

# Optional wrappers may map W to MOUNT inside a local KiCad environment.
mount=${CAD_MOUNT:-$w}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
"$py" "$mount/prepare_libraries.py" "$mount"
cp "$w/"phy-joint.kicad_{pcb,pro,dru} "$w/refill/"
cp "$w/$selector/"phy-joint.kicad_{pro,dru} "$w/usb/"
for dest in F3 F3-repeat; do
    cp "$w/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$w/$dest/"
done
cp "$w/usb/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$w/F3-usb/"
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
for dest in F3 F3-repeat; do
    "$py" "$mount/replay.py" "$mount/phy-joint.kicad_pcb" "$mount/north-screen-15.json" \
        "$mount/$dest/phy-joint.kicad_pcb" U2.F3 --hypothesis 0 --remove-unused-lands
done
cmp "$w/"{F3,F3-repeat}/phy-joint.kicad_pcb
cmp "$w/"{F3,F3-repeat}/phy-joint.plan.json
check_drc F3
"$py" "$mount/verify.py" "$mount/phy-joint.kicad_pcb" "$mount/F3/phy-joint.kicad_pcb" \
    "$mount/baseline-fresh.json" "$mount/F3/drc.json" "$manifest" U2.F3 U2.U3 > "$w/F3/audit.json"
"$py" "$mount/barrels.py" "$mount/phy-joint.kicad_pcb" "$mount/F3/phy-joint.kicad_pcb" > "$w/barrels.json"
python3 - "$w" "$f" "$mount" <<'PYTHON'
import json
from pathlib import Path
import sys

w, f, mount = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
data = json.loads((w / f / "layout-c1612-r1503.json").read_text())
data["board"] = str(mount / "F3/phy-joint.kicad_pcb")
data["verified_pairs"] += [["U2.F3", "L403.2"]]
(w / "coupon-manifest.json").write_text(json.dumps(data))
PYTHON
"$py" "$mount/$selector/verify_layout_delta.py" "$mount/coupon-manifest.json" \
    --write-temporary-board "$mount/F3-usb/phy-joint.kicad_pcb"
check_drc F3-usb
"$py" "$mount/$selector/verify_layout_delta.py" "$mount/coupon-manifest.json" \
    --check-temporary-board "$mount/F3-usb/phy-joint.kicad_pcb"
for variant in parent F3; do
    mkdir "$w/$variant-drill"
    board="$mount/phy-joint.kicad_pcb"
    if [[ $variant == F3 ]]; then
        board="$mount/F3/phy-joint.kicad_pcb"
    fi
    "$cli" pcb export drill --excellon-separate-th -o "$mount/$variant-drill/" "$board"
done
"$py" "$mount/audit.py" "$mount" > "$w/verification.json"
"$py" "$mount/screen_alternatives.py" "$mount/phy-joint.kicad_pcb" > "$w/alternatives.json"
mkdir "$w/F3-fine"
cp "$w/"{fp-lib-table,phy-joint.kicad_pro,phy-joint.kicad_dru} "$w/F3-fine/"
"$py" "$mount/replay.py" "$mount/phy-joint.kicad_pcb" "$mount/alternatives.json" \
    "$mount/F3-fine/phy-joint.kicad_pcb" U2.F3 --hypothesis 3 --remove-unused-lands
check_drc F3-fine
"$py" "$mount/verify.py" "$mount/phy-joint.kicad_pcb" "$mount/F3-fine/phy-joint.kicad_pcb" \
    "$mount/baseline-fresh.json" "$mount/F3-fine/drc.json" "$manifest" U2.F3 U2.U3 > "$w/F3-fine/audit.json"
