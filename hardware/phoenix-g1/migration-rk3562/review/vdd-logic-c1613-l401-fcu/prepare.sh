#!/usr/bin/env bash
# Stage the versioned inputs in a new private fixture.
set -euo pipefail
review=$(realpath "$(dirname "$0")")
root=$(git -C "$review" rev-parse --show-toplevel)
cd "$root"
fixture=$(mktemp -d /tmp/vdd-logic.XXXXXX)
hardware=hardware/phoenix-g1
experiments=$hardware/migration-rk3562/experiments
layout=$experiments/phy-power-parallel
original=$(git show "HEAD:$layout/layout-pmic-image-c468.json" | jq -er .board)
git archive HEAD "$hardware/tools" "$experiments/usb-current-selector" \
    "$layout/runs/eth-cfg-ext-lcsc" "$layout/layout-eth-cfg-ext-lcsc.json" \
    "$layout/layout-pmic-image-c468.json" "$layout/$original" \
    "$experiments/emmc-system/system/kicad" \
    "$experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    "$layout/hanrun-reviewed.pretty" | tar -x -C "$fixture"
mkdir -p "$fixture/$experiments/phy-compact-inductor/pcb"
cp "$review/replay.py" "$fixture/replay.py"
printf '%s\n' "$fixture"
