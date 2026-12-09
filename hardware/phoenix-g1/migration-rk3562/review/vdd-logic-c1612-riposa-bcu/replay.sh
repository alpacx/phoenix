#!/usr/bin/env bash
set -euo pipefail

# The default uses the same isolated KiCad 10.0.7 runtime as the original run.
# For native KiCad, pass KICAD_NATIVE=1 and set KICAD_PYTHON and KICAD_CLI if needed.
delivery=$(cd -- "$(dirname -- "$0")" && pwd)
cd "$(git rev-parse --show-toplevel)"
stage=$(mktemp -d /tmp/phoenix-c1612-replay.XXXXXX)
printf 'Copia privata: %s\n' "$stage" >&2
hardware=hardware/phoenix-g1
experiments=$hardware/migration-rk3562/experiments
layout=$experiments/phy-power-parallel
parent=$layout/runs/eth-cfg-ext-lcsc
git archive ab8873555671c71e396678ca0be54854265abeb7 \
    "$hardware/tools/drc_regression.py" "$experiments/usb-current-selector" \
    "$experiments/emmc-system/system/kicad" "$experiments/phy-compact-inductor" \
    "$layout/hanrun-reviewed.pretty" "$layout/layout-eth-cfg-ext-lcsc.json" \
    "$layout/layout-pmic-image-c468.json" "$layout/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" \
    "$parent" | tar -xf - -C "$stage"
cp "$delivery"/{route,audit}.py "$stage/"
cp "$stage/$parent"/{phy-joint.kicad_pcb,phy-joint.kicad_pro,phy-joint.kicad_dru,drc.json,usb.json} "$stage/"

work=$stage
if [[ ${KICAD_NATIVE:-0} == 1 ]]; then
    cad_python=${KICAD_PYTHON:-python3}
    cad_cli=${KICAD_CLI:-kicad-cli}
    cad() { "$@"; }
else
    work=/work
    cad_python=/usr/bin/python3
    cad_cli=/usr/bin/kicad-cli
    kicad_rootfs=${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}
    cad() {
        unshare -Urmpf bash -c '
            set -eu
            root=$1
            stage=$2
            shift 2
            mount --make-rprivate /
            mount --rbind /dev "$root/dev"
            mount -t proc proc "$root/proc"
            mount --bind "$stage" "$root/work"
            exec chroot "$root" env -i HOME=/work PATH=/usr/bin:/bin LC_ALL=C.UTF-8 \
                KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints "$@"
        ' _ "$kicad_rootfs" "$stage" "$@"
    }
fi
[[ $(cad "$cad_cli" version) == 10.0.7 ]]
cad "$cad_python" -B -c 'import pcbnew; assert "10.0.7" in pcbnew.Version()'
sed "s|\${KIPRJMOD}|$work/$parent|g" "$stage/$parent/fp-lib-table" > "$stage/fp-lib-table"

drc() {
    cad "$cad_cli" pcb drc --format json -o "$work/$1/drc.json" "$work/$1/phy-joint.kicad_pcb" >&2
}

for trial in nominale sud-ortogonale sud-diagonale sud-est-diagonale candidato repeat access usb; do
    mkdir "$stage/$trial"
    cp "$stage"/{phy-joint.kicad_pro,phy-joint.kicad_dru,fp-lib-table} "$stage/$trial/"
    case $trial in
        repeat) options=() ;;
        access) options=(--access) ;;
        usb)
            cad "$cad_python" -B "$work/audit.py" "$work" --combine
            drc "$trial"
            continue
            ;;
        *) options=(--trial "$trial") ;;
    esac
    cad "$cad_python" -B "$work/route.py" "$work/phy-joint.kicad_pcb" \
        "$work/$trial/phy-joint.kicad_pcb" "${options[@]}"
    drc "$trial"
done
cad "$cad_python" -B "$work/audit.py" "$work"
