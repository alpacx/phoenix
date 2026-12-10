#!/usr/bin/env bash
# Run from repository root with a fresh CAD_SCRATCH.
set -euo pipefail
out=$(realpath "${CAD_SCRATCH:?}")
m=${CAD_MOUNT:-$out}
cli=${KICAD_CLI:-kicad-cli}
py=${KICAD_PYTHON:-python3}
kit=$(cd "$(dirname "$0")" && pwd)
bash "$kit/setup.sh"
mkdir -p "$out/temp"
test "$("$cli" version)" = '10.0.7'
"$cli" pcb drc --format json -o "$m/fresh.json" "$m/phy-joint.kicad_pcb"
bash "$kit/cases.sh" cut reset reset-usb
for name in reset reset-usb; do
    "$py" -B "$m/reference_paths.py" measure "$m" "$name"
done
bash "$kit/cases.sh" m6 m6-usb rollback
bash "$kit/export.sh"
python3 -B "$out/fabrication.py" "$out"
for name in m6 m6-usb; do
    "$py" -B "$m/reference_paths.py" measure "$m" "$name"
done
"$py" -B "$m/window.py" audit "$m" m6
python3 -B "$kit/collect.py" "$out"
bash "$kit/packaged.sh" reset-usb
bash "$kit/packaged.sh" m6-usb
python3 -B "$kit/plane_export.py" "$out"
cmp "$out/plane-export.json" "$kit/plane-export.json"
cmp "$out/batch.json" "$kit/batch.json"
