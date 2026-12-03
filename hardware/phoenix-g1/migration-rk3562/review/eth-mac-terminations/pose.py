"""Look for a new front R504 position directly reachable from U1.AB2."""
from collections import Counter,deque
import json,sys
import numpy as np
import pcbnew as pcb

from route_open_join import Grid,build,island_cells

board=pcb.LoadBoard(sys.argv[1])
reciprocal = '--reciprocal' in sys.argv
part=board.FindFootprintByReference('R502' if reciprocal else 'R504')
original=tuple(part.GetPosition())
pad=part.FindPadByNumber('1')
mac=board.FindFootprintByReference('U1').FindPadByNumber('AA2' if reciprocal else 'AB2')
layer=pcb.F_Cu
part.SetPosition(pcb.VECTOR2I(10000000,10000000))
box=(32.8,19.5,38.0,25.5) if reciprocal else (32.8,22.0,38.0,27.7)
grid=Grid(board,box,.025)
mask,_,_=build(board,grid,mac.GetNetname(),.2,.2,[layer],.2)
blocked=mask[layer]
visited=np.zeros_like(blocked)
queue=deque((i,j) for _,i,j in island_cells(grid,[mac],mask,[layer],.1))
for i,j in queue:visited[i,j]=True
while queue:
 i,j=queue.popleft()
 for di,dj in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
  a,b=i+di,j+dj
  if not (0<=a<grid.nx and 0<=b<grid.ny) or blocked[a,b] or visited[a,b]:
   continue
  if di and dj and (blocked[a,j] or blocked[i,b]):continue
  visited[a,b]=True
  queue.append((a,b))
area=pcb.BOX2I(pcb.VECTOR2I(32800000,19500000 if reciprocal else 22000000),
              pcb.VECTOR2I(5200000,6000000 if reciprocal else 5700000))
obstacles=[(t.GetNetname(),t.GetEffectiveShape(layer)) for t in
           [*board.GetTracks(),*(q for f in board.GetFootprints() if f!=part for q in f.Pads())]
           if t.IsOnLayer(layer) and t.GetBoundingBox().Intersects(area)
           and (not isinstance(t,pcb.PAD) or t.FlashLayer(layer))]
courts=[f.GetCourtyard(layer).BBox() for f in board.GetFootprints() if f!=part and f.GetLayer()==layer
        and f.GetCourtyard(layer).BBox().Intersects(area)]
counts=Counter()
landings=[]
for angle in (0,30,45,60,90,120,135,150,180,210,225,240,270,300,315,330):
 part.SetOrientationDegrees(angle)
 for x in range(33000000,36600001,50000):
  for y in range(20000000,25000001,50000) if reciprocal else range(22400000,27200001,50000):
   part.SetPosition(pcb.VECTOR2I(x,y))
   rect=part.GetCourtyard(layer).BBox()
   counts['tested']+=1
   if any(rect.Intersects(obstacle) for obstacle in courts):
    continue
   counts['courtyard_clear']+=1
   if any(q.GetNetname()!=net and q.GetEffectiveShape(layer).Collide(shape,201000)
          for q in part.Pads() for net,shape in obstacles):
    continue
   counts['copper_clear']+=1
   if any(visited[i,j] for l,i,j in island_cells(grid,[pad],mask,[layer],.1)):
    counts['signal_contact']+=1
    landings.append([x,y,angle])
print(json.dumps(dict(window_mm=box,grid_mm=.025,pose_grid_mm=.05,counts=counts,poses=landings,
                      reach_cells=int(visited.sum()))),flush=True)
