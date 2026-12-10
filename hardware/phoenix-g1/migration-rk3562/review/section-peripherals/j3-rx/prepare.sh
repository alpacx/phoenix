#!/bin/bash
set -euo pipefail
out=$(realpath "${1:?directory di riproduzione}")
p=hardware/phoenix-g1/migration-rk3562
layout=$p/experiments/phy-power-parallel
selector=$p/experiments/usb-current-selector
kit=$p/review/section-peripherals/j3-rx
test ! -e "$out/$p"
git archive 83b54222161d "$layout/runs/c1612-r1503" "$layout/layout-c1612-r1503.json" \
    "$layout/layout-pmic-image-c468.json" "$layout/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" \
    "$layout/hanrun-reviewed.pretty" "$selector" "$p/experiments/emmc-system/system/kicad" \
    "$p/experiments/phy-compact-inductor/Phoenix_Compact.pretty" \
    hardware/phoenix-g1/tools/drc_regression.py | tar -x -C "$out"
cp "$kit/"*.py "$out/"
python3 - "$out" "$layout" "$selector" <<'PY'
import os, re, shutil, sys
from pathlib import Path
out, layout, selector = map(Path, sys.argv[1:])
parent = out / layout / "runs/c1612-r1503"
libs = {p.name:p for p in (out / "hardware").rglob("*.pretty")}
for stage in ("parent", "cut", "rail", "rx", "rollback", "usb", "rail-usb"):
    dest = out / stage
    dest.mkdir()
    source = out / selector if stage in ("usb","rail-usb") else parent
    for ext in ("kicad_pro", "kicad_dru"):
        shutil.copyfile(source / ("phy-joint."+ext), dest / ("phy-joint."+ext))
    def path(m):
        lib = libs.get(Path(m[1]).name)
        return '(uri "${KIPRJMOD}/' + os.path.relpath(lib, dest) + '")' if lib else m[0]
    (dest/"fp-lib-table").write_text(re.sub(r'\(uri "([^"]+)"\)',path,(source/"fp-lib-table").read_text()))
shutil.copyfile(parent/"phy-joint.kicad_pcb", out/"parent/phy-joint.kicad_pcb")
PY
git show b01aa057744a5709bcc184cd026555ba2ce89b4a:hardware/phoenix-g1/migration-rk3562/review/section-memory-k3-annulus/export_geometry.py > "$out/gerber_geometry.py"
