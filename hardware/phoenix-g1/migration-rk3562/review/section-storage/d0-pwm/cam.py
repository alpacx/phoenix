"""Read the actual six copper plots and the old/new metric Excellon hits."""
import json
from pathlib import Path
import re
import sys

import export_geometry as x2

def remove_hit(lines,hit):
    assert lines.count(hit)==1 and 'METRIC' in lines
    pos=lines.index(hit)
    tool=next(v for v in reversed(lines[:pos]) if re.fullmatch(r'T\d+',v))
    assert tool+'C0.200' in lines
    return lines[:pos]+lines[pos+1:],tool

def measure(root,name,parent):
    before,after=root/parent,root/name
    old,old_tool=remove_hit(x2.commands(before/'drill','PTH'),'X34.2Y-16.6')
    new,new_tool=remove_hit(x2.commands(after/'drill','PTH'),'X35.5Y-12.75')
    assert old_tool==new_tool and old==new
    assert x2.commands(before/'drill','NPTH')==x2.commands(after/'drill','NPTH')
    x2.POINT=(35.5,-12.75)
    x2.RAIL='EMMC_D0'
    layers={}
    for layer in x2.LAYERS:
        file=after/'gerber'/f'phy-joint-{layer}_Cu.gbr'
        data=x2.scan(file,.45,.10)
        assert data['foreign_min']['land_to_copper_um']>=200
        assert data['foreign_min']['hole_to_copper_um']>=250
        layers[layer]=data
    data=dict(plated_tool=old_tool,drill_mm=.2,old_xy_mm=[34.2,16.6],new_xy_mm=[35.5,12.75],
              other_plated_and_nonplated_drills_identical=True,layers=layers)
    (after/'cam.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    measure(Path(sys.argv[1]),sys.argv[2],sys.argv[3])
