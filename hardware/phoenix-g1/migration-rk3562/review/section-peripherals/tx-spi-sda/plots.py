"""Measure the positive X2 strokes, flashes, routed profile and plated tools separately."""
from collections import Counter
import json
import math
from pathlib import Path
import re
import zipfile
import gerber_geometry as g

ROOT=Path(__file__).parent
CS,CLK="EXP_SPI_CS0_N","EXP_SPI_CLK"
SITES={"EXP_UART_TX":(68.5,-.495),"EXP_I2C_SDA":(67.855,-1.905)}

def drawing(path):
    apertures={}
    net=None
    region=False
    for line in path.read_text().splitlines():
        if line.startswith("%TO.N,"):
            net=line[6:-2]
        elif line in ("%TD*%","%TD.N*%"):
            net=None
        elif m:=re.fullmatch(r"%ADD(\d+)(\w+),([^*]+)\*%",line):
            apertures[m[1]]=(m[2],list(map(float,m[3].split("X"))))
        elif m:=re.fullmatch(r"D(\d+)\*",line):
            ap=apertures[m[1]]
        elif line in ("G36*","G37*"):
            region=line=="G36*"
        elif m:=re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])\*",line):
            pt=(int(m[1])/1e6,int(m[2])/1e6)
            if not region and m[3] in ("1","3"):
                yield net,m[3],ap,pt if m[3]=="3" else prev,pt
            prev=pt

def drill(stage):
    raw=(ROOT/stage/"drill/phy-joint.drl").read_text()
    assert "METRIC\n" in raw
    via_tools=set(re.findall(r"ViaDrill\n(T\d+)C0\.200\n",raw))
    commands=[s for s in raw.splitlines() if not s.startswith(";")]
    hits=Counter()
    for s in commands:
        if re.fullmatch(r"T\d+",s):
            tool=s
        if s.startswith("X") and tool in via_tools:
            hits[s]+=1
    return commands,hits

def distance(p,a,b):
    g.POINT=p
    return g.segment_distance(a,b)

def land_gap(path,net,center):
    g.POINT=center
    near=math.inf
    unknown=math.inf
    for n,op,ap,a,b in drawing(path):
        if op!="3" or n==net:
            continue
        d=g.flashes(*ap,a)
        if isinstance(d,tuple):
            unknown=min(unknown,d[1])
        else:
            near=min(near,d)
    assert unknown>near
    return round((near-.1)*1000,3)

def segment_gap(left,right):
    a,b=left
    c,d=right
    def side(p,q,r):
        return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    if side(a,b,c)*side(a,b,d)<0 and side(c,d,a)*side(c,d,b)<0:
        return 0
    return min(distance(p,*s) for p,s in [(a,right),(b,right),(c,left),(d,left)])

def main():
    directory=ROOT/"coupon/gerber"
    info={}
    for net,pt in SITES.items():
        by_layer={}
        for layer in g.LAYERS:
            path=directory/f"phy-joint-{layer}_Cu.gbr"
            g.POINT,g.RAIL=pt,net
            r=g.scan(path,.450,.100)
            r["nearest_foreign_land_to_hole_um"]=land_gap(path,net,pt)
            assert r["nearest_foreign_land_to_hole_um"]>=250
            by_layer[layer]=r
        info[net]=by_layer
    copper=list(drawing(directory/"phy-joint-In3_Cu.gbr"))
    strokes={n:[(a,b) for net,op,ap,a,b in copper if net==n and op=="1" and ap==("C",[.2])]
             for n in (CS,CLK)}
    ring_gaps=[min(distance(p,a,b) for a,b in strokes[n])-.325 for p,n in zip(SITES.values(),(CS,CLK))]
    # A changed local stroke against every opposite stroke. Include the horizontal overlap at entry.
    local={n:[s for s in ss if min(p[0] for p in s)<=69.4 and max(p[0] for p in s)>=67.74
              and all(-1.5<=y<=-.8 for x,y in s)] for n,ss in strokes.items()}
    spi=min(segment_gap(s,t) for n,m in [(CS,CLK),(CLK,CS)] for s in local[n] for t in strokes[m])-.2
    distance_edge=min(distance(SITES["EXP_UART_TX"],a,b) for _,op,_,a,b in drawing(directory/"phy-joint-Edge_Cuts.gbr") if op=="1")-.225
    gaps=[round(n*1000,3) for n in [*ring_gaps,spi,distance_edge]]
    assert min(gaps[:3])>=200 and gaps[3]>=250
    old,new="X68.075Y-1.795","X67.855Y-1.905"
    tx="X68.5Y-0.495"
    for first,second,remove,add in (("base","pose",old,new),("pose","coupon",None,tx)):
        before,bhits=drill(first)
        after,ahits=drill(second)
        assert ahits-bhits==Counter([add]) and bhits-ahits==Counter([remove] if remove else [])
        assert [s for s in before if s!=remove]==[s for s in after if s!=add]
    data=dict(coupon_layers=info,gaps_um=dict(zip(("tx_cs0","sda_clock","cs0_clock","tx_profile"),gaps)),
              plated_200um_via_changes=dict(moved=[old,new],added=tx),other_drills_identical=True)
    (ROOT/"cam-tx.json").write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    with zipfile.ZipFile(ROOT/"cam-tx.zip","w") as archive:
        for stage in ("base","pose","coupon"):
            for path in sorted([*(ROOT/stage/"gerber").glob("*.gbr"),ROOT/stage/"drill/phy-joint.drl"]):
                lines=[s for s in path.read_text().splitlines() if not s.startswith(("%TF.CreationDate,","; #@! TF.CreationDate,"))]
                content="\n".join(re.sub(r" date \d{4}-\d\d-\d\d[ T][0-9:]+","",s) for s in lines)+"\n"
                archive.writestr(zipfile.ZipInfo(stage+"/"+path.name),content,compress_type=zipfile.ZIP_DEFLATED)
if __name__=="__main__":
    main()
