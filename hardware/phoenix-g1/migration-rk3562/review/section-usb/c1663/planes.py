"""Intersect each trace footprint with lost plane material after native refill."""
import json
from pathlib import Path
import sys
import math
import pcbnew as p

from coupon import NAME, OLD_GND, PINS, key, point

REF = {p.F_Cu:p.In1_Cu,p.In2_Cu:p.In1_Cu,p.In3_Cu:p.In4_Cu,p.B_Cu:p.In4_Cu}

def shape(t):
    poly=p.SHAPE_POLY_SET()
    t.TransformShapeToPolygon(poly,t.GetLayer(),0,50,p.ERROR_OUTSIDE)
    return poly

def ground(board,layer):
    poly=p.SHAPE_POLY_SET()
    area=0
    for zone in board.Zones():
        if zone.GetNetname()=='GND' and zone.HasFilledPolysForLayer(layer):
            filled=zone.GetFilledPolysList(layer)
            area+=filled.Area()
            poly.BooleanAdd(filled)
    assert poly.OutlineCount()==1 and abs(poly.Area()-area)<1e6
    return poly

def terminal(fill,site):
    found=[]
    for i in range(fill.OutlineCount()):
        for j in range(fill.HoleCount(i)):
            hole=fill.CHole(i,j)
            if hole.PointInside(point(*site)):
                poly=p.SHAPE_POLY_SET()
                poly.AddOutline(hole)
                # Refuse to exempt any adjoining void beyond the terminal antipad.
                radius=max(math.dist(tuple(hole.CPoint(k)),tuple(point(*site)))/1e6 for k in range(hole.PointCount()))
                if radius < .435:
                    found.append((poly,radius))
    assert len(found)==1,site
    return found[0]

def audit(root,stage):
    a=p.LoadBoard(str((root/'selector' if stage.startswith('combined') else root)/NAME))
    b=p.LoadBoard(str(root/stage/NAME))
    old={key(t) for t in a.GetTracks()}-set(OLD_GND)
    out={}
    for layer in (p.In1_Cu,p.In4_Cu):
        prev,fill=ground(a,layer),ground(b,layer)
        lost=p.SHAPE_POLY_SET(prev)
        lost.BooleanSubtract(fill)
        fixed_hits=[]
        checked=0
        new_traces={}
        for t in b.GetTracks():
            if isinstance(t,p.PCB_VIA) or REF.get(t.GetLayer())!=layer:
                continue
            uid=key(t)
            if uid in old:
                checked+=1
                if lost.OutlineCount()==0 or not t.GetBoundingBox().Intersects(lost.BBox()):
                    continue
                area=shape(t)
                area.BooleanIntersection(lost)
                if area.Area()>0:
                    fixed_hits.append(dict(uuid=uid,net=t.GetNetname(),layer=t.GetLayerName(),
                        start_nm=list(t.GetStart()),end_nm=list(t.GetEnd()),loss_um2=area.Area()/1e6))
            else:
                projection=shape(t)
                projection.BooleanSubtract(fill)
                area=projection.Area()/1e6
                row=dict(net=t.GetNetname(),outside_plane_um2=area)
                if t.GetNetname().startswith('MUX_TX1'):
                    pin='17' if t.GetNetname().endswith('_P') else '16'
                    antipad,radius=terminal(fill,PINS[pin])
                    projection.BooleanSubtract(antipad)
                    row.update(own_antipad_max_radius_mm=radius,uncovered_outside_own_antipad_um2=projection.Area()/1e6)
                new_traces[uid]=row
        out[b.GetLayerName(layer)]=dict(delta_lost_plane_um2=lost.Area()/1e6,unchanged_traces_checked=checked,
            fixed_traces_with_loss=sorted(fixed_hits,key=lambda row:row['uuid']),new_traces=new_traces)
    print(json.dumps(out,indent=2,sort_keys=True))

if __name__=='__main__':
    audit(Path(sys.argv[1]),sys.argv[2])
