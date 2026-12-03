"""Measure the dry-run SHIELD1 route without adding copper to a PCB."""
import json
from pathlib import Path
import sys

import pcbnew as pcb

from rebuild_eth_rxd2_strap import ground, polygon

board=pcb.LoadBoard(sys.argv[1])
route=json.loads(Path(sys.argv[2]).read_text().splitlines()[0])
assert route['result']=='path' and not route['vias']
layer=pcb.B_Cu
geo=pcb.SHAPE_POLY_SET()
shapes=[]
def vector(xy):
    return pcb.VECTOR2I(*(pcb.FromMM(value) for value in xy))
for name,start,end in route['segments']:
    track=pcb.PCB_TRACK(board)
    track.SetLayer(layer)
    track.SetWidth(pcb.FromMM(route['width']))
    track.SetStart(vector(start))
    track.SetEnd(vector(end))
    geo.BooleanAdd(polygon(track,layer,pcb.ERROR_OUTSIDE))
    shapes.append(track.GetEffectiveShape(layer))

box=geo.BBox()
near=pcb.BOX2I(pcb.VECTOR2I(box.GetLeft()-700000,box.GetTop()-700000),
               pcb.VECTOR2I(box.GetWidth()+1400000,box.GetHeight()+1400000))

def gap(other):
    low,high=0,700000
    if not any(shape.Collide(other,high) for shape in shapes):
        return None
    while low<high:
        limit=(low+high)//2
        if any(shape.Collide(other,limit) for shape in shapes):
            high=limit
        else:
            low=limit+1
    return low/1e6

closest=[]
for item in [*board.GetTracks(),*(q for fp in board.GetFootprints() for q in fp.Pads())]:
    if not item.GetBoundingBox().Intersects(near) or not item.IsOnLayer(layer):
        continue
    if isinstance(item,pcb.PAD) and not item.FlashLayer(layer):
        continue
    if item.GetNetname()=='CHASSIS':
        continue
    detail=gap(item.GetEffectiveShape(layer))
    if detail is not None:
        label=(item.GetParentFootprint().GetReference()+'.'+item.GetNumber()
               if isinstance(item,pcb.PAD) else item.m_Uuid.AsString())
        closest.append(dict(label=label,net=item.GetNetname(),gap_mm=detail))
contacts={}
for pin in ('P10','SHIELD0','SHIELD1'):
    q=board.FindFootprintByReference('J2').FindPadByNumber(pin)
    copper=polygon(q,layer,pcb.ERROR_INSIDE)
    copper.BooleanIntersection(geo)
    contacts[pin]=copper.Area()/1e12
ground_overlap=pcb.SHAPE_POLY_SET(geo)
ground_overlap.BooleanIntersection(ground(board,pcb.In4_Cu))
print(json.dumps(dict(width_mm=route['width'],length_mm=route['length_mm'],
    bbox_mm=[pcb.ToMM(getter()) for getter in (box.GetLeft,box.GetTop,box.GetRight,box.GetBottom)],
    copper_mm2=geo.Area()/1e12,projected_in4_mm2=ground_overlap.Area()/1e12,
    contacts_mm2=contacts,closest=sorted(closest,key=lambda d:d['gap_mm'])[:10]),indent=2))
