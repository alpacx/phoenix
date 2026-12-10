"""Measure the continuous vertical copper gap on the two Gerber X2 nets."""
import hashlib
import json
import math
import zipfile
from measure_cam import (ROOT, R, SPAN, TEST, CS, CLK, canonical, layer, slice_stroke, plane_clearance)
from plots import drawing, segment_gap

def minimum(f, lo, hi):
    # For one pair of convex capsules, lower(clock)-upper(CS) is convex
    # on their common X projection. Include both ends and any flat minimum.
    left,right=lo,hi
    for _ in range(90):
        x=left+(right-left)/3
        y=right-(right-left)/3
        if f(x)<=f(y):
            right=y
        else:
            left=x
    return min((f(x),x) for x in (lo,(left+right)/2,hi))

def crossing(f, outside, inside, limit):
    for _ in range(60):
        mid=(outside+inside)/2
        if f(mid)<=limit:
            inside=mid
        else:
            outside=mid
    return inside

def measure(strokes, interval, limit):
    near=[]
    lowest=math.inf
    for clock in strokes[CLK]:
        for cs in strokes[CS]:
            lo=max(interval[0],*(min(a[0],b[0])-R for a,b in (clock,cs)))
            hi=min(interval[1],*(max(a[0],b[0])+R for a,b in (clock,cs)))
            if hi<lo:
                continue
            def gap(x):
                return min(slice_stroke(*clock,x))-max(slice_stroke(*cs,x))
            value,x=minimum(gap,lo,hi)
            lowest=min(lowest,value)
            if value<=limit:
                left=lo if gap(lo)<=limit else crossing(gap,lo,x,limit)
                right=hi if gap(hi)<=limit else crossing(gap,hi,x,limit)
                near.append((left,right))
    union=[]
    for lo,hi in sorted(near):
        if union and lo<=union[-1][1]+1e-12:
            union[-1][1]=max(union[-1][1],hi)
        else:
            union.append([lo,hi])
    return lowest,union

def read_strokes(stage):
    strokes={CS:[],CLK:[]}
    for net,op,ap,a,b in drawing(layer(stage,"In3_Cu")):
        if net not in strokes or max(a[0],b[0])+R<SPAN[0] or min(a[0],b[0])-R>SPAN[1]:
            continue
        assert op=="1" and ap==("C",[2*R])
        strokes[net].append(((a[0],-a[1]),(b[0],-b[1])))
    return strokes

def geometry(stage):
    strokes=read_strokes(stage)
    lowest,near=measure(strokes,SPAN,.205)
    central,_=measure(strokes,TEST,.530)
    route=[s for s in strokes[CLK] if all(SPAN[0]<=x<=SPAN[1] for x,y in s)]
    length=sum(math.dist(*s) for s in route)
    min_distance=min(segment_gap(s,t) for s in route for t in strokes[CS])-2*R
    margin=plane_clearance(stage,route)
    # The inherited Gerber-region reader clips to x61..68.85, y-0.54..1.80.
    # Prove a discarded edge cannot be closer than the reported distance.
    for s in route:
        for x,y in s:
            assert margin+R<min(x-61,68.85-x,y+.54,1.8-y)
    return dict(local_clock_strokes_mm=sorted(route),local_clock_length_mm=length,central_gap_mm=central,
        vertical_gap_min_mm=lowest,euclidean_clearance_mm=min_distance,near_intervals_mm=near,
        near_length_mm=sum(hi-lo for lo,hi in near),in4_margin_mm=margin)

def main():
    report={}
    hashes={}
    with zipfile.ZipFile(ROOT/"cam.zip","w") as archive:
        for stage in ("base","candidate"):
            report[stage]=geometry(stage)
            directory=ROOT/stage
            files=sorted((directory/"gerber").glob("*.gbr"))+sorted((directory/"drill").glob("*.drl"))
            assert len(files)==8
            hashes[stage]={}
            for p in files:
                content=canonical(p)
                hashes[stage][p.name]=hashlib.sha256(content).hexdigest()
                archive.writestr(zipfile.ZipInfo(stage+"/"+p.name),content,compress_type=zipfile.ZIP_DEFLATED)
    a,b=report["base"],report["candidate"]
    assert sorted(n for n,v in hashes["base"].items() if v!=hashes["candidate"][n])==["phy-joint-In3_Cu.gbr"]
    assert sorted(read_strokes("base")[CS])==sorted(read_strokes("candidate")[CS])
    delta=b["local_clock_length_mm"]-a["local_clock_length_mm"]
    assert abs(a["near_length_mm"]-.531225)<1e-6 and abs(a["central_gap_mm"]-.535938)<1e-6
    assert b["central_gap_mm"]>=.530 and b["near_length_mm"]<=.520 and 0<delta<=.012
    assert b["euclidean_clearance_mm"]>=.200-1e-12 and b["vertical_gap_min_mm"]>=.200-1e-12
    (ROOT/"cam.json").write_text(json.dumps(dict(stages=report,added_clock_length_mm=delta,
        canonical_hashes=hashes),indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
