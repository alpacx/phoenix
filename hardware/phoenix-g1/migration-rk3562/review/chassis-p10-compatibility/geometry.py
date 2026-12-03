"""Measure P10 annular contacts, mechanical reserve and plane projection in KiCad."""
import json
import math
import sys

import pcbnew as pcb

from rebuild_eth_rxd2_strap import ground, polygon, linked
from rebuild_eth_rxd2_local import identifier
from make_join_checkpoint import copper

before, after = [pcb.LoadBoard(path) for path in sys.argv[1:3]]
new_items = set(copper(after))-set(copper(before))
assert new_items=={'6bc68fe4-e283-54a9-b34f-20f3f3868d60'}
old_copper,new_copper=copper(before),copper(after)
assert all(new_copper.get(uid)==value for uid,value in old_copper.items())
track,=[t for t in after.GetTracks() if identifier(t) in new_items]
front=pcb.F_Cu
foil=polygon(track,front,pcb.ERROR_OUTSIDE)
center=pcb.SEG(track.GetStart(),track.GetEnd())
width=pcb.ToMM(track.GetWidth())

def overlap(a,b):
    shape=pcb.SHAPE_POLY_SET(a)
    shape.BooleanIntersection(b)
    return shape.Area()/1e12

def circle(position,diameter):
    disc=pcb.PCB_VIA(after)
    disc.SetPosition(position)
    disc.SetWidth(diameter)
    disc.SetDrill(0)
    return polygon(disc,front,pcb.ERROR_OUTSIDE)

def pad_contact(name):
    pad=after.FindFootprintByReference('J2').FindPadByNumber(name)
    annulus=polygon(pad,front,pcb.ERROR_INSIDE)
    drill=pad.GetDrillSize()
    assert drill.x==drill.y
    annulus.BooleanSubtract(circle(pad.GetPosition(),drill.x))
    return dict(pad=name, annular_overlap_mm2=overlap(foil,annulus),
                drill_overlap_mm2=overlap(foil,circle(pad.GetPosition(),drill.x)),
                drill_mm=pcb.ToMM(drill.x))

edges=[pcb.SEG(shape.GetStart(),shape.GetEnd()) for shape in after.GetDrawings()
       if shape.GetLayer()==pcb.Edge_Cuts]
edge_gap=min(pcb.ToMM(center.Distance(edge))-width/2 for edge in edges)
reservations=[]
for zone in after.Zones():
    if zone.GetIsRuleArea() and zone.GetZoneName().endswith(' mechanical reservation'):
        delta=math.sqrt(zone.Outline().SquaredDistanceToSeg(center))/1e6-width/2
        reservations.append(dict(name=zone.GetZoneName(),track_gap_mm=delta))

courtyards=[]
for fp in after.GetFootprints():
    court=fp.GetCourtyard(front)
    if court.OutlineCount() and court.BBox().Intersects(foil.BBox()):
        area=overlap(foil,court)
        if area:
            courtyards.append(dict(footprint=fp.GetReference(),overlap_mm2=area))
planes={}
for layer in (pcb.In1_Cu,pcb.In4_Cu):
    old,new=ground(before,layer),ground(after,layer)
    lost,gained=pcb.SHAPE_POLY_SET(old),pcb.SHAPE_POLY_SET(new)
    lost.BooleanSubtract(new)
    gained.BooleanSubtract(old)
    planes[after.GetLayerName(layer)]=dict(
        track_projection_mm2=overlap(foil,new),lost_mm2=lost.Area()/1e12,
        gained_mm2=gained.Area()/1e12)
links = [linked(after,'J2.P10',f'J2.{pad}') for pad in ('SHIELD0','SHIELD1')]
after.Remove(track)
assert links==[True,False] and not linked(after,'J2.P10','J2.SHIELD0')
print(json.dumps(dict(width_mm=width,centerline_mm=pcb.ToMM(track.GetLength()),
                      track_area_mm2=foil.Area()/1e12,length_width_squares=pcb.ToMM(track.GetLength())/width,
                      edge_gap_mm=edge_gap,reservations=reservations,
                      courtyards=courtyards,planes=planes,contacts=[pad_contact(p) for p in ('P10','SHIELD0')],
                      isolation_cut_opens_join=True),indent=2))
