"""One private clock cut, its repair, and the inverse on the serialized coupon."""
import fcntl
import sys
import pcbnew as k
from delta import PARENT, board, digest, key, point, track, uid, xy
from audit import load
from route_cs import snapshot

SOURCE = "40624db3-1e93-5954-adbc-424e44b0cac8"
BASE = "1638a502e46da1da1e5797695b495318dd97f04842e05b170a553e328be2cc0a"
NET = "EXP_SPI_CLK"
PATH = [(62.200,1.200),(66.970,1.200),(67.070,1.230),
        (67.230,1.230),(67.290,1.200),(67.740,1.200)]
TAGS = [f"clock-in3-40624-leg-{i}" for i in range(5)]

def edit(stage):
    src = board({"gap":"base","candidate":"gap","undo":"candidate"}[stage])
    assert digest(board("parent")) == PARENT and digest(board("base")) == BASE
    with src.open("rb") as fd:
        # A Linux read lease fails if another process already has a writer.
        if sys.platform.startswith("linux"):
            fcntl.fcntl(fd, fcntl.F_SETLEASE, fcntl.F_RDLCK)
        b = load(src)
        tracks = {uid(t):t for t in b.GetTracks()}
        snapshot(b,src,stage)
        if stage == "gap":
            t = tracks[SOURCE]
            assert (t.GetNetname(), t.GetWidth(), t.GetLayer()) == (NET,200000,k.In3_Cu)
            assert [xy(t.GetStart()),xy(t.GetEnd())] == [list(PATH[0]),list(PATH[-1])]
            b.Remove(t)
            legs = [0,4]  # Preserve both exterior portions at the intermediate cut.
        elif stage == "candidate":
            legs = [1,2,3]
        else:
            for tag in TAGS:
                b.Remove(tracks[key(tag)])
            original = load(board("base"))
            leg = next(t for t in original.GetTracks() if uid(t)==SOURCE).Duplicate()
            leg.SetUuid(k.KIID(SOURCE))
            leg.SetNet(b.FindNet(NET))
            b.Add(leg)
            legs = []
        for i in legs:
            track(b,TAGS[i],NET,k.In3_Cu,.2,PATH[i],PATH[i+1])
        k.SaveBoard(str(board(stage)),b)

if __name__ == "__main__":
    edit(sys.argv[1])
