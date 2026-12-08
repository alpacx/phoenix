"""Read-only KiCad copper overlap screening of direct U1 GND pad-pair markers."""
import hashlib
import json
import sys
from pathlib import Path
import pcbnew as k

folder = Path(sys.argv[1])
file = folder / 'phy-joint.kicad_pcb'
assert hashlib.sha256(file.read_bytes()).hexdigest() == json.loads((folder/'verification.json').read_text())['pcb_sha256']
board = k.LoadBoard(str(file))
cpu = board.FindFootprintByReference('U1')
pads = {p.m_Uuid.AsString(): p for p in cpu.Pads() if p.GetNetname() == 'GND'}
copper = [o for o in [*board.GetTracks(), *board.GetPads()] if o.IsOnLayer(k.F_Cu) and o.GetNetname() != 'GND']
for marker in json.loads((folder/'drc.json').read_text())['unconnected_items']:
    ids = [i['uuid'] for i in marker['items']]
    if not all(u in pads for u in ids):
        continue
    a,b = [pads[u] for u in ids]
    trace = k.PCB_TRACK(board)
    trace.SetLayer(k.F_Cu)
    trace.SetWidth(k.FromMM(.2))
    trace.SetStart(a.GetPosition())
    trace.SetEnd(b.GetPosition())
    shape = trace.GetEffectiveShape(k.F_Cu)
    hits = []
    for obj in copper:
        if trace.GetBoundingBox().Intersects(obj.GetBoundingBox()) and shape.Collide(obj.GetEffectiveShape(k.F_Cu),0):
            hits.append((obj.GetNetname(),obj.m_Uuid.AsString()))
    print(a.GetNumber(),b.GetNumber(),len(hits),json.dumps(hits))
