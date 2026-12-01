"""Measure exact clearance on short RSET launches through the QFN land perimeter."""
from collections import Counter
import json
import sys
import pcbnew as pcb

board = pcb.LoadBoard(sys.argv[1])
layer = pcb.F_Cu
pad = board.FindFootprintByReference('U5').FindPadByNumber('39')
area = pcb.BOX2I(pcb.VECTOR2I(59600000, 31700000), pcb.VECTOR2I(1600000, 1300000))
obstacles = []
for item in [*board.GetTracks(), *(q for fp in board.GetFootprints() for q in fp.Pads())]:
    if not item.IsOnLayer(layer) or not item.GetBoundingBox().Intersects(area):
        continue
    if isinstance(item, pcb.PAD) and not item.FlashLayer(layer):
        continue
    if item.GetNetname() != pad.GetNetname():
        obstacles.append((item.GetNetname(), item.GetEffectiveShape(layer)))

trace = pcb.PCB_TRACK(board)
trace.SetLayer(layer)
trace.SetWidth(200000)
landing = pad.GetEffectiveShape(layer)
report = {}
clearance = int(sys.argv[2]) if len(sys.argv) > 2 else 201000
for destination in (60000000,60100000,60200000,61000000,61100000):
    conflicts = Counter()
    clear = []
    attempts = 0
    for start_x in range(60350000,60850001,25000):
        for start_y in (32375000,32400000,32425000):
            for target_y in range(31900000,32900001,12500):
                trace.SetStart(pcb.VECTOR2I(start_x,start_y))
                trace.SetEnd(pcb.VECTOR2I(destination,target_y))
                shape = trace.GetEffectiveShape(layer)
                if not shape.Collide(landing):
                    continue
                attempts += 1
                blocked = {name for name, other in obstacles if shape.Collide(other, clearance)}
                if not blocked:
                    clear.append([[start_x,start_y],[destination,target_y]])
                conflicts.update(blocked)
    report[destination] = dict(tested=attempts,clear=clear,conflicts=conflicts)
print(json.dumps(report),flush=True)
