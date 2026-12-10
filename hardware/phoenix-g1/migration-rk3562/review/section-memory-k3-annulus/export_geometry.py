"""Measure the KiCad 10 X2 positive copper plots against the metric Excellon tool hit."""
import json
import math
from pathlib import Path
import re
import sys
from collections import Counter

RAIL = '+1V1_LPDDR4'
HIT = 'X27.412Y-8.35'
POINT = (27.412,-8.35)
LAYERS = ('F','In1','In2','In3','In4','B')

def commands(directory,kind):
    return [s for s in (directory/f'phy-joint-{kind}.drl').read_text().splitlines() if not s.startswith(';')]

def drill(root,directory):
    current = commands(directory,'PTH')
    i = current.index(HIT)
    tool = next(s for s in reversed(current[:i]) if re.fullmatch(r'T\d+',s))
    assert tool+'C0.200' in current and 'METRIC' in current
    assert current[:i]+current[i+1:]==commands(root/'parent-drill','PTH')
    assert commands(directory,'NPTH')==commands(root/'parent-drill','NPTH')
    return 0.1

def segment_distance(a,b):
    vx,vy=b[0]-a[0],b[1]-a[1]
    dx,dy=POINT[0]-a[0],POINT[1]-a[1]
    if vx==vy==0:
        return math.hypot(dx,dy)
    t = max(0,min(1,(dx*vx+dy*vy)/(vx*vx+vy*vy)))
    return math.hypot(dx-t*vx,dy-t*vy)

def flashes(shape,args,at):
    dx,dy=abs(POINT[0]-at[0]),abs(POINT[1]-at[1])
    if shape=='C':
        return math.hypot(dx,dy)-args[0]/2
    if shape=='R':
        return math.hypot(max(0,dx-args[0]/2),max(0,dy-args[1]/2))
    if shape=='O':
        r=min(args)/2
        return math.hypot(max(0,dx-args[0]/2+r),max(0,dy-args[1]/2+r))-r
    # Bounding circles for remote macro flashes. Only discard if farther than
    # every reported minimum, with a separate final assertion on that bound.
    if shape=='RoundRect':
        radius=args[0]+max(math.hypot(x,y) for x,y in zip(args[1:9:2],args[2:9:2]))
    elif shape=='RotRect':
        radius=math.hypot(*args[:2])/2
    else:
        assert re.fullmatch(r'FreePoly[0-7]',shape)
        radius=1   # verified from all macro vertices below, irrespective of rotation
    return ('bound',math.hypot(dx,dy)-radius)

def filled_distance(contours):
    # KiCad emits fractured filled polygons. Matched outward/return bridge
    # edges are seams in a solid region and are excluded from the boundary.
    edges=Counter()
    parity=0
    for ring in contours:
        assert ring[0]==ring[-1]
        for a,b in zip(ring,ring[1:]):
            if a==b:
                continue
            if (a[1]>POINT[1]) != (b[1]>POINT[1]):
                cross=a[0]+(b[0]-a[0])*(POINT[1]-a[1])/(b[1]-a[1])
                parity ^= cross>POINT[0]
            key=tuple(sorted((a,b)))
            edges[key]+=1 if a<b else -1
    assert not parity, 'K3 lies inside foreign filled copper'
    return min(segment_distance(*e) for e,n in edges.items() if n)

def scan(path,diameter,hole):
    raw=path.read_text()
    assert '%FSLAX46Y46*%' in raw and '%MOMM*%' in raw and '%LPD*%' in raw
    assert not re.search(r'^%LPC|^G0[23]|^%L[MR S]|^%SR',raw,re.M)
    for macro in re.findall(r'%AMFreePoly\d+\*\n4,1,\d+,(.*?),\$1\*%',raw):
        coords=list(map(float,macro.split(',')))
        assert all(math.hypot(x,y)<1 for x,y in zip(coords[::2],coords[1::2]))
    apertures={}
    nearest={}
    region=None
    own=[]
    macro_lower=math.inf
    net=attr=pad=None
    def take(kind,dist,where):
        if kind not in nearest or dist<nearest[kind][0]:
            nearest[kind]=(dist,net,where)
    for line in raw.splitlines():
        if line.startswith('%TA.AperFunction,'):
            attr=line.split(',',1)[1][:-2].split(',')[0]
        elif line.startswith('%ADD'):
            ident,shape,params=re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
            apertures[int(ident)]=(shape,list(map(float,params.split('X'))),attr)
        elif line.startswith('%TO.N,'):
            net=line[6:-2]
        elif line.startswith('%TO.P,'):
            pad=line[6:-2]
        elif line in ('%TD*%','%TD.N*%'):
            net=pad=None
        elif line.startswith('%TD.P*%'):
            pad=None
        elif re.fullmatch(r'D\d+\*',line):
            shape,args,kind=apertures[int(line[1:-1])]
        elif line=='G36*':
            region=[]
        elif line=='G37*':
            assert net=='GND'
            take('plane',filled_distance(region),'GND region')
            region=None
        elif line.startswith(('X','Y')):
            m=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',line)
            x,y,op=m.groups()
            at=(int(x)/1e6,int(y)/1e6)
            if region is not None:
                if op=='2':
                    region.append([])
                else:
                    assert op=='1'
                region[-1].append(at)
            elif op=='3':
                if at==POINT and kind=='ViaPad':
                    assert net==RAIL and shape=='C'
                    own.append(args[0])
                elif net!=RAIL:
                    val=flashes(shape,args,at)
                    if isinstance(val,tuple):
                        macro_lower=min(macro_lower,val[1])
                    else:
                        take('via_land' if kind=='ViaPad' else 'component_pad',val,[*at,pad])
            elif op=='1' and net!=RAIL:
                assert shape=='C'
                take('track',segment_distance(prev,at)-args[0]/2,[prev,at])
            prev=at
    assert own==[diameter] and region is None
    # Some inner layers have no component pad in the local window. Enforce
    # the bound on global foreign-copper minimum, and suppress unproven pad
    # category minima where a remote macro might beat the analytic shapes.
    assert macro_lower>min(d for d,_,_ in nearest.values())
    if 'component_pad' in nearest and macro_lower<nearest['component_pad'][0]:
        del nearest['component_pad']
    def format_gap(sample):
        distance,net,where=sample
        return dict(net=net,feature=where,land_to_copper_um=round((distance-diameter/2)*1000,3),
            hole_to_copper_um=round((distance-hole)*1000,3),
            hole_to_copper_after_25um=round((distance-hole)*1000-25,3))
    return dict(aperture_diameter_mm=own[0],ring_nominal_um=round((diameter/2-hole)*1000,3),
        ring_after_25um=round((diameter/2-hole)*1000-25,3),
        foreign_min=format_gap(min(nearest.values(),key=lambda x:x[0])),
        by_feature={k:format_gap(v) for k,v in sorted(nearest.items())})

if __name__=='__main__':
    root=Path(sys.argv[1])
    for name,diameter in [('control',0.450),('k3-470',0.470),('k3-500',0.500)]:
        path=root/name
        hole=drill(root,path/'drill')
        layers={l+'.Cu':scan(path/'gerber'/f'phy-joint-{l}_Cu.gbr',diameter,hole) for l in LAYERS}
        k4=layers['F.Cu']['by_feature']['track']
        assert k4['net']=='GND' and k4['feature']==[(28.0,-8.125),(28.87,-8.995)]
        if diameter==0.5:
            assert abs(k4['land_to_copper_um']-229.579)<0.002
        data=dict(excellon=HIT,diameter_mm=diameter,hole_mm=2*hole,other_drills_identical=True,
            budget_for_half_drill_oversize_plus_copper_recession_um=round((diameter/2-hole)*1000-125,3),
            layers=layers)
        (path/'cam.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
