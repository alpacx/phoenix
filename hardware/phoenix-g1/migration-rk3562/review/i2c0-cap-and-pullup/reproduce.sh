#!/usr/bin/env bash
set -euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
hardware=$(cd "$here/../../.." && pwd)
experiments="$hardware/migration-rk3562/experiments"
layout="$experiments/phy-power-parallel"
checkpoint="$layout/layout-eth-cfg-ext-lcsc.json"
source="$layout/runs/eth-cfg-ext-lcsc"
scratch=$(mktemp -d)
export PHOENIX_I2C0_HARDWARE="$hardware"
export PHOENIX_I2C0_CLI="${KICAD_CLI:-$(command -v kicad-cli)}"
kicad_python="${KICAD_PYTHON:-python3}"

cp "$source"/phy-joint.kicad_{pcb,pro,dru} "$scratch/"
sed "s|\${KIPRJMOD}|$source|g" "$source/fp-lib-table" > "$scratch/fp-lib-table"
"$PHOENIX_I2C0_CLI" pcb drc --format json -o "$scratch/drc.json" "$scratch/phy-joint.kicad_pcb" >&2

# The historical selector table uses absolute macOS paths. Resolve them in its temporary copy.
cat > "$scratch/selector-cli" <<'WRAPPER'
#!/usr/bin/env bash
set -euo pipefail
board="${!#}"
table="$(dirname "$board")/fp-lib-table"
sed "s|/Users/[^/]*/Documents/Phoenix/hardware/phoenix-g1/|$PHOENIX_I2C0_HARDWARE/|g" "$table" > "$table.resolved"
mv "$table.resolved" "$table"
exec "$PHOENIX_I2C0_CLI" "$@"
WRAPPER
chmod +x "$scratch/selector-cli"
KICAD_CLI="$scratch/selector-cli" "$kicad_python" -B "$experiments/usb-current-selector/verify_layout_delta.py" \
    "$checkpoint" --output "$scratch/usb.json"

"$kicad_python" -B "$here/model.py" "$scratch/phy-joint.kicad_pcb" "$scratch/drc.json" "$scratch/usb.json"
