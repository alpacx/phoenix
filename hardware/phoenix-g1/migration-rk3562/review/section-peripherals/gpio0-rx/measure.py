"""Measure the new polyline, via crowns and foreign copper from plotted CAM primitives."""
import json
import math
import re
import zipfile
from pathlib import Path
import gerber_geometry as g

ROOT=Path(__file__).resolve().parent
RX="EXP_UART_RX"
GPIO="EXP_GPIO0"
CENTER=(68.500,-2.835)
SDA=(68.075,-1.795)
POSE=[(68.200,-2.350),(68.410,-2.217),(68.465,-2.170),(68.520,-2.170),(68.550,-2.200)]

def file(stage,l):
    return ROOT/stage/"gerber"/f"phy-joint-{l}_Cu.gbr"

def circular(path):
    circles={}
    net=width=previous=None
    region=False
    for cmd in path.read_text().splitlines():
        if m:=re.fullmatch(r"%ADD(\d+)C,([.\d]+)\*%",cmd):
            circles[m[1]]=float(m[2])
        elif cmd.startswith("%TO.N,"):
            net=cmd[6:-2]
        elif cmd in ("%TD*%","%TD.N*%"):
            net=None
        elif m:=re.fullmatch(r"D(\d+)\*",cmd):
            width=circles.get(m[1])
        elif cmd in ("G36*","G37*"):
            region=cmd=="G36*"
        elif m:=re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])\*",cmd):
            pos=(int(m[1])/1e6,int(m[2])/1e6)
            if not region and width and m[3]!="2":
                yield net,width,previous if m[3]=="1" else pos,pos,m[3]
            previous=pos

def drill(stage):
    return [s for s in (ROOT/stage/"drill/phy-joint.drl").read_text().splitlines() if not s.startswith(";")]

def main():
    new=drill("coupon")
    hit="X68.5Y-2.835"
    assert new.count(hit)==1
    i=new.index(hit)
    tool=next(t for t in reversed(new[:i]) if re.fullmatch(r"T\d+",t))
    assert tool+"C0.200" in new and "METRIC" in new and new[:i]+new[i+1:]==drill("gpio")
    assert re.search(r"; #@! TA.AperFunction,Plated,PTH,ViaDrill\n"+tool+r"C0\.200\n",
                     (ROOT/"coupon/drill/phy-joint.drl").read_text())
    g.POINT=CENTER
    g.RAIL=RX
    layers={l:g.scan(file("coupon",l),.45,.1) for l in g.LAYERS}
    for l,row in layers.items():
        minimum=row["foreign_min"]
        # Even the strict general clearance is met, including the connector layer.
        assert minimum["land_to_copper_um"]>=200
        assert minimum["hole_to_copper_um"]>=250
    lands=[item["hole_to_copper_um"] for r in layers.values() for kind,item in r["by_feature"].items()
           if kind in ("via_land","component_pad")]
    nearest=min(lands)
    # A distant macro can hide a component category on an inner layer.
    # Prove every flash (including a circumscribing bound for macros) clears the claimed land minimum.
    for l in g.LAYERS:
        cmds=file("coupon",l).read_text().splitlines()
        apertures={}
        for cmd in cmds:
            if m:=re.fullmatch(r"%ADD(\d+)(\w+),([^*]+)\*%",cmd):
                apertures[m[1]]=(m[2],list(map(float,m[3].split("X"))))
            elif m:=re.fullmatch(r"D(\d+)\*",cmd):
                aperture=apertures[m[1]]
            elif m:=re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*",cmd):
                at=(int(m[1])/1e6,int(m[2])/1e6)
                if at==CENTER:
                    continue
                v=g.flashes(*aperture,at)
                dist=v[1] if isinstance(v,tuple) else v
                assert (dist-.1)*1000>=nearest-.001
    segments=list(zip(POSE,POSE[1:]))
    for s in ("gpio","coupon"):
        data=set(circular(file(s,"In2")))
        for a,b in segments:
            assert (GPIO,.2,a,b,"1") in data
        assert ("EXP_I2C_SDA",.45,SDA,SDA,"3") in data
        assert ((RX,.45,CENTER,CENTER,"3") in data)==(s=="coupon")
    assert (RX,.2,(68.5,-3.855),CENTER,"1") in set(circular(file("coupon","F")))
    gaps={}
    for n,center in [("SDA",SDA),("RX",CENTER)]:
        g.POINT=center
        vals=[(g.segment_distance(a,b)-.225-.1)*1000 for a,b in segments]
        gaps[n]=dict(minimum_um=round(min(vals),3),per_segment_um=[round(x,3) for x in vals])
        assert min(vals)>=200
    output=dict(new_plated_drill_mm=.2,center_mm=[68.5,2.835],other_drills_identical=True,
        layers=layers,closest_foreign_land_to_drill_um=nearest,new_gpio_to_crowns=gaps,
        new_gpio_length_mm=round(sum(math.dist(a,b) for a,b in segments),6))
    (ROOT/"cam-gpio.json").write_text(json.dumps(output,indent=2,sort_keys=True)+"\n")

def archive():
    # Keep aperture attributes and plating. Strip only exporter wall-clock metadata.
    with zipfile.ZipFile(ROOT/"cam-plots.zip","w") as archive:
        for stage in ("gpio","coupon"):
            paths=[file(stage,l) for l in g.LAYERS]+[ROOT/stage/"drill/phy-joint.drl"]
            for path in paths:
                lines=[line for line in path.read_text().splitlines() if not
                       line.startswith(("%TF.CreationDate,","; #@! TF.CreationDate,"))]
                text="\n".join(re.sub(r" date \d{4}-\d\d-\d\d[ T][0-9:]+", "", line)
                               for line in lines)+"\n"
                entry=zipfile.ZipInfo(stage+"/"+path.name)
                archive.writestr(entry,text,compress_type=zipfile.ZIP_DEFLATED)

if __name__=="__main__":
    main()
    archive()
