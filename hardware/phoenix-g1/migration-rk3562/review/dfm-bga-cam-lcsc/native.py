"""Export pad, via and route identity from the KiCad checkpoint without saving it."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import pcbnew as p

CHECKPOINT="8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
TARGETS=("U1","U2","U8001")
LAYERS={"F":(p.F_Cu,p.F_Mask,p.F_Paste),"B":(p.B_Cu,p.B_Mask,p.B_Paste)}

def mm(v):
    return round(p.ToMM(v),6)

def xy(point):
    return [mm(v) for v in point]

def uid(item):
    return item.m_Uuid.AsString()

def native(board):
    pads,vias,tracks,courtyards=[],[],[],{}
    for fp in sorted(board.GetFootprints(),key=lambda fp:fp.GetReference()):
        ref=fp.GetReference()
        if ref in TARGETS:
            court=fp.GetCourtyard(fp.GetLayer())
            assert court.OutlineCount()==1 and court.HoleCount(0)==0
            border=court.COutline(0)
            courtyards[ref]=[xy(border.CPoint(i)) for i in range(border.PointCount())]
        for pad in fp.Pads():
            layers={}
            for face,(copper,mask,paste) in LAYERS.items():
                layers[face]={"copper":pad.IsOnLayer(copper) and pad.FlashLayer(copper),
                              "mask":pad.IsOnLayer(mask),"paste":pad.IsOnLayer(paste)}
                if ref in TARGETS and face==("F" if fp.GetLayer()==p.F_Cu else "B"):
                    assert pad.GetShape()==p.PAD_SHAPE_CIRCLE
                    layers[face].update({"copper_diameter_mm":mm(pad.GetSize().x),
                        "mask_margin_mm":mm(pad.GetSolderMaskExpansion(copper)),
                        "paste_margin_mm":xy(pad.GetSolderPasteMargin(copper))})
            pads.append({"ref":ref,"pad":pad.GetNumber(),"uuid":uid(pad),
                         "net":pad.GetNetname(),"xy_mm":xy(pad.GetPosition()),
                         "drill_mm":xy(pad.GetDrillSize()),"layers":layers})
    for item in board.GetTracks():
        if isinstance(item,p.PCB_VIA):
            vias.append({"uuid":uid(item),"net":item.GetNetname(),"xy_mm":xy(item.GetPosition()),
                 "drill_mm":mm(item.GetDrillValue()),
                 "tented":{s:item.IsTented(v[1]) for s,v in LAYERS.items()},
                 "flashed_sizes_mm":{s:mm(item.GetWidth(v[0])) if item.FlashLayer(v[0]) else None
                                     for s,v in LAYERS.items()}})
        elif item.GetLayer() in (p.F_Cu,p.B_Cu):
            assert not isinstance(item,p.PCB_ARC)
            tracks.append({"uuid":uid(item),"net":item.GetNetname(),"layer":board.GetLayerName(item.GetLayer()),
                        "endpoints_mm":sorted((xy(item.GetStart()),xy(item.GetEnd()))),
                        "width_mm":mm(item.GetWidth())})
    return {"pads":sorted(pads,key=lambda row:(row["ref"],row["pad"],row["uuid"])),
            "vias":sorted(vias,key=lambda row:row["uuid"]),
            "tracks":sorted(tracks,key=lambda row:row["uuid"]),"courtyards_mm":courtyards}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    digest=sha256(args.board.read_bytes()).hexdigest()
    assert digest==CHECKPOINT
    board=p.LoadBoard(str(args.board))
    args.output.write_text(json.dumps({"sha256":digest,"version":p.Version(),**native(board)},
                                     indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
