#!/usr/bin/env bash
# Run from the repository root with the three private Git inputs available.
set -euo pipefail
umask 077
r=hardware/phoenix-g1/migration-rk3562/review/board-continuity
w=$(mktemp -d "${TMPDIR:-/tmp}/rk3562-replay.XXXXXXXX")
trap 'rm -rf -- "$w"' EXIT
bash "$r/prepare.sh" "$w"
for script in check_board finish finish_dm return_via; do
    bash "$r/cad.sh" "$w" python3 -B "/work/$script.py"
done
for item in combinato:combined b6:b6 dm:dm ritorno:ritorno; do
    file=${item%:*}
    stage=${item#*:}
    for ext in kicad_pcb kicad_pro kicad_dru; do
        cmp "$w/$stage/phy-joint.$ext" "$r/$file/phy-joint.$ext"
    done
    cmp "$w/$stage.json" "$r/$file/verifica.json"
done
# Extend the verified U9 board. Check the rules, footprint libraries and generated evidence.
for script in merge_u8 verify_mux u8_returns; do
    bash "$r/cad.sh" "$w" python3 -B "/work/$script.py"
done
for stage in u8-tx2 mux-tx1 u8-returns; do
    for ext in kicad_pcb kicad_pro kicad_dru; do
        cmp "$w/$stage/phy-joint.$ext" "$r/$stage/phy-joint.$ext"
    done
    cmp "$w/$stage/verifica.json" "$r/$stage/verifica.json"
    cmp "$r/ritorno/fp-lib-table" "$r/$stage/fp-lib-table"
done

bash "$r/cad.sh" "$w" python3 -B /work/drc_objects.py
# KiCad may choose different ratsnest endpoints inside the same connected island.
# Compare the violation objects and net counts independently of that choice.
python3 - "$r/drc-objects.json" "$w/drc-objects.json" <<'PY'
import json
import sys
from pathlib import Path
first, second = [json.loads(Path(arg).read_text()) for arg in sys.argv[1:]]
for report in (first, second):
    for stage in report['stages'].values():
        del stage['unconnected_markers_added'], stage['unconnected_markers_removed']
assert first == second
PY


# Verify the delivered footprint library paths from their actual relative location.
installed="$w/$r/u8-returns"
mkdir -p "$installed"
cp "$r/u8-returns/phy-joint."{kicad_pcb,kicad_pro,kicad_dru} "$r/u8-returns/fp-lib-table" "$installed/"
bash "$r/cad.sh" "$w" kicad-cli pcb drc --format json -o /work/stored-drc.json "/work/$r/u8-returns/phy-joint.kicad_pcb"
bash "$r/cad.sh" "$w" python3 -B -c "
import sys
sys.path.insert(0,'/work')
from drc_objects import markers,counts_by_net,read,W,NAME
a,b=read(W/'stored-drc.json'),read((W/'u8-returns'/NAME).with_suffix('.drc.json'))
assert markers(a,'violations')==markers(b,'violations')
assert counts_by_net(markers(a,'unconnected_items'))==counts_by_net(markers(b,'unconnected_items'))
"
bash "$r/cad.sh" "$w" python3 -B /work/j1_west.py
cmp "$w/j1-west-rejected.json" "$r/j1-west-rejected.json"
