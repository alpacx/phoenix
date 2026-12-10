#!/usr/bin/env bash
# Run from the repository root with KiCad 10.0.7.
set -euo pipefail

kit=$(cd "$(dirname "$0")" && pwd)
scratch=$(realpath "${1:?directory di lavoro privata vuota}")
export CAD_SCRATCH="$scratch"
mount=${CAD_MOUNT:-$scratch}
py=${KICAD_PYTHON:-python3}
bash "$kit/replay.sh"
python3 "$kit/cmd_clock_screen.py" "$PWD" "$scratch"
cp "$kit/"cmd_clock_{inventory,groups}.py "$scratch/"
"$py" -B "$mount/cmd_clock_inventory.py" inventory "$mount" > "$scratch/cmd-clock-inventory.json"
"$py" -B "$mount/cmd_clock_groups.py" groups "$mount" > "$scratch/cmd-clock-groups.json"
for pin in U1.M25 U1.M26 U8001.M5 U8001.M6 U1.L26 U1.J25 U1.J26 U1.H25 \
    U1.K27 U1.K26 U1.K25 U1.H26 U1.H27 U8001.C6 U1.1F14 \
    U8001.A3 U8001.A4 U8001.A5 U8001.B2 U8001.B3 U8001.B4 U8001.B5 U8001.B6 \
    U8001.C2 U8001.C4 U8001.N2 U8001.N5; do
    "$py" -B "$mount/cmd_clock_fixed.py" "$pin" > "$scratch/$pin-screen.json"
done
jq -s 'sort_by(.pin)' "$scratch/"*-screen.json > "$scratch/cmd-clock-fixed.json"
