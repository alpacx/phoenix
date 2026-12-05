#!/usr/bin/env bash
set -euo pipefail

mode=${1:?Use stage or run, followed by a private directory}
scratch=${2:?Pass an absolute path to the private directory}
[[ "$scratch" = /* ]]
relative=hardware/phoenix-g1/migration-rk3562/experiments
layout=phy-power-parallel
run=runs/eth-cfg-ext-lcsc
name=phy-joint
target="$scratch/$relative"

case "$mode" in
stage)
    # Invoke from the repository root. Start in an empty private directory.
    mkdir -p "$target/$layout/$run" "$scratch/hardware/phoenix-g1/tools"
    for file in "$name.kicad_pcb" "$name.kicad_pro" "$name.kicad_dru" fp-lib-table drc.json; do
        cp "$relative/$layout/$run/$file" "$target/$layout/$run/"
    done
    cp "$relative/$layout/"layout-{pmic-image-c468,eth-cfg-ext-lcsc}.json "$target/$layout/"
    sha256sum --check <<EOF
f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe  $target/$layout/layout-eth-cfg-ext-lcsc.json
8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255  $target/$layout/$run/$name.kicad_pcb
EOF
    parent=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["board"])' \
        "$target/$layout/layout-pmic-image-c468.json")
    mkdir -p "$target/$layout/$(dirname "$parent")" \
        "$target/emmc-system/system/kicad" "$target/phy-compact-inductor/pcb"
    cp "$relative/$layout/$parent" "$target/$layout/$parent"
    cp -R "$relative/$layout/hanrun-reviewed.pretty" "$target/$layout/"
    cp -R "$relative/emmc-system/system/kicad/"*.pretty "$target/emmc-system/system/kicad/"
    cp -R "$relative/phy-compact-inductor/Phoenix_Compact.pretty" "$target/phy-compact-inductor/"
    cp -R "$relative/usb-current-selector" "$target/"
    cp hardware/phoenix-g1/tools/drc_regression.py "$scratch/hardware/phoenix-g1/tools/"
    cp "$(dirname "$0")/"{measure.py,replay.sh} "$scratch/"
    ;;
run)
    cli=${KICAD_CLI:-kicad-cli}
    py=${KICAD_PYTHON:-python3}
    pcb="$target/$layout/$run/$name.kicad_pcb"
    usb="$target/usb-current-selector"
    mkdir -p "$scratch/cam"
    "$cli" pcb export drill --excellon-separate-th -o "$scratch/cam/" "$pcb"
    "$cli" pcb export gerbers -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu -o "$scratch/cam/" "$pcb"
    "$cli" pcb drc --format json -o "$scratch/drc.json" "$pcb"
    # Resolve historical absolute library URIs inside the private USB copy.
    sed -E "s|/Users/[^\"]*/$relative|$target|g" "$usb/fp-lib-table" > "$usb/fp-lib-table.replay"
    mv "$usb/fp-lib-table.replay" "$usb/fp-lib-table"
    KICAD_CLI="$cli" "$py" -B "$usb/verify_layout_delta.py" "$target/$layout/layout-eth-cfg-ext-lcsc.json" \
        --output "$scratch/usb.json"
    "$py" -B "$scratch/measure.py" "$pcb" "$scratch/cam" "$scratch/verification.json" \
        "$target/$layout/$run/drc.json" "$scratch/drc.json" "$scratch/usb.json"
    ;;
*)
    exit 2
    ;;
esac
