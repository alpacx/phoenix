"""Measure U5.25 reach with both receive-data terminations parked and clock fixed."""
import json,sys,pcbnew as pcb
from screen_eth_phy_escape_sites import front_reach

board=pcb.LoadBoard(sys.argv[1])
case=sys.argv[2]
ids=('732ee2dd','a9a65379','736e79e1','f91f620d')
removed=[t for t in board.GetTracks() if t.m_Uuid.AsString().startswith(ids)]
assert len(removed)==4
if case=='released':
    for t in removed:
        board.Remove(t)
    for ref,position in [('R507',(10000000,10000000)),('R526',(11000000,10000000))]:
        board.FindFootprintByReference(ref).SetPosition(pcb.VECTOR2I(*position))
pad=board.FindFootprintByReference('U5').FindPadByNumber('25')
result=[dict(step_mm=g,guard_mm=guard,**front_reach(board,pad,(60.8,27.8,65.5,31.),g,guard))
        for g in (.025,.0125) for guard in (.35,0)]
print(json.dumps(dict(case=case,removed_uuids=[t.m_Uuid.AsString() for t in removed],result=result)),flush=True)
