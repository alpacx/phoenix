"""One replaceable In3 record. Persist the preimage before each native edit."""
import sys
import pcbnew as k
from delta import PARENT, ROOT, board, digest, key, point, save_json, terminal, track, uid, xy
from audit import load

BASE = "99003bda77961bf65fba89d81cec87483e47ac56b3dac0d581a11792369f2976"
SOURCE = "e085e96c-0382-53c9-9e30-3e3dc86b8ee3"
CS = "EXP_SPI_CS0_N"
WINDOW = ((61.90, .35), (67.35, .91))
PATH = [(62, .8), (62.34, .46), (66.90, .46), (67.24, .8), (67.85, .8)]
PADS = "J3.34 U1.AG17 R2103.1 J3.31 U1.AE16 J3.25 U1.Y26 J3.26 U1.Y25 J3.23 R2101.1 U1.AE15".split()
TAGS = ["cs0-west-"+str(i) for i in range(len(PATH)-1)]

# Keep every mandatory waypoint and the eastern tail. Split the two diagonals only.
SHOULDERS = [(62.280, .508), (66.960, .508)]
SPLIT = ["cs0-shoulder-"+str(i) for i in range(4)]

def snapshot(b, src, stage):
    # Include the adjacent clock, terminal objects and near neighbours on all layers.
    box = k.BOX2I(point((61.5, 0)), point((6.7, 1.65)))
    tracks = {}
    for t in b.GetTracks():
        if box.Intersects(t.GetBoundingBox()):
            via = isinstance(t, k.PCB_VIA)
            tracks[uid(t)] = dict(net=t.GetNetname(), layer="F..B" if via else t.GetLayerName(),
                start=xy(t.GetStart()), end=xy(t.GetEnd()),
                width_mm=(t.GetWidth(k.F_Cu) if via else t.GetWidth())/1e6,
                drill_mm=t.GetDrillValue()/1e6 if via else None)
    pads = {}
    for p in b.GetPads():
        label = p.GetParentFootprint().GetReference()+"."+p.GetNumber()
        if box.Intersects(p.GetBoundingBox()) or label in PADS:
            pads[uid(p)] = [label, p.GetNetname(), xy(p.GetPosition())]
    save_json(ROOT/stage/"before.json", dict(source_sha256=digest(src), pads=pads, tracks=tracks))

def run(stage):
    assert digest(board("parent")) == PARENT and digest(board("base")) == BASE
    src = board({"gap":"base", "candidate":"gap", "undo":"candidate",
                 "shoulders":"candidate", "undo2":"shoulders"}[stage])
    b = load(src)
    traces = {uid(t):t for t in b.GetTracks()}
    snapshot(b, src, stage)
    if stage == "gap":
        t = traces[SOURCE]
        assert (t.GetNetname(), t.GetWidth(), t.GetLayer()) == (CS, 200000, k.In3_Cu)
        assert [xy(t.GetStart()), xy(t.GetEnd())] == [list(PATH[0]), list(PATH[-1])]
        b.Remove(t)
        track(b, TAGS[-1], CS, k.In3_Cu, .2, *PATH[-2:])
    elif stage == "candidate":
        for tag, a, z in zip(TAGS[:-1], PATH, PATH[1:]):
            track(b, tag, CS, k.In3_Cu, .2, a, z)
    elif stage == "shoulders":
        for tag in (TAGS[0], TAGS[2]):
            b.Remove(traces[key(tag)])
        legs = [(PATH[0], SHOULDERS[0]), (SHOULDERS[0], PATH[1]),
                (PATH[2], SHOULDERS[1]), (SHOULDERS[1], PATH[3])]
        for tag, (a, z) in zip(SPLIT, legs):
            track(b, tag, CS, k.In3_Cu, .2, a, z)
    elif stage in ("undo", "undo2"):
        active = TAGS if stage == "undo" else [TAGS[1], TAGS[3], *SPLIT]
        for tag in active:
            b.Remove(traces[key(tag)])
        original = load(board("base"))
        t = next(t for t in original.GetTracks() if uid(t)==SOURCE).Duplicate()
        t.SetUuid(k.KIID(SOURCE))
        t.SetNet(b.FindNet(CS))
        b.Add(t)
    k.SaveBoard(str(board(stage)), b)

if __name__ == "__main__":
    run(sys.argv[1])
