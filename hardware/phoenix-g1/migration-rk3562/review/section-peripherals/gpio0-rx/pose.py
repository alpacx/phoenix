"""One private native delta, from the reloaded predecessor and logged preimage."""
import sys
import pcbnew as k
from delta import (ROOT, CENTER, RX, board, digest, key, point, save_json,
                   terminal, track, uid, xy)

BASE = "281f02ba855cde6b769732fb06191b5135511cec1d877bea4a308b6079174ac7"
GPIO = "EXP_GPIO0"
OLD = ["b8efc0bb-6a06-4a4c-887d-4a36595b85ef", "b63b66e1-ac71-4c9a-a138-87886f56b508",
       "85b56fad-cd25-4edd-80b7-1f0564daff68", "7c1c8065-0dd2-4496-90cd-30a5e56af49b",
       "8b359a72-676e-4cc5-a767-c39d6fd032dd", "c9a544c8-e233-47e2-b96c-68173317d121"]
ORIGINAL = [(68.200,2.350),(68.250,2.350),(68.300,2.300),(68.400,2.300),
            (68.450,2.250),(68.500,2.250),(68.550,2.200)]
POSE = [ORIGINAL[0],(68.410,2.217),(68.465,2.170),(68.520,2.170),ORIGINAL[-1]]
WINDOW = [(68.09,2.06),(68.66,2.46)]
TAGS = ["gpio0-rx-"+str(i) for i in range(len(POSE)-1)]
GPIO_PADS = ["J3.27","U1.K2","U8101.2","R8103.1"]
SUPPLY = ["C8102.1","U8101.5"]+["J3."+str(i) for i in range(1,9)]
SDA_VIA = "00edbe7f-65b6-4148-9c17-0270f35313bc"
GPIO_VIA = "40b10549-304f-40ad-ad22-2c13ee8bac30"

def snapshot(b, src, stage):
    rect=k.BOX2I(point((66.7,1.3)),point((3.4,3.8)))
    objects={}
    for t in b.GetTracks():
        if rect.Intersects(t.GetBoundingBox()):
            via=isinstance(t,k.PCB_VIA)
            objects[uid(t)]=dict(net=t.GetNetname(),layer=t.GetLayerName(),start=xy(t.GetStart()),
                                 end=xy(t.GetEnd()),width_mm=(t.GetWidth(k.F_Cu) if via else t.GetWidth())/1e6,
                                 drill_mm=t.GetDrillValue()/1e6 if via else None)
    pads={}
    for p in b.GetPads():
        label=p.GetParentFootprint().GetReference()+"."+p.GetNumber()
        if rect.Intersects(p.GetBoundingBox()) or label in GPIO_PADS+SUPPLY+["J3.26","U1.Y25","U1.Y26","J3.25"]:
            pads[uid(p)]=dict(label=label,net=p.GetNetname(),center=xy(p.GetPosition()))
    save_json(ROOT/stage/"before.json",dict(source_sha256=digest(src),tracks=objects,pads=pads))

def change(stage):
    assert digest(board("base"))==BASE
    prev={"gap":"base","gpio":"gap","coupon":"gpio","undo":"coupon"}[stage]
    src=board(prev)
    b=k.LoadBoard(str(src))
    ts={uid(t):t for t in b.GetTracks()}
    snapshot(b,src,stage)
    assert ts[SDA_VIA].GetNetname()=="EXP_I2C_SDA" and ts[GPIO_VIA].GetNetname()==GPIO
    if stage=="gap":
        for ident,a,z in zip(OLD,ORIGINAL,ORIGINAL[1:]):
            t=ts[ident]
            assert (t.GetNetname(),t.GetLayer(),t.GetWidth(),t.GetStart(),t.GetEnd())==(GPIO,k.In2_Cu,200000,point(a),point(z))
        for ident in OLD:
            b.Remove(ts[ident])
    elif stage=="gpio":
        assert not set(OLD).intersection(ts)
        for tag,a,z in zip(TAGS,POSE,POSE[1:]):
            track(b,tag,GPIO,k.In2_Cu,.2,a,z)
    elif stage=="coupon":
        p=terminal(b,"J3.26")
        assert uid(p)=="69f12d08-a23c-4ed4-bfaf-49ba8627948f" and p.GetNetname()==RX
        track(b,"rx",RX,k.F_Cu,.2,xy(p.GetPosition()),CENTER)
        via=k.PCB_VIA(b)
        via.SetUuid(k.KIID(key("via")))
        via.SetNet(b.FindNet(RX))
        via.SetPosition(point(CENTER))
        via.SetViaType(k.VIATYPE_THROUGH)
        via.SetWidth(450000)
        via.SetDrill(200000)
        b.Add(via)
    else:
        for tag in TAGS+["rx","via"]:
            b.Remove(ts[key(tag)])
        base=k.LoadBoard(str(board("base")))
        for t in base.GetTracks():
            if uid(t) in OLD:
                restored=t.Duplicate()
                restored.SetUuid(k.KIID(uid(t)))
                restored.SetNet(b.FindNet(GPIO))
                b.Add(restored)
    k.SaveBoard(str(board(stage)),b)

if __name__=="__main__":
    change(sys.argv[1])
