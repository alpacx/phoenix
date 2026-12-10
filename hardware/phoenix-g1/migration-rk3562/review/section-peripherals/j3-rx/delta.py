"""Private KiCad coupon. Each stage reads its serialized predecessor."""
from pathlib import Path
from uuid import UUID, uuid5
import hashlib
import json
import sys
import pcbnew as k

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "hardware/phoenix-g1/migration-rk3562/experiments"
LAYOUT = PROJECT / "phy-power-parallel"
sys.path.insert(0, str(PROJECT/"usb-current-selector"))
from verify_layout_delta import write_combined_layout

NAME = "phy-joint.kicad_pcb"
PARENT = "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
KEY = "e9ab9573-d5a0-40cc-8a95-7e25b2cd26e3"
RX = "EXP_UART_RX"
RAIL = "+5V_ADDON"
PATH = [(65.35,3.3),(67.2,3.3),(67.6,3.5),(68.1,3.795),(68.5,3.795),
        (68.975,3.695),(69.6,3.3),(70.75,3.3)]
CENTER = (68.5, 2.835)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def board(stage):
    return ROOT/stage/NAME
def point(xy):
    return k.VECTOR2I(*[round(v*1e6) for v in xy])
def xy(p):
    return [p.x/1e6,p.y/1e6]
def uid(i):
    return i.m_Uuid.AsString()
def key(tag):
    return str(uuid5(UUID(KEY),tag))
def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True)+"\n")
def terminal(b, label):
    ref,num = label.split(".")
    return b.FindFootprintByReference(ref).FindPadByNumber(num)
def track(b, tag, net, layer, width, start, end):
    t = k.PCB_TRACK(b)
    t.SetUuid(k.KIID(key(tag)))
    t.SetNet(b.FindNet(net))
    t.SetLayer(layer)
    t.SetWidth(round(width*1e6))
    t.SetStart(point(start))
    t.SetEnd(point(end))
    b.Add(t)
def run(stage):
    parent = board("parent")
    assert digest(parent) == PARENT
    previous = {"cut":"parent","rail":"cut","rx":"rail","rollback":"rx","usb":"rx","rail-usb":"rail"}[stage]
    src, dest = board(previous), board(stage)
    b = k.LoadBoard(str(src))
    traces = {uid(t):t for t in b.GetTracks()}
    labels = ["U8101.5","C8102.1"]+["J3."+str(i) for i in range(1,9)]+["J3.26","U1.Y25"]
    pads = [terminal(b,label) for label in labels]
    # Persist the pre-image before touching b. Nearby traces include non-target nets.
    near = k.BOX2I(point((66.70,2.40)),point((3.40,1.90)))
    before = {"source_sha256":digest(src),"pads":[[l,uid(p),p.GetNetname(),xy(p.GetPosition())]
              for l,p in zip(labels,pads)],"tracks":[[u,t.GetNetname(),t.GetLayerName(),
              xy(t.GetStart()),xy(t.GetEnd()),
              (t.GetWidth(k.F_Cu) if isinstance(t,k.PCB_VIA) else t.GetWidth())/1e6] for u,t in sorted(traces.items())
              if near.Intersects(t.GetBoundingBox()) or (t.GetNetname()=="EXP_GPIO1" and xy(t.GetStart())==[68.9,4.75])]}
    save_json(dest.parent/"before.json",before)
    assert all(p.GetNetname()==RAIL for p in pads[:10])
    assert uid(pads[-2])=="69f12d08-a23c-4ed4-bfaf-49ba8627948f" and pads[-2].GetNetname()==RX
    if stage=="cut":
        t=traces[KEY]
        assert (t.GetNetname(),t.GetLayer(),t.GetWidth())==(RAIL,k.In3_Cu,1000000)
        assert [t.GetStart(),t.GetEnd()]==[point(PATH[-1]),point(PATH[0])]
        b.Remove(t)
    elif stage=="rail":
        for i,(a,z) in enumerate(zip(PATH,PATH[1:])):
            track(b,"rail-"+str(i),RAIL,k.In3_Cu,1,a,z)
    elif stage=="rx":
        track(b,"rx",RX,k.F_Cu,.2,xy(pads[-2].GetPosition()),CENTER)
        via=k.PCB_VIA(b)
        via.SetUuid(k.KIID(key("via")))
        via.SetNet(b.FindNet(RX))
        via.SetPosition(point(CENTER))
        via.SetWidth(450000)
        via.SetDrill(200000)
        via.SetViaType(k.VIATYPE_THROUGH)
        b.Add(via)
    elif stage=="rollback":
        for tag in ["rail-"+str(i) for i in range(7)]+["rx","via"]:
            b.Remove(traces[key(tag)])
        p=k.LoadBoard(str(parent))
        t=next(t for t in p.GetTracks() if uid(t)==KEY).Duplicate()
        t.SetUuid(k.KIID(KEY))
        t.SetNet(b.FindNet(RAIL))
        b.Add(t)
    elif stage in ("usb","rail-usb"):
        variant=PROJECT/"usb-current-selector"
        v=json.loads((variant/"verification.json").read_text())
        old=LAYOUT/"runs/pmic-image-ldo-c468"/NAME
        assert digest(old)==v["parent"] and digest(variant/NAME)==v["pcb_sha256"]
        write_combined_layout(old,src,variant/NAME,dest)
        return
    k.SaveBoard(str(dest),b)
if __name__=="__main__":
    run(sys.argv[1])
