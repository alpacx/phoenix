"""Measure symmetric differences in the plotted ground outside the delegated rectangle."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys
from plane_export import edges

def measure(old,new):
    delta=edges(new)
    delta.subtract(edges(old))
    x0,y0,x1,y1=33700000,11550000,36250000,17100000
    segments=[]
    breaks={y0,y1}
    for ((x,y),(xx,yy)),weight in delta.items():
        if not weight or y==yy:
            continue
        slope=Fraction(xx-x,yy-y)
        bias=x-slope*y
        lo,hi=sorted((y,yy))
        segments.append((lo,hi,slope,bias,weight if yy>y else -weight))
        breaks.update([lo,hi])
        if slope:
            breaks.update(z for z in [(x0-bias)/slope,(x1-bias)/slope] if lo<z<hi)
    for (lo,hi,s,b,_),(lo2,hi2,s2,b2,_) in combinations(segments,2):
        if s!=s2:
            z=(b2-b)/(s-s2)
            if max(lo,lo2)<z<min(hi,hi2):
                breaks.add(z)
    def events(y):
        hits=Counter()
        for lo,hi,s,b,w in segments:
            if lo<=y<hi:
                hits[s*y+b]+=w
        return sorted(hits.items())
    # The new drill has removed GND at its centre. Derive sign from that point.
    cut=sum(w for x,w in events(12750000) if x<=35500000)
    assert abs(cut)==1
    total=Counter()
    outside=Counter()
    levels=sorted(breaks)
    for low,high in zip(levels,levels[1:]):
        y=Fraction(low+high,2)
        winding=0
        for x,w in events(y):
            if winding:
                assert abs(winding)==1
                width=x-prev
                total[winding]+=width*(high-low)
                if y0<y<y1:
                    width-=max(0,min(x,x1)-max(prev,x0))
                outside[winding]+=width*(high-low)
            winding+=w
            prev=x
        assert winding==0
    return dict(lost_mm2=float(total[cut]/10**12),gained_mm2=float(total[-cut]/10**12),
                outside_loss_um2=float(outside[cut]/10**6),outside_gain_um2=float(outside[-cut]/10**6))

if __name__=='__main__':
    root=Path(sys.argv[1])
    for name,parent in [('d0','.'),('usb','prior')]:
        result={}
        for layer in ('In1','In4'):
            path=Path('gerber')/f'phy-joint-{layer}_Cu.gbr'
            result[layer]=measure(root/parent/path,root/name/path)
        (root/name/'refill-bounds.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
