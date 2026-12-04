"""Export KiCad geometry needed by the read-only via relocation screen."""
import argparse
import hashlib
import json
from pathlib import Path

import pcbnew as p

from native import CHECKPOINT,mm,uid,xy

COPPER=(p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)
BOX=(36.5,12.,51.,17.5)

def contours(poly):
    def vertices(path):
        return [xy(path.CPoint(i)) for i in range(path.PointCount())]
    return [[vertices(poly.COutline(i)),*[vertices(poly.CHole(i,j)) for j in range(poly.HoleCount(i))]]
            for i in range(poly.OutlineCount())]

def shape(item,layer):
    poly=p.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(poly,layer,0,p.FromMM(.0001),p.ERROR_OUTSIDE)
    return contours(poly)

def intersects(box):
    a,b,c,d=BOX
    return mm(box.GetRight())>=a and mm(box.GetX())<=c and mm(box.GetBottom())>=b and mm(box.GetY())<=d

def collect(board):
    items=[]
    for f in board.GetFootprints():
        for pad in f.Pads():
            if not intersects(pad.GetBoundingBox()):
                continue
            geometry={board.GetLayerName(layer):shape(pad,layer) for layer in COPPER
                      if pad.IsOnLayer(layer) and pad.FlashLayer(layer)}
            holes=[]
            if pad.HasHole():
                outline=p.SHAPE_POLY_SET()
                pad.TransformHoleToPolygon(outline,0,p.FromMM(.0001),p.ERROR_OUTSIDE)
                holes=contours(outline)
            items.append(dict(uid=uid(pad),kind="pad",ref=f.GetReference()+"."+pad.GetNumber(),
                              net=pad.GetNetname(),geometry=geometry,hole=holes))
    for tr in board.GetTracks():
        if not intersects(tr.GetBoundingBox()):
            continue
        if isinstance(tr,p.PCB_VIA):
            items.append(dict(uid=uid(tr),kind="via",net=tr.GetNetname(),xy=xy(tr.GetPosition()),
                       hole_mm=mm(tr.GetDrillValue()),layers={board.GetLayerName(l):mm(tr.GetWidth(l))
                       for l in COPPER if tr.IsOnLayer(l) and tr.FlashLayer(l)}))
        else:
            assert not isinstance(tr,p.PCB_ARC)
            items.append(dict(uid=uid(tr),kind="track",net=tr.GetNetname(),
                              layer=board.GetLayerName(tr.GetLayer()),width=mm(tr.GetWidth()),
                              start=xy(tr.GetStart()),end=xy(tr.GetEnd())))
    areas=[]
    for zone in list(board.Zones())+[z for fp in board.GetFootprints() for z in fp.Zones()]:
        if not intersects(zone.GetBoundingBox()):
            continue
        for layer in COPPER:
            if not zone.IsOnLayer(layer):
                continue
            if zone.GetIsRuleArea():
                areas.append(dict(uid=uid(zone),net=zone.GetNetname(),layer=board.GetLayerName(layer),
                             kind="keepout",no_via=zone.GetDoNotAllowVias(),
                             no_track=zone.GetDoNotAllowTracks(),geometry=contours(zone.Outline())))
            elif zone.HasFilledPolysForLayer(layer):
                areas.append(dict(uid=uid(zone),net=zone.GetNetname(),layer=board.GetLayerName(layer),
                             kind="filled",geometry=contours(zone.GetFilledPolysList(layer))))
    return sorted(items,key=lambda row:row["uid"]),sorted(areas,key=lambda row:(row["uid"],row["layer"]))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    digest=hashlib.sha256(args.board.read_bytes()).hexdigest()
    assert digest==CHECKPOINT
    board=p.LoadBoard(str(args.board))
    items,areas=collect(board)
    args.output.write_text(json.dumps(dict(pcb_sha256=digest,items=items,areas=areas),sort_keys=True)+"\n")

if __name__=="__main__":
    main()
