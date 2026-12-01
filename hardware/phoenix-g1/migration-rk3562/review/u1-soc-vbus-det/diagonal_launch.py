"""Enumerate ordinary diagonal barrels and identify required conductor moves."""
from collections import Counter
import json
import sys
import pcbnew as pcb

board = pcb.LoadBoard(sys.argv[1])
part = board.FindFootprintByReference('U1')
pad = part.FindPadByNumber(sys.argv[2] if len(sys.argv)>2 else '1P14')
release = set(sys.argv[3:])
p0 = tuple(pad.GetPosition())
front = pcb.F_Cu
layers = (front, pcb.In2_Cu, pcb.In3_Cu, pcb.B_Cu)
via=pcb.PCB_VIA(board)
via.SetWidth(450000)
via.SetDrill(200000)
via.SetLayerPair(front,pcb.B_Cu)
trace=pcb.PCB_TRACK(board)
trace.SetWidth(200000)
trace.SetLayer(front)
trace.SetStart(pad.GetPosition())
area=pcb.BOX2I(pcb.VECTOR2I(p0[0]-900000,p0[1]-900000),pcb.VECTOR2I(1800000,1800000))
obstacles=[]
for item in [*board.GetTracks(), *(q for fp in board.GetFootprints() for q in fp.Pads())]:
    if not item.GetBoundingBox().Intersects(area):
        continue
    is_pad=isinstance(item,pcb.PAD)
    if is_pad and item.m_Uuid==pad.m_Uuid:
        continue
    if is_pad:
        name=item.GetParentFootprint().GetReference()+'.'+item.GetNumber()
    else:
        name=item.m_Uuid.AsString()
    if name in release:
        continue
    net=item.GetNetname()
    clearance=76200 if (is_pad and name.startswith('U1.')) or net.startswith('LPDDR4_') else 200000
    shapes={layer:item.GetEffectiveShape(layer) for layer in layers
            if item.IsOnLayer(layer) and (not is_pad or item.FlashLayer(layer))}
    obstacles.append((name,net,clearance,is_pad,shapes))
report={}
for dx,dy in ((-1,-1),(1,-1),(-1,1),(1,1)):
    classes=Counter()
    examples={}
    n=0; pads=Counter()
    for u in range(250000,400001,12500):
        for v in range(250000,400001,12500):
            xy=p0[0]+u*dx,p0[1]+v*dy
            point=pcb.VECTOR2I(*xy)
            via.SetPosition(point)
            trace.SetEnd(point)
            # Keep the new barrel clear of its own SMD pad.
            if via.GetEffectiveShape(front).Collide(pad.GetEffectiveShape(front),50000):
                continue
            hits=set()
            immovable=False
            for name,net,clearance,is_pad,shapes in obstacles:
                hit=[board.GetLayerName(layer) for layer,other in shapes.items()
                     if via.GetEffectiveShape(layer).Collide(other,clearance)]
                if front in shapes and trace.GetEffectiveShape(front).Collide(shapes[front],clearance):
                    hit.append('F-track')
                if is_pad and hit:
                    immovable=True; pads[(name,tuple(hit))]+=1
                    break
                if hit:
                    hits.add((name,net,tuple(hit)))
            if immovable:
                continue
            n+=1
            key=tuple(sorted({net for name,net,layers in hits}))
            classes[key]+=1
            examples.setdefault(key,dict(xy_nm=xy,objects=sorted(hits)))
    report[str((dx,dy))]=dict(pad_clear=n,pads={str(a):v for a,v in pads.items()},classes=[dict(nets=key,count=count,example=examples[key]) for key,count in classes.most_common()])
print(json.dumps(report,indent=2))
