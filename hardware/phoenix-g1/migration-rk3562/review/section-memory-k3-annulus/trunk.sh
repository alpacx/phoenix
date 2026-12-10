#!/usr/bin/env bash
set -euo pipefail
w=$(realpath "${1:?private scratch}")
m=${CAD_MOUNT:-$w}
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
d=hardware/phoenix-g1/migration-rk3562/review/section-memory-k3-annulus
s=hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector/verify_layout_delta.py
cp "$d/"{trunk,rail_window,trunk_search,tips,f8_restore,check_f8}.py "$w/"
runpy() { "$py" "$m/$1.py" "$m" "${@:2}"; }
setup() {
    mkdir -p "$w/$1"
    cp "$w/"{phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table} "$w/$1/"
}
drc() { "$cli" pcb drc --format json -o "$m/$1/drc.json" "$m/$1/phy-joint.kicad_pcb"; }
if [[ ${2:-all} == all ]]; then
    runpy rail_window
    for v in trunk trunk-rev; do
        setup "$v"
        runpy trunk "$v"
        drc "$v"
    done
    runpy trunk_search
    runpy tips
fi
for v in trunk trunk-rev; do
    setup "$v-restore"
    runpy f8_restore "$v"
    cmp "$w/$v-restore/phy-joint.kicad_pcb" "$w/phy-joint.kicad_pcb"
    drc "$v-restore"
done
for v in trunk trunk-rev trunk-restore trunk-rev-restore; do
    echo '{"rail_closed":{}}' > "$w/$v/returns.json"
    runpy selector "$v"
    "$py" "$m/$s" "$m/$v/selector-manifest.json" --write-temporary-board "$m/$v-usb/phy-joint.kicad_pcb"
    drc "$v-usb"
done
runpy check_f8 trunk trunk-rev trunk-restore trunk-rev-restore
