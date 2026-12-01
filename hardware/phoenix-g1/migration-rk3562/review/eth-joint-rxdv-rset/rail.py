"""Find constant-width, single-bend replacements for the C522 supply branch."""
import json
import math
import sys
import pcbnew as pcb

board = pcb.LoadBoard(sys.argv[1])
layer = pcb.B_Cu
rail_name = '+1V0_PHY'
original_ids = {'67c1723b-6793-460c-949b-adf8c3ff49ac', '97d91e4a-c0a1-4463-a3dc-97a93da9606a'}
ends = ((61300000, 31284000), (64849999, 33950000))
area = pcb.BOX2I(pcb.VECTOR2I(60200000, 29800000), pcb.VECTOR2I(5500000, 5300000))
obstacles = []
for obj in [*board.GetTracks(), *(q for fp in board.GetFootprints() for q in fp.Pads())]:
    if not obj.IsOnLayer(layer) or not obj.GetBoundingBox().Intersects(area):
        continue
    if isinstance(obj, pcb.PAD) and not obj.FlashLayer(layer):
        continue
    if obj.GetNetname() != rail_name:
        obstacles.append((obj.GetNetname(), obj.GetEffectiveShape(layer)))

segment = pcb.PCB_TRACK(board)
segment.SetLayer(layer)
segment.SetWidth(1550000)

def conflicts(start, end):
    segment.SetStart(pcb.VECTOR2I(*start))
    segment.SetEnd(pcb.VECTOR2I(*end))
    shape = segment.GetEffectiveShape(layer)
    return {net for net, other in obstacles if shape.Collide(other, 201000)}

choices = [(61300000,31284000)]
choices += [(x,y) for x in range(61000000,64250001,50000)
                   for y in range(30600000,33500001,50000)]
results = []
for pt in choices:
    blocked = conflicts(ends[0], pt) | conflicts(pt, ends[1])
    results.append(dict(bend_nm=pt, block=sorted(blocked),
                        length_mm=sum(math.dist(end,pt) for end in ends)/1e6))
present=(61750000,30850000)
print(json.dumps(dict(width_mm=1.55, ends_nm=ends, original_bend_nm=present,
    original_block=sorted(conflicts(ends[0],present)|conflicts(present,ends[1])),results=results)),flush=True)
