"""Measure reference coverage of the K3 feed and intersect refill changes with each reserve."""
import pcbnew as p
from coupons import ROOT,BASE,save
from screen import RESERVES
from verify import load,pads,plane,uid,REF

parent=load(BASE)
control=load(ROOT/'control/phy-joint.kicad_pcb')
adopted={uid(t) for t in parent.GetTracks()}
def polygon(t):
    shape=p.SHAPE_POLY_SET()
    t.TransformShapeToPolygon(shape,t.GetLayer(),0,500,p.ERROR_OUTSIDE)
    return shape
def rectangle(box):
    a,b,c,d=box
    shape=p.SHAPE_POLY_SET()
    shape.NewOutline()
    for x,y in [(a,b),(c,b),(c,d),(a,d)]:
        shape.Append(x,y)
    return shape
for name in ('control','k3-470','k3-500'):
    board=load(ROOT/name/'phy-joint.kicad_pcb')
    fills={l:plane(board,l) for l in set(REF.values())}
    layers={}
    for l,fill in fills.items():
        assert fill.OutlineCount()==1
        diff=plane(control,l)
        diff.BooleanXor(fill)
        changed={}
        for key,bounds in RESERVES.items():
            overlap=rectangle(bounds)
            overlap.BooleanIntersection(diff)
            changed[key]=overlap.Area()/1e6
        assert not any(changed.values())
        layers[board.GetLayerName(l)]=dict(contours=fill.OutlineCount(),refill_xor_vs_K3_um2=diff.Area()/1e6,
            refill_xor_in_reserves_um2=changed)
    coverage={}
    projected={}
    for t in board.GetTracks():
        if isinstance(t,p.PCB_VIA) or uid(t) in adopted:
            continue
        l=t.GetLayer()
        key=t.GetNetname()+' '+board.GetLayerName(l)
        row=coverage.setdefault(key,dict(length_mm=0))
        row['length_mm']+=p.ToMM(t.GetLength())
        region=polygon(t)
        region.BooleanSubtract(fills[REF[l]])
        if key not in projected:
            projected[key]=p.SHAPE_POLY_SET()
        projected[key].BooleanAdd(region)
    for key,shape in projected.items():
        coverage[key]['uncovered_union_mm2']=shape.Area()/1e12
    pin=pads(board)['U2.K3']
    padloss={}
    for source,label in [(parent,'adopted'),(control,'K3')]:
        old=plane(source,p.In1_Cu)
        new=plane(board,p.In1_Cu)
        for z in [old,new]:
            z.Inflate(-25000,p.CORNER_STRATEGY_ROUND_ALL_CORNERS,500)
        old.BooleanSubtract(new)
        region=polygon(pin)
        region.BooleanIntersection(old)
        padloss[label]=region.Area()/1e6
    save(ROOT/name/'planes.json',dict(layers=layers,nominal_new_copper_coverage=coverage,K3_pad_loss_at_25um_um2=padloss))
