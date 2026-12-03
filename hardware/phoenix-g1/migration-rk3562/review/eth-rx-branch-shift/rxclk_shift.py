"""Move only the PHY receive-clock transfer and its incident traces."""
import json,sys
import pcbnew as pcb

board=pcb.LoadBoard(sys.argv[1])
ids=('34266047','214bf584','674fdf2c')
via,front,rear=(next(t for t in board.GetTracks() if t.m_Uuid.AsString().startswith(i)) for i in ids)
layers=(pcb.F_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.B_Cu)
bounds=pcb.BOX2I(pcb.VECTOR2I(61800000,27400000),pcb.VECTOR2I(2200000,1500000))
obstacles={layer:[] for layer in layers}
for t in [*board.GetTracks(),*(q for f in board.GetFootprints() for q in f.Pads())]:
 if t.GetNetname()=='PHY_RXCLK' or not t.GetBoundingBox().Intersects(bounds):continue
 for layer in layers:
  if t.IsOnLayer(layer) and (not isinstance(t,pcb.PAD) or t.FlashLayer(layer)):
   obstacles[layer].append((t.GetNetname(),t.GetEffectiveShape(layer)))
from collections import Counter
conflicts=Counter()
choices=[]
ranked=[]
for x in range(62400000,63400001,12500):
 for y in range(27975000,28400001,12500):
  pos=pcb.VECTOR2I(x,y)
  via.SetPosition(pos)
  front.SetEnd(pos)
  rear.SetStart(pos)
  blocking=set()
  for obj in (via,front,rear):
   for layer in layers:
    if obj.IsOnLayer(layer):
     shape=obj.GetEffectiveShape(layer)
     blocking.update(net for net,other in obstacles[layer] if shape.Collide(other,200000))
  if not blocking:choices.append((x,y))
  conflicts.update(blocking)
  ranked.append((len(blocking),(x,y),sorted(blocking)))
print(json.dumps(dict(window_nm=[[62400000,27975000],[63400000,28400000]], grid_nm=12500,
                      tested=81*35, clearance_nm=200000, clear=choices,conflicts=conflicts,closest=sorted(ranked)[:8])),flush=True)

if len(sys.argv)>2:
 _,target,_=min(ranked)
 pos=pcb.VECTOR2I(*target)
 via.SetPosition(pos)
 front.SetEnd(pos)
 rear.SetStart(pos)
 pcb.SaveBoard(sys.argv[2],board)
