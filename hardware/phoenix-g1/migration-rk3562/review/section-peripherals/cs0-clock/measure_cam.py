"""Measure the plotted copper envelope, including circular caps and oblique strokes."""
from pathlib import Path
import hashlib
import json
import math
import re
import zipfile
from plots import drawing, segment_gap

ROOT = Path(__file__).resolve().parent
CS, CLK = "EXP_SPI_CS0_N", "EXP_SPI_CLK"
SPAN = (62.200, 67.740)
TEST = (62.370, 66.870)
R = .1
STAGES = ("base","candidate","shoulders")

def slice_stroke(a, b, x):
    """Extrema on a vertical slice of a round-aperture sweep."""
    ys = []
    for cx,cy in (a,b):
        if abs(cx-x)<=R+1e-12:
            half = math.sqrt(max(0,R**2-(cx-x)**2))
            ys.extend((cy-half,cy+half))
    dx,dy = b[0]-a[0], b[1]-a[1]
    length = math.hypot(dx,dy)
    for sign in (-1,1):
        nx,ny = -sign*R*dy/length, sign*R*dx/length
        if dx:
            t = (x-a[0]-nx)/dx
            if 0<=t<=1:
                ys.append(a[1]+ny+t*dy)
    return ys

def projection(stroke, threshold):
    """Projection on X of the part of a capsule above a specified board Y."""
    a,b = stroke
    xs = slice_stroke(a[::-1],b[::-1],threshold)
    for x,y in stroke:
        if y>=threshold:
            xs.extend((x-R,x+R))
    return (min(xs),max(xs)) if xs else None

def intervals(strokes, threshold):
    spans = []
    for s in strokes:
        region = projection(s,threshold)
        if region and region[1]>=SPAN[0] and region[0]<=SPAN[1]:
            spans.append((max(region[0],SPAN[0]),min(region[1],SPAN[1])))
    result = []
    for lo,hi in sorted(spans):
        if result and lo<=result[-1][1]:
            result[-1][1]=max(result[-1][1],hi)
        else:
            result.append([lo,hi])
    return result

def max_y(stroke, slab):
    ys = [y for x in slab for y in slice_stroke(*stroke,x)]
    ys.extend(y+R for x,y in stroke if slab[0]<=x<=slab[1])
    return max(ys,default=-math.inf)

def layer(stage,name):
    return ROOT/stage/"gerber"/("phy-joint-"+name+".gbr")

def plane_clearance(stage, route):
    """Distance from CS0 copper to the boundary of the plotted GND region."""
    from collections import Counter
    raw = layer(stage,"In4_Cu").read_text()
    assert raw.count("G36*")==raw.count("G37*")==1 and "%LPC" not in raw
    assert "%TO.N,GND*%\nG36*" in raw
    region = raw.split("G36*")[1].split("G37*")[0]
    assert not re.search(r"^G0[23]",region,re.M)
    edges = Counter()
    start = end = None
    for line in region.splitlines():
        if line.startswith(("X","Y")):
            m=re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([12])\*",line)
            at=(int(m[1])/1e6,-int(m[2])/1e6)
            if m[3]=="2":
                assert start==end
                start=at
            elif end!=at:
                edges[tuple(sorted((end,at)))]+=1 if end<at else -1
            end=at
    assert start==end
    boundary=[edge for edge,n in edges.items() if n]
    # One point inside + no crossing bounds the full connected buffered route.
    x,y=route[0][0]
    inside=sum((a[1]>y)!=(b[1]>y) and x<a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
               for a,b in boundary)%2
    assert inside
    # The route lies at x62..67.85, y0.46..0.8. Discard edges at least 1 mm away.
    local=[(a,b) for a,b in boundary if max(a[0],b[0])>=61 and min(a[0],b[0])<=68.85
           and max(a[1],b[1])>=-.54 and min(a[1],b[1])<=1.8]
    nearest=min(segment_gap(s,t) for s in route for t in local)
    assert R<nearest<1
    return nearest-R

def geometry(stage):
    strokes = {CS:[],CLK:[]}
    for net,op,ap,a,b in drawing(layer(stage,"In3_Cu")):
        if net not in strokes:
            continue
        a,b = (a[0],-a[1]),(b[0],-b[1])
        if min(a[0],b[0])>67.95 or max(a[0],b[0])<61.9 or min(a[1],b[1])>2:
            continue
        assert op=="1" and ap==("C",[2*R])
        strokes[net].append((a,b))
    clock = ((SPAN[0],1.2),(SPAN[1],1.2))
    assert clock in strokes[CLK] and all(min(a[1],b[1])>=1.2 for a,b in strokes[CLK])
    route = [s for s in strokes[CS] if all(62<=x<=67.85 for x,y in s)]
    assert route
    clock_edge = clock[0][1]-R
    near = intervals(strokes[CS],clock_edge-.205)
    below = intervals(strokes[CS],clock_edge-.530)
    min_gap = clock_edge-max(max_y(s,TEST) for s in strokes[CS])
    profile = [((a[0],-a[1]),(b[0],-b[1])) for _,op,_,a,b in drawing(layer(stage,"Edge_Cuts")) if op=="1"]
    edge = min(segment_gap(s,t) for s in route for t in profile)-R
    minimum = min(segment_gap(s,t) for s in route for t in strokes[CLK])-2*R
    # Compare isolated horizontal sweeps as a distinct measurement from the envelope.
    flat = max((s for s in route if s[0][1]==s[1][1]),key=lambda s:math.dist(*s))
    flat_gap = clock_edge-flat[0][1]-R
    residual = sum(hi-lo for lo,hi in near)
    return dict(path_mm=sorted(route),local_length_mm=sum(math.dist(*s) for s in route),
        parallel_only_gap_mm=flat_gap,parallel_span_mm=[max(SPAN[0],min(p[0] for p in flat)),
        min(SPAN[1],max(p[0] for p in flat))],whole_envelope_gap_min_in_test_mm=min_gap,
        projection_at_most_530um_mm=below,projection_at_most_205um_mm=near,
        projected_length_at_most_205um_mm=residual,edge_clearance_mm=edge,local_cs_clk_min_gap_mm=minimum,
        in4_gnd_margin_from_full_width_mm=plane_clearance(stage,route),
        central_gate_pass=min_gap>=.530-1e-12,near_length_gate_pass=residual<=.520+1e-12)

def canonical(path):
    # Only creation times may vary. Preserve all Excellon tool definitions/attributes/commands.
    raw=path.read_text()
    raw=re.sub(r'^((?:%|; #@! )TF.CreationDate,)[^*\n]+',r'\g<1>2000-01-01T00:00:00+00:00',raw,flags=re.M)
    return re.sub(r' date \d{4}-\d\d-\d\d[ T][0-9:]+',' date 2000-01-01 00:00:00',raw).encode()

def main():
    report = {s:geometry(s) for s in STAGES}
    hashes = {}
    with zipfile.ZipFile(ROOT/"cam.zip","w") as archive:
        for stage in STAGES:
            files = sorted((ROOT/stage/"gerber").glob("*.gbr"))+list((ROOT/stage/"drill").glob("*.drl"))
            assert len(files)==8
            hashes[stage]={}
            for p in files:
                content=canonical(p)
                hashes[stage][p.name]=hashlib.sha256(content).hexdigest()
                info=zipfile.ZipInfo(stage+"/"+p.name)
                archive.writestr(info,content,compress_type=zipfile.ZIP_DEFLATED)
            changed = [n for n,h in hashes[stage].items() if h!=hashes["base"][n]]
            assert changed==([] if stage=="base" else ["phy-joint-In3_Cu.gbr"])
            stats=report[stage]
            stats["added_length_mm"]=stats["local_length_mm"]-report["base"]["local_length_mm"]
            assert stats["edge_clearance_mm"]>=.35-1e-12 and stats["added_length_mm"]<=.285
            assert stats["local_cs_clk_min_gap_mm"]>=.2-1e-12
    assert not report["candidate"]["central_gate_pass"] and report["shoulders"]["central_gate_pass"]
    # Any path through the last mandatory vertex carries a full radius-R disk.
    tail_left=67.24-math.sqrt(R**2-(1.2-R-.205-.8)**2)
    unavoidable=SPAN[1]-tail_left
    for s in STAGES[1:]:
        assert abs(report[s]["projected_length_at_most_205um_mm"]-unavoidable)<1e-9
        assert not report[s]["near_length_gate_pass"]
    (ROOT/"cam.json").write_text(json.dumps(dict(stages=report,canonical_sha256=hashes,
        unavoidable_fixed_tail_near_mm=unavoidable),sort_keys=True,indent=2)+"\n")

if __name__=="__main__":
    main()
