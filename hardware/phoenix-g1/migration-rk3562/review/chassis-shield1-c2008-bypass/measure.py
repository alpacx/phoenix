"""Measure geometry against the preserved C2008 and mechanical courtyards."""
import json
import math
import sys
import pcbnew as pcb

from rebuild_eth_rxd2_strap import polygon

base,new=map(pcb.LoadBoard,sys.argv[1:3])
before={t.m_Uuid.AsString() for t in base.GetTracks()}
tracks=[t for t in new.GetTracks() if t.m_Uuid.AsString() not in before]
assert all(t.GetLayer()==pcb.B_Cu and t.GetWidth()==200000 and t.GetNetname()=='CHASSIS' for t in tracks)
foil=pcb.SHAPE_POLY_SET()
for trace in tracks:
    foil.BooleanAdd(polygon(trace,pcb.B_Cu,pcb.ERROR_OUTSIDE))
segments=[pcb.SEG(t.GetStart(),t.GetEnd()) for t in tracks]
def gap(outline):
    return min(math.sqrt(outline.SquaredDistanceToSeg(s)) for s in segments)/1e6-.1
court=new.FindFootprintByReference('C2008').GetCourtyard(pcb.B_Cu)
projections={}
for name,outline in [(z.GetZoneName(),z.Outline()) for z in new.Zones()
                     if z.GetIsRuleArea()] + [('C2008',court)]:
    area=pcb.SHAPE_POLY_SET(foil)
    area.BooleanIntersection(outline)
    projections[name]=dict(overlap_mm2=area.Area()/1e12,clearance_mm=gap(outline))
print(json.dumps(dict(width_mm=.2,copper_mm2=foil.Area()/1e12,projection=projections),indent=2))
