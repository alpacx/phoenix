"""Private cut, local reconstruction, TX access and inverse delta from native inputs."""
import sys
import pcbnew as k
from delta import ROOT, PARENT, board, digest, key, point, save_json, terminal, track, uid, xy
from audit import load

BASE = "9df59010c07710e1edaa010703f714514bcfa7fc31534a3d3a535f416608433c"
CS, CLK, SDA, TX = "EXP_SPI_CS0_N","EXP_SPI_CLK","EXP_I2C_SDA","EXP_UART_TX"
CS_ID = "06a85105-9cbd-45e2-8cbf-e2271d13fee2"
CLK_ID = "ef252522-847d-4c76-abcc-6e9609f2a578"
JOINTS = """2fadbbfd-28f3-4425-8f32-c6ed4d5834e2 e93d61d4-c8f0-45d2-b2a7-3b25327d4fd7
bbc7425f-7455-49fd-8c4f-6fb88a19e7ca f576c5bf-dd9c-46f7-aa94-914582537cbc
ac0a0e66-d1a5-497d-9f10-1237dd5947a5 cf37f271-9a8b-499c-8b6b-3636823f77c4
7e70ef87-6a54-4e41-9c3f-cdc3ac7ecca8 3cbfc26b-2c36-4cd6-b4d1-b0c2a4c65831
ebdf06b1-d483-4902-8f13-0a32ec11595c 56c3acb9-2281-40c0-ba73-08e216fdfe2c
02051515-c063-43e1-b01a-78939bb9001a""".split()
VIA = "00edbe7f-65b6-4148-9c17-0270f35313bc"
FRONT, BACK = "c960312f-cb18-4edb-bc14-c99e01d9bcb9","71cf6cd3-7f76-487d-acaf-3f4d1b56de9f"
MOBILE = {CS_ID:CS, CLK_ID:CLK, **dict.fromkeys(JOINTS,CLK), **dict.fromkeys([VIA, FRONT, BACK],SDA)}
CS_PATH = [(67.85,.8),(68.16,.98),(68.35,1.055),(68.65,1.055),(68.84,.98),(69.08,.8)]
CLK_PATH = [(67.74,1.2),(68.05,1.4),(68.28,1.49),(68.68,1.49),(68.97,1.41),(69.4,1.425)]
SDA_SITE,TX_SITE = (67.855,1.905),(68.5,.495)
WINDOW = ((67.4,.05),(69.55,2.35))
PADS = ["J3.34","U1.AG17","R2103.1","J3.31","U1.AE16","J3.23","U1.AE15","R2101.1",
        "J3.25","U1.Y26","J3.26","U1.Y25"]

def snapshot(b,src,stage):
    box=k.BOX2I(point(WINDOW[0]),point((2.15,2.3)))
    tracks={}
    for t in b.GetTracks():
        if box.Intersects(t.GetBoundingBox()):
            via=isinstance(t,k.PCB_VIA)
            tracks[uid(t)] = dict(net=t.GetNetname(),layer="F..B" if via else t.GetLayerName(),
                start_mm=xy(t.GetStart()),end_mm=xy(t.GetEnd()),width_mm=(t.GetWidth(k.F_Cu) if via else t.GetWidth())/1e6,
                drill_mm=t.GetDrillValue()/1e6 if via else None)
    pads={uid(p):[p.GetParentFootprint().GetReference()+"."+p.GetNumber(),p.GetNetname(),xy(p.GetPosition())]
          for p in b.GetPads() if box.Intersects(p.GetBoundingBox()) or p.GetParentFootprint().GetReference()+"."+p.GetNumber() in PADS}
    save_json(ROOT/stage/"before.json",dict(source_sha256=digest(src),tracks=tracks,pads=pads))

def path(b,net,layer,points,tag):
    for i,(a,z) in enumerate(zip(points,points[1:])):
        track(b,"tx-j3-"+tag+str(i),net,layer,.2,a,z)

def run(stage, previous):
    assert digest(board("base"))==BASE and digest(board("parent"))==PARENT
    src=board(previous)
    b=load(src)
    traces={uid(t):t for t in b.GetTracks()}
    snapshot(b,src,stage)
    if stage=="gap":
        for ident,net in MOBILE.items():
            assert traces[ident].GetNetname()==net
        # Both long tracks cross the window. Keep their unaltered external copper in the cut too.
        for ident in MOBILE:
            b.Remove(traces[ident])
        path(b,CS,k.In3_Cu,[(62,.8),CS_PATH[0]],"left-cs")
        path(b,CS,k.In3_Cu,[CS_PATH[-1],(69.225,.8)],"right-cs")
        path(b,CLK,k.In3_Cu,[(62.2,1.2),CLK_PATH[0]],"left-clk")
    elif stage=="pose":
        path(b,CS,k.In3_Cu,CS_PATH,"cs")
        path(b,CLK,k.In3_Cu,CLK_PATH,"clk")
        path(b,SDA,k.F_Cu,[(68.1,1.145),(68.1,1.65),SDA_SITE],"sda-f")
        path(b,SDA,k.B_Cu,[(68.585,1.285),SDA_SITE],"sda-b")
        orig=load(board("base"))
        via=next(t for t in orig.GetTracks() if uid(t)==VIA).Duplicate()
        via.SetUuid(k.KIID(VIA))
        via.SetPosition(point(SDA_SITE))
        via.SetNet(b.FindNet(SDA))
        b.Add(via)
    elif stage=="coupon":
        path(b,TX,k.F_Cu,[xy(terminal(b,"J3.25").GetPosition()),TX_SITE],"tx")
        via=k.PCB_VIA(b)
        via.SetUuid(k.KIID(key("tx-j3-via")))
        via.SetPosition(point(TX_SITE))
        via.SetNet(b.FindNet(TX))
        via.SetViaType(k.VIATYPE_THROUGH)
        via.SetWidth(450000)
        via.SetDrill(200000)
        b.Add(via)
    elif stage=="undo":
        original=load(board("base"))
        orig={uid(t):t for t in original.GetTracks()}
        for ident in (traces.keys()-orig.keys())|({VIA}&traces.keys()):
            b.Remove(traces[ident])
        for ident in MOBILE:
            t=orig[ident].Duplicate()
            t.SetUuid(k.KIID(ident))
            t.SetNet(b.FindNet(MOBILE[ident]))
            b.Add(t)
    else:
        raise ValueError(stage)
    k.SaveBoard(str(board(stage)),b)

if __name__=="__main__":
    run(*sys.argv[1:])
