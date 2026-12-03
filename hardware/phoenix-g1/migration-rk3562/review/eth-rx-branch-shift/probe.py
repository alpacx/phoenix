"""Measure MAC launch flexibility with selective Ethernet copper releases."""
import json,sys,pcbnew as pcb
from screen_eth_phy_escape_sites import front_reach

board=pcb.LoadBoard(sys.argv[1])
case=sys.argv[2]
release={'fixed':(), 'gnd':('6841ac21','7743df3c','d10acc82','36814186'), 'd0':('791a0cbf',), 'clk':('5079ab44','9d35b26b','f1644682','f306beed','fa723200'),
         'd3':('08921fa5','1198342f','7a92b59d','82c83394','88d99c84','99a83ef0','99d6d000','dfc20673')}
ids=release[case] if case!='all' else release['d0']+release['clk']+release['d3']
tracks=[t for t in board.GetTracks() if t.m_Uuid.AsString().startswith(ids)]
assert len(tracks)==len(ids)
for t in tracks:board.Remove(t)
mac=board.FindFootprintByReference('U1')
out=dict(case=case,release=ids,launches={
    pin:front_reach(board,mac.FindPadByNumber(pin),(33.0,19.5,39.0,24.5),.025,.35)
    for pin in ('U2','W3','W1')})
print(json.dumps(out),flush=True)
