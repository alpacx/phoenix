#!/usr/bin/env bash
# From the repository root, use an empty private directory and KiCad 10.0.7.
set -euo pipefail
w=$(realpath "${1:?empty private directory}")
test -d "$w"
test -z "$(ls -A "$w")"
r=hardware/phoenix-g1/migration-rk3562/review
m=${CAD_MOUNT:-$w}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
bash "$r/section-memory-f3/run.sh" "$w"
test "$("$cli" version)" = 10.0.7
cmp "$w/F3/phy-joint.kicad_pcb" "$r/section-memory-f3/f3-only.kicad_pcb"
cmp "$w/verification.json" "$r/section-memory-f3/verification.json"
cp "$r/section-memory-f3-margin/"*.py "$w/"
mkdir "$w/protected"
cp "$r/section-memory/combined.kicad_pcb" "$w/protected/phy-joint.kicad_pcb"
test "$(sha256sum "$w/protected/phy-joint.kicad_pcb" | cut -d' ' -f1)" = 0bd3043f89dd124fe561e7b259caf5ca0e585854c6e2d65ecab9db559b806ca6
runpy() { "$py" "$m/$1.py" "$m" "${@:2}"; }
drc() { "$cli" pcb drc --format json -o "$m/$1/drc.json" "$m/$1/phy-joint.kicad_pcb"; }
isolated=(moved robust-pads fixed tangent dogleg)
corridor=(south south-rev k3 k3-combined k3-cam return-copper return-via return-via-rev return-copper-rev return-west return-west-both)
runpy coupons "${isolated[@]}"
runpy return_cut
runpy return_cut extended
runpy corridor "${corridor[@]}"
lands=(k3-lands k3-shift k3-combined-shift k3-cam-shift k3-registered k3-combined-registered k3-cam-registered)
runpy lands "${lands[@]}"
runpy ca1
runpy east
"$py" "$m/front.py" "$m/phy-joint.kicad_pcb" U2.F3 U2.F5 U2.F8 U2.K3 > "$w/front.json"
"$py" "$m/front.py" "$m/k3-combined/phy-joint.kicad_pcb" U2.F5 U2.F8 > "$w/front-combined.json"
"$py" "$m/launches.py" "$m/phy-joint.kicad_pcb" > "$w/launches.json"
s="$m/hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector/verify_layout_delta.py"
for v in "${isolated[@]}" "${corridor[@]}" "${lands[@]}" ca1-repair; do
    drc "$v"
    runpy selector "$v"
    "$py" "$s" "$m/$v/selector-manifest.json" --write-temporary-board "$m/$v-usb/phy-joint.kicad_pcb"
    drc "$v-usb"
done
for v in "${isolated[@]}" k3 k3-combined k3-cam "${lands[@]}"; do
    "$py" "$s" "$m/$v/selector-manifest.json" --check-temporary-board "$m/$v-usb/phy-joint.kicad_pcb"
    mkdir "$w/$v-drill"
    "$cli" pcb export drill --excellon-separate-th -o "$m/$v-drill/" "$m/$v/phy-joint.kicad_pcb"
done
runpy measure "${isolated[@]}" k3 k3-combined k3-cam "${lands[@]}"
runpy precision
runpy barrel_budget
runpy outcomes "${isolated[@]}" "${corridor[@]}" "${lands[@]}" ca1-repair
python3 "$r/section-memory-f3-margin/package.py" "$w" "$w/delivery"
p="$r/section-memory-f3-margin/boards"
mkdir -p "$w/$p"
cp "$w/delivery/boards/"* "$w/$p/"
for n in f3-only k3-only f3-k3 cam-plus-k3; do
    "$cli" pcb drc --format json -o "$m/$n-packaged.json" "$m/$p/$n.kicad_pcb"
done
python3 "$r/section-memory-f3-margin/check_delivery.py" "$w" > "$w/delivery/evidence/packaged-reload.json"
