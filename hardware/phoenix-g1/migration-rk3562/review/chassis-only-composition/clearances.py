"""Measure closest fixed copper and annular land contact for each CHASSIS branch."""
import json
import sys
import pcbnew as pcb

from make_join_checkpoint import pad_of
from rebuild_eth_rxd2_local import identifier
from rebuild_eth_rxd2_strap import polygon

old,board=map(pcb.LoadBoard,sys.argv[1:3])
existing={identifier(t) for t in old.GetTracks()}
result={}
for layer,end in ((pcb.F_Cu,'SHIELD0'),(pcb.B_Cu,'SHIELD1')):
    traces=[t for t in board.GetTracks() if identifier(t) not in existing and t.GetLayer()==layer]
    assert traces and all(t.GetNetname()=='CHASSIS' for t in traces)
    shapes=[t.GetEffectiveShape(layer) for t in traces]
    foil=pcb.SHAPE_POLY_SET()
    for t in traces:
        foil.BooleanAdd(polygon(t,layer,pcb.ERROR_OUTSIDE))
    bounds=foil.BBox()
    bounds.Inflate(900000)
    gaps=[]
    for item in [*board.GetTracks(),*(q for f in board.GetFootprints() for q in f.Pads())]:
        if item.GetNetname()=='CHASSIS' or not item.IsOnLayer(layer) or not item.GetBoundingBox().Intersects(bounds):
            continue
        if isinstance(item,pcb.PAD) and not item.FlashLayer(layer):
            continue
        obstacle=item.GetEffectiveShape(layer)
        if not any(shape.Collide(obstacle,900000) for shape in shapes):
            continue
        low,high=0,900000
        while low<high:
            mid=(low+high)//2
            if any(shape.Collide(obstacle,mid) for shape in shapes):
                high=mid
            else:
                low=mid+1
        label=(f'{item.GetParentFootprint().GetReference()}.{item.GetNumber()}'
               if isinstance(item,pcb.PAD) else identifier(item))
        gaps.append(dict(label=label,net=item.GetNetname(),gap_mm=low/1e6))
    contacts={}
    for name in ('P10',end):
        pad=pad_of(board,f'J2.{name}')
        annulus=polygon(pad,layer,pcb.ERROR_INSIDE)
        drill=pcb.PCB_VIA(board)
        drill.SetWidth(pad.GetDrillSizeX())
        drill.SetDrill(0)
        drill.SetPosition(pad.GetPosition())
        annulus.BooleanSubtract(polygon(drill,layer,pcb.ERROR_OUTSIDE))
        annulus.BooleanIntersection(foil)
        contacts[name]=annulus.Area()/1e12
    result[end]=dict(layer=board.GetLayerName(layer),width_mm=pcb.ToMM(traces[0].GetWidth()),
                     length_mm=sum(pcb.ToMM(t.GetLength()) for t in traces),
                     closest=sorted(gaps,key=lambda x:x['gap_mm'])[:8],annular_contact_mm2=contacts)
print(json.dumps(result,indent=2))
