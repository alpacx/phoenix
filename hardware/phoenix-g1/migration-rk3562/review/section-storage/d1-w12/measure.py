"""Measure the positive copper Gerbers and compare both drill programs."""
from collections import Counter
import hashlib
import math
from pathlib import Path
import sys

import cam as d1
import export_geometry as x2
from fabrication import closest, primitives


def exports(directory):
    hashes={}
    for path in [*directory.glob('gerber/*.gbr'),*directory.glob('drill/*.drl')]:
        lines=[s for s in path.read_text().splitlines() if not s.startswith((
            '%TF.CreationDate,','G04 Created by KiCad','; #@! TF.CreationDate,','; DRILL file '))]
        hashes[path.name]=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()
    assert len(hashes)==8
    return hashes


def run(root):
    import json
    a,b=(root/n for n in ('A','B'))
    old,new=(Counter(primitives(p/'gerber/phy-joint-F_Cu.gbr')) for p in (a,b))
    removed=list((old-new).elements())
    path=sorted((new-old).elements(),key=lambda t:-t[0][1])
    rail='+1V1_LPDDR4'
    assert len(removed)==1 and len(path)==5
    assert all(t[2:]==(.1,rail,True) for t in path+removed)
    points=[t[0] for t in path]+[path[-1][1]]
    assert all(t[1]==points[i+1] for i,t in enumerate(path))
    assert removed[0][:2]==(points[0],points[-1])
    assert points[0][0]==points[1][0]==points[-2][0]==points[-1][0]==34.75
    # The two unchanged straight tails are shared by both unions of capsules.
    # Both the removed middle capsule and its three replacements fit this box.
    assert all(34.65+.1-1e-10<=x<=34.9-.1+1e-10 and
               16.33+.1-1e-10<=-y<=17.08-.1+1e-10 for x,y in points[1:-1])
    length=sum(math.dist(*t[:2]) for t in path)
    delta=length-math.dist(*removed[0][:2])
    assert 0<delta<=.010
    site=(34.2,-16.6)
    d1_pad=[t for t in new if t[:2]==(site,site) and t[3]=='EMMC_D1']
    assert len(d1_pad)==1 and d1_pad[0][2]==.225
    pwm=[t for t in new if t[3]=='LCD_BL_PWM']
    all_rail=[t for t in new if t[3]==rail]
    margins=dict(d1_to_all_rail=closest(d1_pad,all_rail),jog_to_pwm=closest(path[1:-1],pwm),
                 whole_branch_to_pwm=closest(path,pwm),jog_to_foreign=closest(path[1:-1],[t for t in new if t[3]!=rail]),
                 old_d1_to_rail=closest(d1_pad,[t for t in old if t[3]==rail]),
                 old_whole_branch_to_pwm=closest(removed,pwm))
    assert margins['d1_to_all_rail']['gap_um']>=244 and margins['jog_to_pwm']['gap_um']>=244
    assert margins['whole_branch_to_pwm']['gap_um']==margins['old_whole_branch_to_pwm']['gap_um']
    # Compare the rejected uniform offset specifically at the fixed PWM elbow.
    elbow=(35.2,-16.4)
    shifted=((points[0][0]+.05,points[0][1]),(points[-1][0]+.05,points[-1][1]),.1,rail,True)
    elbow_samples=[(elbow,elbow,t[2],t[3],True) for t in pwm if elbow in t[:2]]
    assert elbow_samples
    margins['uniform_50um_at_PWM_elbow']=closest([shifted],elbow_samples)
    margins['uniform_50um_to_all_PWM']=closest([shifted],pwm)
    hashes={p.name:exports(p) for p in (a,b)}
    assert [k for k in hashes['A'] if hashes['A'][k]!=hashes['B'][k]]==['phy-joint-F_Cu.gbr']
    for kind in ('PTH','NPTH'):
        assert x2.commands(a/'drill',kind)==x2.commands(b/'drill',kind)
    x2.POINT=site
    x2.RAIL='EMMC_D1'
    x2.flashes=d1.flash_distance
    layers={l:x2.scan(b/'gerber'/f'phy-joint-{l}_Cu.gbr',.45,.1) for l in x2.LAYERS}
    assert min(r['foreign_min']['land_to_copper_um'] for r in layers.values())>=200
    assert min(r['foreign_min']['hole_to_copper_um'] for r in layers.values())>=250
    result=dict(margins=margins,Gerber_axis_mm=length,added_length_mm=delta,width_mm=.2,
                changed_copper_bbox_mm=[34.65,16.33,34.9,17.08],layers=layers,
                normalized_sha256=hashes,excellon_programs_identical=True)
    (root/'cam.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
