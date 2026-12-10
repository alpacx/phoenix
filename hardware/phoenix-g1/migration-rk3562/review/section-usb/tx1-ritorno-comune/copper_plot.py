"""Measure analytic distances between Gerber strokes and X2 flashes in mm."""
import math
import re
from collections import namedtuple

Primitive = namedtuple('Primitive','net kind vertices radius closed')

def offset(at, vertices, degrees=0):
    c,s=math.cos(math.radians(degrees)),math.sin(math.radians(degrees))
    return [(at[0]+c*x-s*y,at[1]+s*x+c*y) for x,y in vertices]

def flash(net,kind,shape,args,at,macros):
    if shape=='C':
        return Primitive(net,kind,[at],args[0]/2,False)
    if shape=='O':
        w,h=args
        r=min(w,h)/2
        return Primitive(net,kind,offset(at,[(-w/2+r,-h/2+r),(w/2-r,h/2-r)]),r,False)
    if shape in ('R','RotRect'):
        w,h=args[0]/2,args[1]/2
        vertices=[(-w,-h),(w,-h),(w,h),(-w,h)]
        return Primitive(net,kind,offset(at,vertices,args[2] if shape=='RotRect' else 0),0,True)
    if shape=='RoundRect':
        return Primitive(net,kind,offset(at,zip(args[1:9:2],args[2:9:2]),args[9]),args[0],True)
    return Primitive(net,kind,offset(at,macros[shape],args[0]),0,True)

def parse(path):
    raw=path.read_text()
    assert '%FSLAX46Y46*%' in raw and '%MOMM*%' in raw and '%LPD*%' in raw
    assert not re.search(r'^%LPC|^G0[23]|^%L[MRS]|^%SR',raw,re.M)
    macros={}
    for name,coords in re.findall(r'%AM(FreePoly\d+)\*\n4,1,\d+,(.*?),\$1\*%',raw,re.S):
        numbers=list(map(float,coords.split(',')))
        macros[name]=list(zip(numbers[::2],numbers[1::2]))
    primitives=[]
    apertures={}
    net=None
    region=False
    for line in raw.splitlines():
        if line.startswith('%TA.AperFunction,'):
            kind=line.split(',',1)[1][:-2].split(',')[0]
        elif line.startswith('%ADD'):
            ident,shape,args=re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
            apertures[int(ident)]=(kind,shape,list(map(float,args.split('X'))))
        elif line.startswith('%TO.N,'):
            net=line[6:-2]
        elif line in ('%TD*%','%TD.N*%'):
            net=None
        elif re.fullmatch(r'D\d+\*',line):
            kind,shape,args=apertures[int(line[1:-1])]
        elif line=='G36*':
            # All region plots on this design are GND. All-layer probes are
            # GND; the only non-GND probes are on B.Cu, which has no region.
            assert net=='GND' and path.name.endswith(('In1_Cu.gbr','In4_Cu.gbr'))
            region=True
        elif line=='G37*':
            region=False
        elif line.startswith('X') and not region:
            x,y,op=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',line).groups()
            at=(int(x)/1e6,int(y)/1e6)
            if op=='1':
                assert shape=='C'
                primitives.append(Primitive(net,'track',[prev,at],args[0]/2,False))
            elif op=='3':
                primitives.append(flash(net,kind,shape,args,at,macros))
            prev=at
    return primitives

def point_segment(p,a,b):
    vx,vy=b[0]-a[0],b[1]-a[1]
    if vx==vy==0: return math.dist(p,a)
    t=max(0,min(1,((p[0]-a[0])*vx+(p[1]-a[1])*vy)/(vx*vx+vy*vy)))
    return math.hypot(p[0]-a[0]-t*vx,p[1]-a[1]-t*vy)

def cross(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def segment_distance(a,b,c,d):
    if cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0:
        return 0
    return min(point_segment(a,c,d),point_segment(b,c,d),point_segment(c,a,b),point_segment(d,a,b))

def distance(a,b,primitive):
    pts=primitive.vertices
    if len(pts)==1:
        return point_segment(pts[0],a,b)-primitive.radius
    edges=list(zip(pts,pts[1:]))
    if primitive.closed:
        edges.append((pts[-1],pts[0]))
        if sum((c[1]>a[1])!=(d[1]>a[1]) and
               a[0]<(d[0]-c[0])*(a[1]-c[1])/(d[1]-c[1])+c[0] for c,d in edges)%2:
            return -primitive.radius
    return min(segment_distance(a,b,c,d) for c,d in edges)-primitive.radius

def nearest(primitives,net,a,b,radius,lands=False):
    # Caller supplies board XY. Gerber plots use inverted Y.
    a,b=(tuple([p[0],-p[1]]) for p in (a,b))
    candidates=(p for p in primitives if p.net!=net and (not lands or p.kind!='track'))
    gap,p=min(((distance(a,b,p)-radius,p) for p in candidates),key=lambda item:item[0])
    return dict(gap_um=round(gap*1000,6),foreign_net=p.net,kind=p.kind,vertices_gerber_mm=p.vertices)
