"""Check X2 copper and all plated/nonplated drill commands, including slots."""
import json
import re
import zipfile
from pathlib import Path
import gerber_geometry as g

ROOT = Path(__file__).resolve().parent
CENTER = (68.9,-2.05)
HIT = "X68.9Y-2.05"
def drill(stage,diameter):
    raw=(ROOT/stage/"drill/phy-joint.drl").read_text()
    assert "METRIC\n" in raw
    tools=dict(re.findall(r"; #@! TA.AperFunction,Plated,PTH,ViaDrill\n(T\d+)C(\d\.\d+)\n",raw))
    commands=[s for s in raw.splitlines() if not s.startswith(";")]
    assert commands.count(HIT)==1
    i=commands.index(HIT)
    tool=next(t for t in reversed(commands[:i]) if re.fullmatch(r"T\d+",t))
    assert float(tools[tool])==diameter
    return commands[:i]+commands[i+1:]

def verify_land_bounds(path,minimum):
    # Bound every flash, including rotated apertures suppressed in a per-layer
    # category when a distant macro was measured only by its enclosing circle.
    apertures={}
    net=None
    for line in path.read_text().splitlines():
        if line.startswith("%TO.N,"):
            net=line[6:-2]
        elif line in ("%TD*%","%TD.N*%"):
            net=None
        if m:=re.fullmatch(r"%ADD(\d+)(\w+),([^*]+)\*%",line):
            apertures[m[1]]=(m[2],list(map(float,m[3].split("X"))))
        elif m:=re.fullmatch(r"D(\d+)\*",line):
            aperture=apertures[m[1]]
        elif m:=re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*",line):
            at=(int(m[1])/1e6,int(m[2])/1e6)
            if at!=CENTER and net!=g.RAIL:
                dist=g.flashes(*aperture,at)
                lower=dist[1] if isinstance(dist,tuple) else dist
                assert (lower-.1)*1000 >= minimum-.001

def main():
    assert drill("coupon",.300)==drill("reduced",.200)
    g.POINT=CENTER
    g.RAIL="EXP_GPIO0"
    layers={}
    paths=[ROOT/"reduced"/"gerber"/f"phy-joint-{l}_Cu.gbr" for l in g.LAYERS]
    for layer,path in zip(g.LAYERS,paths):
        r=g.scan(path,.500,.100)
        assert r["ring_nominal_um"]==150 and r["ring_after_25um"]==125
        assert r["foreign_min"]["land_to_copper_um"]>=200
        assert r["foreign_min"]["hole_to_copper_um"]>=250
        layers[layer]=r
    lands=[item["hole_to_copper_um"] for r in layers.values() for kind,item in r["by_feature"].items()
           if kind in ("component_pad","via_land")]
    nearest=min(lands)
    for path in paths:
        verify_land_bounds(path,nearest)
    result=dict(xy_board_mm=[68.9,2.05],plated_tool_before_after_mm=[.3,.2],other_drills_identical=True,
                layers=layers,nearest_foreign_land_to_drill_um=nearest,
                half_drill_oversize_plus_copper_recession_budget_um=25)
    (ROOT/"cam-pth.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    with zipfile.ZipFile(ROOT/"cam-pth.zip","w") as archive:
        for path in paths+[ROOT/"reduced/drill/phy-joint.drl"]:
            lines=[s for s in path.read_text().splitlines() if not s.startswith(("%TF.CreationDate,","; #@! TF.CreationDate,"))]
            data="\n".join(re.sub(r" date \d{4}-\d\d-\d\d[ T][0-9:]+","",s) for s in lines)+"\n"
            archive.writestr(zipfile.ZipInfo(path.name),data,compress_type=zipfile.ZIP_DEFLATED)

if __name__=="__main__":
    main()
