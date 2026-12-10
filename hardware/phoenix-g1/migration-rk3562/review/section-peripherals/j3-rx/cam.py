"""Measure the six positive X2 plots, and test the plane at a point under GPIO0."""
import json
import math
import re
from pathlib import Path
import gerber_geometry as g

ROOT=Path(__file__).resolve().parent
CENTER=(68.5,-2.835)
PATH=[(65.35,-3.3),(67.2,-3.3),(67.6,-3.5),(68.1,-3.795),(68.5,-3.795),
      (68.975,-3.695),(69.6,-3.3),(70.75,-3.3)]
def drill(stage):
    return [s for s in (ROOT/stage/"drill/phy-joint.drl").read_text().splitlines() if not s.startswith(";")]
def plot(stage,layer):
    return ROOT/stage/"gerber"/f"phy-joint-{layer}_Cu.gbr"
def segments(path):
    ap={}
    active=net=prev=None
    region=False
    for s in path.read_text().splitlines():
        if s.startswith("%ADD"):
            m=re.fullmatch(r"%ADD(\d+)C,([.\d]+)\*%",s)
            if m:
                ap[m[1]]=float(m[2])
        elif s.startswith("%TO.N,"):
            net=s[6:-2]
        elif s in ("%TD*%","%TD.N*%"):
            net=None
        elif re.fullmatch(r"D\d+\*",s):
            active=ap.get(s[1:-1])
        elif s in ("G36*","G37*"):
            region=s=="G36*"
        elif s.startswith(("X","Y")):
            x,y,op=re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])\*",s).groups()
            pt=(int(x)/1e6,int(y)/1e6)
            if not region and active and op in "13":
                yield net,active,prev if op=="1" else pt,pt,op
            prev=pt
def covers(path,p):
    regions=re.findall(r"G36\*(.*?)G37\*",path.read_text(),re.S)
    assert len(regions)==1
    parity=False
    for x,y,d in re.findall(r"X(-?\d+)Y(-?\d+)D0([12])\*",regions[0]):
        pt=(int(x)/1e6,int(y)/1e6)
        if d=="1" and (prev[1]>p[1])!=(pt[1]>p[1]):
            cross=prev[0]+(pt[0]-prev[0])*(p[1]-prev[1])/(pt[1]-prev[1])
            parity ^= cross>p[0]
        prev=pt
    return parity

new=drill("rx")
hit="X68.5Y-2.835"
assert new.count(hit)==1
i=new.index(hit)
tool=next(s for s in reversed(new[:i]) if re.fullmatch(r"T\d+",s))
assert tool+"C0.200" in new and "METRIC" in new
assert new[:i]+new[i+1:]==drill("parent")
g.POINT=CENTER
g.RAIL="EXP_UART_RX"
by_layer={l:g.scan(plot("rx",l),.45,.1) for l in g.LAYERS}
rows=list(segments(plot("rx","In3")))
old=list(segments(plot("parent","In3")))
assert ("+5V_ADDON",1.,PATH[-1],PATH[0],"1") in old
assert all(("+5V_ADDON",1.,a,b,"1") in rows for a,b in zip(PATH,PATH[1:]))
length=sum(math.dist(a,b) for a,b in zip(PATH,PATH[1:]))
assert length-5.4<=.26
g.POINT=(68.9,-4.75)
assert ("EXP_GPIO1",.6,g.POINT,g.POINT,"3") in rows
gpio1=(min(g.segment_distance(a,b) for a,b in zip(PATH,PATH[1:]))-.5-.3)*1000
gaps=[by_layer["In3"]["by_feature"]["track"]["land_to_copper_um"],gpio1,
      by_layer["In2"]["by_feature"]["track"]["land_to_copper_um"]]
assert by_layer["In3"]["by_feature"]["track"]["net"]=="+5V_ADDON"
assert by_layer["In2"]["by_feature"]["track"]["net"]=="EXP_GPIO0"
assert min(gaps)>=200
assert all(r["foreign_min"]["hole_to_copper_um"]>=250 for r in by_layer.values())
g.POINT=(68.48,-2.325)
gpio0=("EXP_GPIO0",.2,(68.4,-2.3),(68.45,-2.25),"1")
assert gpio0 in list(segments(plot("rx","In2")))
assert g.segment_distance(*gpio0[2:4])<gpio0[1]/2
assert covers(plot("parent","In1"),g.POINT) and not covers(plot("rx","In1"),g.POINT)
distance=math.dist(CENTER,g.POINT)
assert distance>.50
result=dict(layers=by_layer,only_new_excellon_hit=hit,drill_mm=.2,rail_width_mm=1.0,
    rail_length_mm=round(length,6),added_rail_length_mm=round(length-5.4,6),
    rx_rail_gpio1_rail_rx_gpio0_um=[round(v,3) for v in gaps],
    witness=dict(layer="In2.Cu over In1.Cu",net="EXP_GPIO0",xy_mm=[g.POINT[0],-g.POINT[1]],
                 center_distance_mm=round(distance,6),parent_gnd=True,rx_gnd=False))
(ROOT/"cam.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
