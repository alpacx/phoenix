"""Integrate copper lost inside the straight 0.2 mm CC_OUT1_N strip from two X2 plots."""
from collections import Counter
from fractions import Fraction as Q
import json
from pathlib import Path
import re
import sys

# The witness strip lies within both straight tracks. Integers are nanometres.
LEFT, RIGHT = 15100000, 15300000
LOW, HIGH = 18000000, 18800000

def edges(path):
    region=False
    changes=Counter()
    for line in path.read_text().splitlines():
        if line.startswith('%TO.N,'):
            net=line[6:-2]
        elif line=='G36*':
            assert net=='GND'
            region=True
        elif line=='G37*':
            region=False
        elif region and line.startswith('X'):
            x,y,op=map(int,re.fullmatch(r'X(-?\d+)Y(-?\d+)D0(\d)\*',line).groups())
            at=(x,-y)
            if op==1 and at!=last:
                changes[tuple(sorted((at,last)))]+=1 if at<last else -1
            last=at
    # Cancel duplicated outward/return plot seams, then use an even/odd cut.
    rows=[]
    for ((x0,y0),(x1,y1)),n in changes.items():
        if not n or y0==y1 or max(y0,y1)<=LOW or min(y0,y1)>=HIGH:
            continue
        assert abs(n)==1
        slope=Q(x1-x0,y1-y0)
        rows.append((min(y0,y1),max(y0,y1),slope,x0-y0*slope))
    return rows

def sections(rows,y):
    # A vertex on an unrelated boundary may coincide with a sample height.
    xs=sorted(m*y+b for lo,hi,m,b in rows if lo<=y<hi)
    assert len(xs)%2==0
    return [(max(a,LEFT),min(b,RIGHT)) for a,b in zip(xs[::2],xs[1::2]) if b>LEFT and a<RIGHT]

def length_lost(old,new,y):
    a,b=sections(old,y),sections(new,y)
    shared=sum(max(0,min(right,r)-max(left,l)) for left,right in a for l,r in b)
    return sum(right-left for left,right in a)-shared

def area(old,new):
    events={Q(LOW),Q(HIGH)}
    local=[]
    for lo,hi,m,b in old+new:
        l,h=max(LOW,lo),min(HIGH,hi)
        x1,x2=m*l+b,m*h+b
        if max(x1,x2)<LEFT or min(x1,x2)>RIGHT:
            continue
        local.append((l,h,m,b))
        events.update([l,h])
        if m:
            for x in (LEFT,RIGHT):
                y=(x-b)/m
                if l<y<h:
                    events.add(y)
    for i,(l,h,m,b) in enumerate(local):
        for l2,h2,m2,b2 in local[i+1:]:
            if m!=m2:
                y=(b2-b)/(m-m2)
                if max(l,l2)<y<min(h,h2):
                    events.add(y)
    levels=sorted(map(Q,events))
    # Between vertices, strip-edge hits and contour intersections the length
    # is linear, so its midpoint value integrates the entire slab exactly.
    return sum((b-a)*length_lost(old,new,(a+b)/2) for a,b in zip(levels,levels[1:]))/1000000

def main(root):
    results={}
    for layer in ('In1','In4'):
        name=f'phy-joint-{layer}_Cu.gbr'
        a,b=(edges(root/folder/name) for folder in ('control-gerber','launch/gerber'))
        lost=area(a,b)
        assert lost>0
        results[layer]=dict(strip_bounds_mm=[15.1,18,15.3,18.8],lost_area_um2=float(lost),
                            exact_area_um2=str(lost),net='CC_OUT1_N')
    print(json.dumps(results,sort_keys=True,indent=2))

if __name__=='__main__':
    main(Path(sys.argv[1]))
