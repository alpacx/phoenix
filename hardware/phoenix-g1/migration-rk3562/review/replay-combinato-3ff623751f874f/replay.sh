#!/usr/bin/env bash
set -euo pipefail

delivery=$(cd -- "$(dirname -- "$0")" && pwd)
cd "$(git rev-parse --show-toplevel)"
stage=$(mktemp -d /tmp/phoenix-replay-combinato.XXXXXXXX)
printf 'Copia privata: %s\n' "$stage" >&2
hw=hardware/phoenix-g1
project=$hw/migration-rk3562
exp=$project/experiments
layout=$exp/phy-power-parallel
manifest=$layout/layout-eth-cfg-ext-lcsc.json
base=$layout/runs/eth-cfg-ext-lcsc
booking=32376842c131f1086babca3465f9c504c61ed064
parent=2f1c643a852581ed5f2b369ff1a09c9cc78edb33
backlog=$(git show "$booking:$project/BACKLOG.md")
adoptable=$(awk -F'|' '$3 ~ /^ Adottabile,/ { print $2, $8 }' <<<"$backlog")
cap=$(awk '$1 == "VDD-LOGIC-C1612-RIPOSA-BCU" && $2 == "Consegna" { print $3 }' <<<"$adoptable")
mem=$(awk '$1 == "MEM-R1503-RZQ-RAIL" && $2 == "Consegna" { print $3 }' <<<"$adoptable")
[[ $(wc -l <<<"$adoptable") == 2 && $cap =~ ^[0-9a-f]{40}$ && $mem =~ ^[0-9a-f]{40}$ ]]
[[ $(git rev-parse "$booking^") == "$parent" ]]
for commit in "$booking" "$parent" ab8873555671 4e9672078f84 "$cap^" "$mem^"; do
    for path in "$manifest" "$base"/phy-joint.kicad_{pcb,pro,dru}; do
        [[ $(git rev-parse "$commit:$path") == "$(git rev-parse "$parent:$path")" ]]
    done
done
git archive "$parent" "$hw/tools/drc_regression.py" "$exp/usb-current-selector" \
    "$exp/emmc-system/system/kicad" "$exp/phy-compact-inductor" \
    "$layout/hanrun-reviewed.pretty" "$manifest" "$layout/layout-pmic-image-c468.json" \
    "$layout/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" "$base" | tar -xf - -C "$stage"
for source in route.py audit.py evidence.json; do
    git show "$cap:$project/review/vdd-logic-c1612-riposa-bcu/$source" > "$stage/$source"
done
cp "$delivery/check.py" "$stage/"
git show "$mem:$project/review/mem-r1503-rzq-rail/diagonal.patch" > "$stage/diagonal.patch"
git show "$mem:$project/review/mem-r1503-rzq-rail/verification.json" > "$stage/memory.json"
for trial in baseline candidato memory ab ba access usb; do
    mkdir "$stage/$trial"
    cp "$stage/$base"/phy-joint.kicad_{pro,dru} "$stage/$trial/"
done

work=$stage
py=${KICAD_PYTHON:-python3}
cli=${KICAD_CLI:-kicad-cli}
cad() { "$@"; }
if [[ ${KICAD_NATIVE:-0} != 1 ]]; then
    work=/work
    py=/usr/bin/python3
    cli=/usr/bin/kicad-cli
    root=${KICAD_ROOTFS:-$HOME/.local/opt/kicad-10.0.7-arm64/rootfs}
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
                TMPDIR=/work KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints "$@"
        ' _ "$root" "$stage" "$@"
    }
fi
[[ $(cad "$cli" version) == 10.0.7 ]]
cad "$py" -B -c 'import pcbnew; assert "10.0.7" in pcbnew.Version()'
selector=$exp/usb-current-selector
for trial in baseline candidato memory ab ba access usb; do
    if [[ $trial == usb ]]; then
        cp "$stage/$selector"/phy-joint.kicad_{pro,dru} "$stage/$trial/"
        sed -E -e "s|/Users/[^/]+/Documents/Phoenix/hardware/|$work/hardware/|g" \
            -e 's|[$][{]KIPRJMOD[}]|'"$work/$selector"'|g' \
            "$stage/$selector/fp-lib-table" > "$stage/$trial/fp-lib-table"
    else
        sed "s|\${KIPRJMOD}|$work/$base|g" "$stage/$base/fp-lib-table" > "$stage/$trial/fp-lib-table"
    fi
done
cp "$stage/$base"/phy-joint.kicad_{pcb,pro,dru} "$stage/"
cp "$stage/phy-joint.kicad_pcb" "$stage/baseline/"
cp "$stage/phy-joint.kicad_pcb" "$stage/memory/phy-joint.kicad_pcb"
sed '2s/diagonal.kicad_pcb/phy-joint.kicad_pcb/' "$stage/diagonal.patch" |
    (cd "$stage/memory" && git apply --no-index -p0 -)
cad "$py" -B "$work/route.py" "$work/phy-joint.kicad_pcb" "$work/candidato/phy-joint.kicad_pcb"
cad "$py" -B "$work/route.py" "$work/phy-joint.kicad_pcb" "$work/access/phy-joint.kicad_pcb" --access
cad "$py" -B "$work/check.py" "$work" build
for trial in baseline candidato memory ab ba access usb; do
    cad "$cli" pcb drc --format json -o "$work/$trial/drc.json" "$work/$trial/phy-joint.kicad_pcb" >&2
done
cad "$py" -B "$work/check.py" "$work" verify
