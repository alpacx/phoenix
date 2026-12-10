"""Apply the reversible padstack change to an identified serialized input."""
import sys
import pcbnew as k
from delta import board, digest, point, uid
from pose import GPIO, GPIO_VIA, snapshot

COUPON = "63b343afc55f80270e900ab4c100419e4ee8755ba7cdb3b8d93fc25b060f6e07"
LAYERS = (k.F_Cu, k.In1_Cu, k.In2_Cu, k.In3_Cu, k.In4_Cu, k.B_Cu)
CENTER = point((68.9, 2.05))

def resize(stage):
    before, after = (600000, 300000), (500000, 200000)
    assert stage in ("reduced", "undo") and digest(board("coupon")) == COUPON
    source = board("coupon" if stage == "reduced" else "reduced")
    if stage == "undo":
        before, after = after, before
    b = k.LoadBoard(str(source))
    via = next(t for t in b.GetTracks() if uid(t) == GPIO_VIA)
    assert isinstance(via, k.PCB_VIA) and via.GetViaType() == k.VIATYPE_THROUGH
    assert via.GetPosition() == CENTER and via.GetNetname() == GPIO
    assert all(via.GetWidth(l) == before[0] and via.FlashLayer(l) for l in LAYERS)
    assert via.GetDrillValue() == before[1]
    snapshot(b, source, stage)
    via.SetWidth(after[0])
    via.SetDrill(after[1])
    k.SaveBoard(str(board(stage)), b)

if __name__ == "__main__":
    resize(sys.argv[1])
