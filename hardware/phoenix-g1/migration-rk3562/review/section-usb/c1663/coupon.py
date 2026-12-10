"""Generate one stage of the private C1663 experiment from the preceding reloaded board."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import uuid

import pcbnew as pcb

PARENT = "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
CAP = "84a7e2b8-cdba-4e2b-8510-8476bf8391f4"
OLD_GND = ["70c3d94a-d688-4b3a-839b-2a7ed19ca012", "08cec948-ef41-4009-9e73-ae8161eed151"]
GND_VIA = "4fe8338d-d360-40b2-b9de-17a81d94e0b7"
BRANCHES = ["517bde66-49cf-41ce-b854-2060d3cace9a", "0fc4d69c-94d6-4cda-bf52-3231e66ccfe5"]
PINS = {"17": (18.45, 18.1), "16": (19.475, 18.6)}
WINDOW = (17.45, 16.55, 20, 19.10)
NAME = "phy-joint.kicad_pcb"

def key(obj):
    return obj.m_Uuid.AsString()

def xy(point):
    return [point.x / 1e6, point.y / 1e6]

def point(x, y):
    return pcb.VECTOR2I(round(x * 1e6), round(y * 1e6))

def new_id(name):
    return str(uuid.uuid5(uuid.UUID(CAP), name))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory(board):
    items = {}
    window = pcb.BOX2I(point(*WINDOW[:2]), point(WINDOW[2]-WINDOW[0], WINDOW[3]-WINDOW[1]))
    for obj in [*board.GetTracks(), *board.GetPads(), *board.GetFootprints()]:
        box = obj.GetBoundingBox()
        if not box.Intersects(window):
            continue
        row = dict(layer=board.GetLayerName(obj.GetLayer()), xy=xy(obj.GetPosition()),
                   bounds=[xy(box.GetOrigin()), xy(box.GetEnd())], type=obj.GetClass())
        if isinstance(obj, pcb.FOOTPRINT):
            row.update(ref=obj.GetReference(), angle=obj.GetOrientationDegrees())
        else:
            row.update(net=obj.GetNetname())
        if isinstance(obj, pcb.PAD):
            row.update(pad=obj.GetParentFootprint().GetReference()+"."+obj.GetNumber())
        elif isinstance(obj, pcb.PCB_VIA):
            row.update(diameter=obj.GetWidth(obj.TopLayer())/1e6, drill=obj.GetDrillValue()/1e6,
                       bottom=board.GetLayerName(obj.BottomLayer()))
        elif isinstance(obj, pcb.PCB_TRACK):
            row.update(end=xy(obj.GetEnd()), width=obj.GetWidth()/1e6)
        items[key(obj)] = row
    return items

def trace(board, name, net, layer, width, start, end):
    track = pcb.PCB_TRACK(board)
    track.SetUuid(pcb.KIID(new_id(name)))
    track.SetNet(board.FindNet(net))
    track.SetLayer(layer)
    track.SetWidth(round(width*1e6))
    track.SetStart(point(*start))
    track.SetEnd(point(*end))
    board.Add(track)

def launch(board, pins):
    mux = board.FindFootprintByReference("U6")
    for pin in pins:
        site = PINS[pin]
        pad = mux.FindPadByNumber(pin)
        net = pad.GetNetname()
        assert net == ("MUX_TX1_P" if pin == "17" else "MUX_TX1_N")
        path = [xy(pad.GetPosition())]
        if pin == "17":
            path.append((18.4, 18.52))
        path.append(site)
        for i, (start, end) in enumerate(zip(path, path[1:])):
            trace(board, f"{pin}-{i}", net, pcb.F_Cu, 0.2, start, end)
        via = pcb.PCB_VIA(board)
        via.SetUuid(pcb.KIID(new_id(pin+"-via")))
        via.SetViaType(pcb.VIATYPE_THROUGH)
        via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
        via.SetPosition(point(*site))
        via.SetWidth(450000)
        via.SetDrill(200000)
        via.SetNet(board.FindNet(net))
        board.Add(via)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("cut", "move", "launch", "p-only", "n-only", "reverse"))
    parser.add_argument("root", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    a = parser.parse_args()
    parent = a.root / NAME
    assert sha(parent) == PARENT
    a.destination.mkdir(exist_ok=False)
    for name in ("fp-lib-table", "phy-joint.kicad_dru", "phy-joint.kicad_pro"):
        shutil.copyfile(a.source/name, a.destination/name)
    src = a.source / NAME
    b = pcb.LoadBoard(str(src))
    cap = b.FindFootprintByReference("C1663")
    assert key(cap) == CAP and cap.GetLayer() == pcb.B_Cu and cap.GetOrientationDegrees() == 180
    before = inventory(b)
    (a.destination / "before.json").write_text(json.dumps(dict(source_sha256=sha(src),
        window_mm=WINDOW, objects=before), sort_keys=True, indent=2)+"\n")
    tracks = {key(t):t for t in b.GetTracks()}
    if a.stage in ("cut", "move"):
        assert sha(src) == PARENT
        assert xy(cap.GetPosition()) == [19,18]
        for k in OLD_GND:
            assert tracks[k].GetNetname() == "GND" and tracks[k].GetWidth() == 300000
            b.Remove(tracks[k])
        cap.SetPosition(point(19,17.15))
        if a.stage == "move":
            trace(b, "return", "GND", pcb.B_Cu, .3, (18.52,17.15), (17.75,16.95))
    elif a.stage in ("launch", "p-only", "n-only"):
        assert xy(cap.GetPosition()) == [19,17.15] and new_id("return") in tracks
        pins = {"p-only": ["17"], "n-only": ["16"], "launch": ["17", "16"]}
        launch(b, pins[a.stage])
    else:
        original = pcb.LoadBoard(str(parent))
        cap.SetPosition(original.FindFootprintByReference("C1663").GetPosition())
        for label in ["return","17-0","17-1","16-0","17-via","16-via"]:
            if new_id(label) in tracks:
                b.Remove(tracks[new_id(label)])
        for old in original.GetTracks():
            if key(old) in OLD_GND:
                item = old.Duplicate()
                item.SetUuid(pcb.KIID(key(old)))
                b.Add(item)
    pcb.SaveBoard(str(a.destination / NAME), b)

if __name__ == "__main__":
    main()
