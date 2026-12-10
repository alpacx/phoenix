"""Measure local copper overlaps separately from whole-board galvanic connectivity."""
import json
import math
from pathlib import Path
import sys
import pcbnew as p

from coupon import NAME, BRANCHES, PINS, key, xy

def copper(obj):
    shape=p.SHAPE_POLY_SET()
    obj.TransformShapeToPolygon(shape,p.B_Cu,0,50,p.ERROR_INSIDE)
    return shape

def main(root):
    a=p.LoadBoard(str(root/NAME))
    b=p.LoadBoard(str(root/'launch'/NAME))
    b.BuildConnectivity()
    tracks={key(t):t for t in b.GetTracks()}
    old=copper(a.FindFootprintByReference('C1663').FindPadByNumber('1'))
    for uid in BRANCHES:
        assert tracks[uid].GetWidth()==500000
        old.BooleanIntersection(copper(tracks[uid]))
    assert old.Area()>0
    pad=b.FindFootprintByReference('C1663').FindPadByNumber('1')
    overlaps={}
    for uid,t in tracks.items():
        if isinstance(t,p.PCB_VIA) or t.GetLayer()!=p.B_Cu or t.GetNetname()!=pad.GetNetname():
            continue
        if not t.GetBoundingBox().Intersects(pad.GetBoundingBox()):
            continue
        contact=copper(pad)
        contact.BooleanIntersection(copper(t))
        if contact.Area()>0:
            assert t.GetWidth()==500000
            overlaps[uid]=contact.Area()/1e12
    assert overlaps
    grounded={key(o) for o in b.GetConnectivity().GetConnectedItems(b.FindFootprintByReference('U4').FindPadByNumber('69'))}
    vias=[t for uid,t in tracks.items() if uid in grounded and isinstance(t,p.PCB_VIA)
          and t.GetNetname()=='GND' and t.GetViaType()==p.VIATYPE_THROUGH]
    returns={}
    for pin,site in PINS.items():
        dist,uid,pos=min((math.dist(site,xy(t.GetPosition())),key(t),xy(t.GetPosition())) for t in vias)
        returns[pin]=dict(via=uid,xy_mm=pos,centre_spacing_mm=dist)
    print(json.dumps(dict(old_pad_common_area_of_both_fixed_branches_mm2=old.Area()/1e12,
        new_pad1_overlap_with_fixed_500um_branches_mm2=overlaps,nearest_through_ground=returns),
        indent=2,sort_keys=True))

if __name__=='__main__':
    main(Path(sys.argv[1]))
