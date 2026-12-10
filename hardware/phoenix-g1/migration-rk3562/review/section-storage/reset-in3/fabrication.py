"""Measure the actual metric X2 copper and the one additional PTH hit."""
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys

import export_geometry as x2

site=(37.425,-7.2)
x2.POINT=site
x2.HIT='X37.425Y-7.2'
x2.RAIL='EMMC_CLK'

def point_segment(p,a,b):
    v=[b[i]-a[i] for i in (0,1)]
    d=sum(t*t for t in v)
    u=max(0,min(1,sum((p[i]-a[i])*v[i] for i in (0,1))/d)) if d else 0
    return math.dist(p,[a[i]+u*v[i] for i in (0,1)])

def side(p,a,b):
    return (p[0]-a[0])*(b[1]-a[1])-(p[1]-a[1])*(b[0]-a[0])

def axis_gap(a,b,c,d):
    if side(c,a,b)*side(d,a,b)<0 and side(a,c,d)*side(b,c,d)<0:
        return 0
    return min(point_segment(a,c,d),point_segment(b,c,d),point_segment(c,a,b),point_segment(d,a,b))

def primitives(file):
    # B.Cu and In3 have no regions; reject unsupported image/state commands.
    raw=file.read_text()
    assert '%FSLAX46Y46*%' in raw and not re.search(r'^G36|^G0[23]|^%LPC|^%L[MR S]|^%SR',raw,re.M)
    net=None
    apertures={}
    for line in raw.splitlines():
        if line.startswith('%ADD'):
            ident,shape,args=re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
            apertures[int(ident)]=(shape,list(map(float,args.split('X'))))
        elif re.fullmatch(r'D\d+\*',line):
            shape,args=apertures[int(line[1:-1])]
        elif line.startswith('%TO.N,'):
            net=line[6:-2]
        elif line in ('%TD*%','%TD.N*%'):
            net=None
        elif line.startswith(('X','Y')):
            sx,sy,op=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',line).groups()
            at=(int(sx)/1e6,int(sy)/1e6)
            if op=='1':
                assert shape=='C'
                yield (prev,at,args[0]/2,net,True)
            if op=='3':
                if shape=='C':
                    radius=args[0]/2
                elif shape in ('O','R','RotRect'):
                    radius=math.hypot(*args[:2])/2
                elif shape=='RoundRect':
                    radius=args[0]+max(math.hypot(x,y) for x,y in zip(args[1:9:2],args[2:9:2]))
                else:
                    assert re.fullmatch(r'FreePoly[0-7]',shape)
                    radius=1 # Verified for all FreePoly vertices by x2.scan.
                yield (at,at,radius,net,shape=='C')
            prev=at

def closest(traces,foreign):
    exact=[]
    bound=math.inf
    for a,b,r,_,_ in traces:
        for c,d,s,net,is_exact in foreign:
            gap=axis_gap(a,b,c,d)-r-s
            if is_exact:
                exact.append((gap,net,c,d,a,b))
            else:
                bound=min(bound,gap)
    gap,net,c,d,a,b=min(exact,key=lambda t:t[0])
    assert bound>gap
    return dict(gap_um=round(1000*gap,6),foreign_net=net,foreign_xy=[c,d],tested_xy=[a,b])

def run(root):
    m6=root/'m6'
    hole=x2.drill(root,m6/'drill')
    for kind in ('PTH','NPTH'):
        assert x2.commands(root/'reset/drill',kind)==x2.commands(root/'parent-drill',kind)
    layers={}
    for layer in x2.LAYERS:
        file=m6/'gerber'/f'phy-joint-{layer}_Cu.gbr'
        data=x2.scan(file,.45,hole)
        assert data['foreign_min']['land_to_copper_um']>=200
        # Even if the nearest component macro was bounded rather than resolved,
        # the nearest of ALL foreign copper lower-bounds the drill-to-land gap.
        assert data['foreign_min']['hole_to_copper_um']>=250
        layers[layer]=data
    copper={}
    for layer in ('In3','B'):
        items=list(primitives(m6/'gerber'/f'phy-joint-{layer}_Cu.gbr'))
        clk=[t for t in items if t[3]=='EMMC_CLK' and (t[0]!=t[1] or t[0]==site)]
        assert len(clk)==(2 if layer=='In3' else 3)
        copper[layer+' clock']=closest(clk,[t for t in items if t[3]!='EMMC_CLK'])
        if layer=='In3':
            reset=[t for t in items if t[3]=='EMMC_RESET_N' and t[0]!=t[1] and t[1]!=(46.9,-6.4)]
            assert len(reset)==6
            copper['reset_to_clock']=closest(clk,reset)
            copper['reset_to_other']=closest(reset,[t for t in items if t[3] not in ('EMMC_RESET_N','EMMC_CLK')])
    assert all(v['gap_um']>=200 for v in copper.values())
    assert copper['reset_to_clock']['gap_um']>=225
    # Certify the shape difference: split the original capsule at the unchanged
    # rejoin; the two collinear pieces have exactly the same union as the parent.
    turns=[(36.775,7.350),(36.775,6.975),(37.175,6.575),(37.8,6.575),(38.225,7),(39.3,7)]
    points=[(x,-y) for x,y in turns+[(44.9,6.4)]]
    expected=list(zip(points,points[1:]))
    assert Counter((a,b) for a,b,r,n,_ in reset if r==.1)==Counter(expected)
    assert (39300-36500)*(6400-7300)==(7000-7300)*(44900-36500)
    for x,y in turns+[(36.5,7.3)]:
        assert 36.4+.1-1e-10<=x<=39.45-.1 and 6.4+.1<=y<=7.9-.1
    data=dict(site_plot_xy_mm=site,drill_mm=hole*2,reset_drill_files_match_parent=True,
              M6_only_extra_drill=True, nominal_annular_ring_um=125,
              shape_difference_within_window=True,layers=layers,trace_clearance=copper)
    (root/'fabrication.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    run(Path(sys.argv[1]))
