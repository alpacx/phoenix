#!/usr/bin/env bash
# From the repository root, pass an empty scratch directory.
set -euo pipefail
w=$(realpath "${1:?scratch}")
d=hardware/phoenix-g1/migration-rk3562
r=$d/review
p=$d/experiments/phy-power-parallel
h=0edeb80c0bf55c5304c91c05fb13d9f98ac2809e
m=b01aa057744a5709bcc184cd026555ba2ce89b4a
u=b10b283b0eb049c37ebbdd7156c79a7cd4ff3d6e
# Later changes of origin/hardware are compatible only while the adopted files match.
for file in "$p/layout-c1612-r1503.json" "$p/runs/c1612-r1503/phy-joint."{kicad_pcb,kicad_dru,kicad_pro}; do
    test "$(git rev-parse "$h:$file")" = "$(git rev-parse "origin/hardware:$file")"
done
test -z "$(ls -A "$w")"
mkdir -p "$w"/{adopted,memory,usb,tmp}
git archive "$h" "$p/layout-c1612-r1503.json" "$p/runs/pmic-image-ldo-c468/phy-joint.kicad_pcb" "$d/experiments/usb-current-selector" hardware/phoenix-g1/tools/drc_regression.py | tar x -C "$w"
git ls-tree -r --name-only "$h" "$d" | grep -E '\.pretty/[^/]+\.kicad_mod$' | grep -E '/(kicad/[^/]+|phy-power-parallel/hanrun-reviewed|phy-compact-inductor/Phoenix_Compact)\.pretty/' > "$w/library-files"
# Extract the footprint libraries at the exact paths referenced by the adopted project.
mapfile -t libs < <(sed 's@/[^/]*$@@' "$w/library-files" | sort -u)
git archive "$h" "${libs[@]}" | tar x -C "$w"
for ext in kicad_pcb kicad_pro kicad_dru; do
    git show "$h:$p/runs/c1612-r1503/phy-joint.$ext" > "$w/adopted/phy-joint.$ext"
done
git show "$m:$r/section-memory-f3-margin/boards/cam-plus-k3.kicad_pcb" > "$w/memory/phy-joint.kicad_pcb"
git show "$u:$r/section-usb/b7-in2/combined/phy-joint.kicad_pcb" > "$w/usb/phy-joint.kicad_pcb"
git show "$u:$r/section-usb/b7-in2/combined/fp-lib-table" > "$w/fp-lib-table.in"
git show "$u:$r/section-usb/b7-in2/evidence.zip" > "$w/prior.zip"
cp "$r/board-continuity/"*.py "$w/"
git show "$u:$r/section-usb/tx1-ritorno-comune/copper_plot.py" > "$w/copper_plot.py"

git show "$u:$r/section-usb/u8-retro/combined/phy-joint.kicad_pcb" > "$w/u8-input.kicad_pcb"
