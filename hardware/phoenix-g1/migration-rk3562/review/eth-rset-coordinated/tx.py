"""Measure TX clock reach after suspending the local 1V0 landing."""
import json,sys,pcbnew as pcb
from screen_eth_phy_escape_sites import front_reach

board=pcb.LoadBoard(sys.argv[1])
phy=board.FindFootprintByReference('U5')
ground,=[t for t in board.GetTracks() if t.m_Uuid.AsString().startswith('34504188')]
selected=sys.argv[2]
ids={'54c5d984','20769f88','298d243a','36cea7d8','39d509d7','3edc710d','40d5c5f7','4ac04d7d',
     '5a0ac815','5cd50f13','80776094','978f3e3e','9791790f','a3608b75','b2cb1d4c','b8893e87','c5427da7'}
removed=[]
if selected!='fixed':
    removed=[t for t in board.GetTracks() if t.m_Uuid.AsString()[:8] in ids]
    assert len(removed)==len(ids)
    for t in removed:
        board.Remove(t)
if selected=='rail-ground':
    ground.SetPosition(pcb.VECTOR2I(66450000,29925000))
print(json.dumps(dict(case=selected,removed=[t.m_Uuid.AsString() for t in removed],
    result=[front_reach(board,phy.FindPadByNumber(str(pin)),(64.9,28.8,68.6,32.0),.025,.35)
            for pin in (18,19,20)])),flush=True)
