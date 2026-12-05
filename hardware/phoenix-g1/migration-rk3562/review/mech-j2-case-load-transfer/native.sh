#!/usr/bin/env bash
# Run from repository root with the isolated KiCad 10.0.7 ARM64 rootfs.
set -euo pipefail
root=${KICAD_ROOTFS:-"$HOME/.local/opt/kicad-10.0.7-arm64/rootfs"}
private=$(mktemp -d)
trap 'rm -rf -- "$private"' EXIT
source=hardware/phoenix-g1/migration-rk3562/experiments
dest=$private/phoenix-g1/migration-rk3562/experiments
layout=phy-power-parallel
mkdir -p "$private"/{cam,scratch,phoenix-g1/tools} "$dest/$layout/runs/pmic-image-ldo-c468" \
  "$dest/phy-compact-inductor/pcb" "$dest/emmc-system/system/kicad"
cp hardware/phoenix-g1/tools/drc_regression.py "$private/phoenix-g1/tools/"
cp -a "$source/usb-current-selector" "$dest/"
cp -a "$source/$layout/runs/eth-cfg-ext-lcsc" "$dest/$layout/runs/"
cp "$source/$layout/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" "$dest/$layout/runs/pmic-image-ldo-c468/"
cp "$source/$layout"/layout-{eth-cfg-ext-lcsc,pmic-image-c468}.json "$dest/$layout/"
cp -a "$source/$layout/hanrun-reviewed.pretty" "$dest/$layout/"
cp -a "$source/phy-compact-inductor/Phoenix_Compact.pretty" "$dest/phy-compact-inductor/"
cp -a "$source/emmc-system/system/kicad/"*.pretty "$dest/emmc-system/system/kicad/"
exp=/mnt/phoenix-g1/migration-rk3562/experiments
sed -E -i 's|/Users/[^"]*/experiments/|/mnt/phoenix-g1/migration-rk3562/experiments/|g' "$dest/usb-current-selector/fp-lib-table"
run() {
  unshare -Urmpf bash -ceu '
    root=$1
    mount --make-rprivate /
    mount --rbind /dev "$root/dev"
    mount -t proc proc "$root/proc"
    mount --bind "$2" "$root/mnt"
    shift 2
    exec chroot "$root" env -i HOME=/mnt TMPDIR=/mnt/scratch PATH=/usr/bin:/bin LC_ALL=C.UTF-8 KICAD10_FOOTPRINT_DIR=/usr/share/kicad/footprints "$@"
  ' _ "$root" "$private" "$@"
}
run_dir=$exp/$layout/runs/eth-cfg-ext-lcsc
board=$run_dir/phy-joint.kicad_pcb
run kicad-cli pcb drc --format json -o /mnt/drc.json "$board" >&2
run kicad-cli pcb export gerbers --layers F.Fab,F.CrtYd,B.CrtYd,F.Cu,B.Cu,Edge.Cuts -o /mnt/cam/ "$board" >&2
run kicad-cli pcb export drill --excellon-separate-th -o /mnt/cam/ "$board" >&2
run python3 -B "$exp/usb-current-selector/verify_layout_delta.py" "$exp/$layout/layout-eth-cfg-ext-lcsc.json" --output /mnt/usb.json >&2
cmp "$private/usb.json" "$source/$layout/runs/eth-cfg-ext-lcsc/usb.json"
cmp "$private/${board#/mnt/}" "$source/$layout/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb"
python3 - "$private" "${run_dir#/mnt/}" <<'PY'
from collections import Counter
import json
import re
from pathlib import Path
import sys

private = Path(sys.argv[1])
baseline = json.loads((private / sys.argv[2] / "drc.json").read_text())
actual = json.loads((private / "drc.json").read_text())
def signatures(rows):
    return Counter((row["type"], row["severity"], tuple(sorted(
        (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in row["items"]
    ))) for row in rows)
assert signatures(actual["violations"]) == signatures(baseline["violations"])

def open_nets(rows):
    counts = Counter()
    for row in rows:
        names = {match[1] for item in row["items"]
                 if (match := re.search(r"\[([^\]]+)\]", item["description"]))}
        assert len(names) == 1, row
        counts[names.pop()] += 1
    return counts

opened = open_nets(actual["unconnected_items"])
assert opened == open_nets(baseline["unconnected_items"])
usb = json.loads((private / "usb.json").read_text())
files = [path for path in (private / "cam").iterdir() if path.suffix in (".gbr", ".gtl", ".gbl", ".gm1", ".drl")]
assert len(files) == 8 and all(path.stat().st_size for path in files)
print(json.dumps({
    "kicad": actual["kicad_version"],
    "drc_signatures": dict(Counter(row["type"] for row in actual["violations"])),
    "unconnected": len(actual["unconnected_items"]),
    "open_nets": len(opened),
    "layout_pairs": usb["validated_layout_pairs"],
    "usb_pairs": usb["validated_selector_pairs"],
    "cam_exports": sorted(path.name for path in files),
    "checkpoint_sha256": usb["layout_sha256"],
    "net_joins_closed": 0
}, indent=2))
PY
