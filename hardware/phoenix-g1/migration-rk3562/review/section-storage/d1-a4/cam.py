"""Measure each of the five traces and all six lands in the actual plot."""
from collections import Counter
import hashlib
import itertools
import math
import re
import json
from pathlib import Path
import sys

import export_geometry as x2
from fabrication import primitives, closest

base_flash=x2.flashes

def flash_distance(shape,args,at):
    if shape=='RoundRect':
        # The plot macro is the four-corner rectangle dilated by radius $1.
        corners=set(zip(args[1:9:2],args[2:9:2]))
        xs,ys=zip(*corners)
        if corners==set(itertools.product((min(xs),max(xs)),(min(ys),max(ys)))):
            dx,dy=(p-v for p,v in zip(x2.POINT,at))
            return math.hypot(max(0,min(xs)-dx,dx-max(xs)),
                              max(0,min(ys)-dy,dy-max(ys)))-args[0]
    return base_flash(shape,args,at)

def run(root):
    a,b=root/'A',root/'B'
    x2.POINT=(34.2,-16.6)
    x2.HIT='X34.2Y-16.6'
    x2.RAIL='EMMC_D1'
    current=x2.commands(b/'drill','PTH')
    assert current.count(x2.HIT)==1
    pos=current.index(x2.HIT)
    tool=next(t for t in reversed(current[:pos]) if re.fullmatch(r'T\d+',t))
    assert tool+'C0.200' in current and 'METRIC' in current
    assert current[:pos]+current[pos+1:]==x2.commands(a/'drill','PTH')
    assert x2.commands(a/'drill','NPTH')==x2.commands(b/'drill','NPTH')
    radius=.1
    x2.flashes=flash_distance
    layers={l:x2.scan(b/'gerber'/f'phy-joint-{l}_Cu.gbr',.45,radius) for l in x2.LAYERS}
    copper=list(primitives(b/'gerber/phy-joint-B_Cu.gbr'))
    before=list(primitives(a/'gerber/phy-joint-B_Cu.gbr'))
    launched=[t for t in (Counter(copper)-Counter(before)).elements() if t[0]!=t[1]]
    assert len(launched)==5 and all(t[3]==x2.RAIL and t[2]==.1 for t in launched)
    assert not (Counter(before)-Counter(copper))
    foreign=[t for t in copper if t[3]!=x2.RAIL]
    traces=[closest([t],foreign) for t in sorted(launched)]
    direct=closest([((36.25,-12.25),x2.POINT,.1,x2.RAIL,True)],
                   [t for t in before if t[3]!=x2.RAIL])
    assert direct['gap_um']<200
    hashes={}
    for folder in (a,b):
        for path in [*folder.glob('gerber/*.gbr'),*folder.glob('drill/*.drl')]:
            lines=[line for line in path.read_text().splitlines() if not line.startswith((
                '%TF.CreationDate,','G04 Created by KiCad','; #@! TF.CreationDate,','; DRILL file '))]
            hashes[str(path.relative_to(root))]=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    assert len(hashes)==16
    assert min(t['gap_um'] for t in traces)>=200
    assert min(t['foreign_min']['land_to_copper_um'] for t in layers.values())>=200
    assert min(t['foreign_min']['hole_to_copper_um'] for t in layers.values())>=250
    result=dict(additional_plated_hit=x2.HIT,tool_mm=radius*2,other_drills_identical=True,
                straight_BCu_control=direct,layers=layers,traces=traces,normalized_plot_sha256=hashes)
    (root/'cam.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    run(Path(sys.argv[1]))
