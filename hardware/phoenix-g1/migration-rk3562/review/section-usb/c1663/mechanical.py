"""Audit the entire immutable board description and C1663 assembly clearance."""
import hashlib
import json
from pathlib import Path
import re
import sys
import pcbnew as pcb

from coupon import NAME, key

ITEM=re.compile(r'^\t\((?:segment|via|arc|footprint)\b[^\n]*\n.*?^\t\)\n',re.M|re.S)
FILL=re.compile(r'^\t\t\(filled_polygon\n.*?^\t\t\)\n',re.M|re.S)

def immutable(path):
    # All footprint and copper records are compared by UUID by coupon_verify.
    text=ITEM.sub('',path.read_text())
    text,n=FILL.subn('',text)
    assert n==2
    return hashlib.sha256(text.encode()).hexdigest()

def placement(path):
    board=pcb.LoadBoard(str(path))
    cap=board.FindFootprintByReference('C1663')
    court=cap.GetCourtyard(pcb.B_Cu)
    assert court.OutlineCount()==1
    distances=[]
    missing=[]
    for f in board.GetFootprints():
        if key(f)==key(cap):
            continue
        other=f.GetCourtyard(pcb.B_Cu)
        if other.OutlineCount():
            distances.append((court.GetClearance(other)/1e6,f.GetReference(),key(f)))
        elif f.GetLayer()==pcb.B_Cu:
            missing.append(f.GetReference())
    return dict(nearest_B_CrtYd=sorted(distances)[:3],B_footprints_without_courtyard=sorted(missing))

def main(root):
    check={}
    for s in ('parent','cut','move','p-only','n-only','launch','combined','combined-p-only','reverse'):
        folder=root if s=='parent' else root/s
        source=root/'selector' if s.startswith('combined') else root
        old=immutable(source/NAME)
        new=immutable(folder/NAME)
        assert old==new
        for cfg in ('phy-joint.kicad_pro','phy-joint.kicad_dru'):
            assert (source/cfg).read_bytes()==(folder/cfg).read_bytes()
        check[s]=new
    result=dict(board_records_outside_footprints_copper_and_fill_sha256=check,
                courtyards={s:placement(f/NAME) for s,f in [('parent',root),('move',root/'move')]})
    assert result['courtyards']['move']['nearest_B_CrtYd'][0][0]>0
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    main(Path(sys.argv[1]))
