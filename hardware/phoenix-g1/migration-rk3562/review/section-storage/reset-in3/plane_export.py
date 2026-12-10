"""Integrate signed X2 region differences outside the window on the 1 nm Gerber grid."""
from collections import Counter
from fractions import Fraction
import itertools
import json
from pathlib import Path
import re
import sys

def edges(path):
    counts=Counter()
    ring=None
    for line in path.read_text().splitlines():
        if line=='G36*':
            ring=[]
        elif line=='G37*':
            assert ring[0]==ring[-1]
            ring=None
        elif ring is not None and line.startswith('X'):
            x,y,op=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([12])\*',line).groups()
            pt=(int(x),-int(y))
            if op=='2':
                assert not ring or ring[0]==ring[-1]
                ring=[]
            elif ring and pt!=ring[-1]:
                a,b=ring[-1],pt
                counts[tuple(sorted((a,b)))]+=1 if a<b else -1
            ring.append(pt)
    assert ring is None
    return counts

def integrate(before,after):
    # Horizontal slices have piecewise linear widths. Include all y crossings
    # of non-identical edges and window sides so midpoint integration is exact.
    delta=edges(after)
    delta.subtract(edges(before))
    x0,x1,y0,y1=36400000,39450000,6400000,7900000
    levels={y0,y1}
    lines=[]
    for ((x,y),(xx,yy)),n in delta.items():
        if n==0 or yy==y:
            continue
        lo,hi=sorted((y,yy))
        m=Fraction(xx-x,yy-y)
        c=x-m*y
        lines.append((lo,hi,m,c,n if yy>y else -n))
        levels.update((lo,hi))
        if m:
            levels.update(t for t in ((x0-c)/m,(x1-c)/m) if lo<t<hi)
    for (lo,hi,m,c,_),(l,h,s,b,_) in itertools.combinations(lines,2):
        if m!=s and max(lo,l)<min(hi,h):
            t=(b-c)/(m-s)
            if max(lo,l)<t<min(hi,h):
                levels.add(t)
    total={-1:0,1:0}
    outside={-1:0,1:0}
    levels=sorted(levels)
    for low,high in zip(levels,levels[1:]):
        y=Fraction(low+high,2)
        events=Counter()
        for lo,hi,m,c,sign in lines:
            if lo<y<hi:
                events[m*y+c]+=sign
        prior=None
        winding=0
        for x,add in sorted(events.items()):
            if winding:
                assert abs(winding)==1
                width=x-prior
                total[winding]+=width*(high-low)
                if y0<y<y1:
                    width-=max(0,min(x,x1)-max(prior,x0))
                outside[winding]+=width*(high-low)
            prior=x
            winding+=add
        assert winding==0
    # The new drill removes >0.5 mm2 of GND. Determine the contour convention
    # from that known cut rather than assuming a winding after the y-axis flip.
    cut=max(total,key=total.get)
    assert total[cut]>500000000000 and total[-cut]<1000000
    return dict(lost_mm2=float(total[cut]/10**12),gained_mm2=float(total[-cut]/10**12),
                lost_outside_um2=float(outside[cut]/10**6),gained_outside_um2=float(outside[-cut]/10**6))
if __name__=='__main__':
    root=Path(sys.argv[1])
    # Headers include the creation timestamp. All artwork instructions on
    # these five layers must match the adopted parent after the reset reroute.
    def artwork(path):
        return [line for line in path.read_text().splitlines() if not line.startswith((
            '%TF.CreationDate,','G04 Created by KiCad'))]
    unchanged=[]
    for layer in ('F','In1','In2','In4','B'):
        name=f'phy-joint-{layer}_Cu.gbr'
        assert artwork(root/'parent-gerber'/name)==artwork(root/'reset/gerber'/name)
        unchanged.append(layer)
    data={'reset_parent_identical_artwork_layers':unchanged}
    for layer in ('In1','In4'):
        filename=f'phy-joint-{layer}_Cu.gbr'
        data[layer]=integrate(root/'reset/gerber'/filename,root/'m6/gerber'/filename)
    (root/'plane-export.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
