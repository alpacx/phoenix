#!/usr/bin/env bash
# Private continuation on the prepared F3 and K3 scratch.
set -euo pipefail
w=$(realpath "${1:?private scratch}")
m=${CAD_MOUNT:-$w}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
r=hardware/phoenix-g1/migration-rk3562/review
d=$r/section-memory-k3-annulus
s=hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector/verify_layout_delta.py
cp "$d/"*.py "$r/section-memory-f3-margin/ground.py" "$w/"
runpy() { "$py" "$m/$1.py" "$m" "${@:2}"; }
setup() {
    mkdir -p "$w/$1"
    cp "$w/"{phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table} "$w/$1/"
}
drc() { "$cli" pcb drc --format json -o "$m/$1/drc.json" "$m/$1/phy-joint.kicad_pcb"; }
usb() {
    local v=$1
    runpy selector "$v"
    "$py" "$m/$s" "$m/$v/selector-manifest.json" --write-temporary-board "$m/$v-usb/phy-joint.kicad_pcb"
    drc "$v-usb"
}

if [[ ${2:-all} == all ]]; then
    runpy topology k3-470 k3-500
    runpy reference k3-470 k3-500
    runpy planes
    python3 "$d/export_geometry.py" "$w"
fi
setup south-control
cp "$r/section-memory-f3-margin/boards/cam-plus-k3.kicad_pcb" "$w/south-control/phy-joint.kicad_pcb"
if [[ ${2:-all} == all ]]; then
    runpy south
    runpy north
    for v in f8-rail f8-ground f8-ground-E f8-ground-W; do
        setup "$v"
        runpy f8 "$v"
        drc "$v"
    done
    runpy f8_window
    runpy f8_paths
    runpy back
    for v in f8-rail f8-ground; do
        setup "$v-restore"
        runpy f8_restore "$v"
        cmp "$w/$v-restore/phy-joint.kicad_pcb" "$w/phy-joint.kicad_pcb"
        drc "$v-restore"
    done
    for v in f8-rail f8-ground f8-ground-E f8-ground-W f8-rail-restore f8-ground-restore; do
        echo '{"rail_closed":{}}' > "$w/$v/returns.json"
        usb "$v"
    done
    runpy check_f8 f8-rail f8-ground f8-ground-E f8-ground-W f8-rail-restore f8-ground-restore
fi
setup cam-control
cp "$r/section-memory/combined.kicad_pcb" "$w/cam-control/phy-joint.kicad_pcb"
setup f3-k3-control
cp "$r/section-memory-f3-margin/boards/f3-k3.kicad_pcb" "$w/f3-k3-control/phy-joint.kicad_pcb"
for v in cam-control f3-k3-control south-control; do
    case "$v" in
        cam-control) pins='["U2.F3","U2.U3"]';;
        f3-k3-control) pins='["U2.F3","U2.K3"]';;
        south-control) pins='["U2.F3","U2.K3","U2.U3"]';;
    esac
    python3 -c 'import json,sys; print(json.dumps({"rail_closed":dict.fromkeys(json.loads(sys.argv[1]),True)}))' "$pins" > "$w/$v/returns.json"
    drc "$v"
    usb "$v"
    "$py" "$m/$s" "$m/$v/selector-manifest.json" --check-temporary-board "$m/$v-usb/phy-joint.kicad_pcb"
done
runpy check_f8 cam-control f3-k3-control south-control
