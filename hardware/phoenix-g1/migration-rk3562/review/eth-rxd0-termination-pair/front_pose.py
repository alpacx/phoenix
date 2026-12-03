"""Look for a new front R504 position directly reachable from U1.AB2."""
from collections import Counter,deque
import json,sys
import numpy as np
import pcbnew as pcb

from route_open_join import Grid,build,island_cells

board=pcb.LoadBoard(sys.argv[1])
ref= sys.argv[2]
part=board.FindFootprintByReference(ref)
other=board.FindFootprintByReference('R526' if ref=='R507' else 'R507')
layer=pcb.F_Cu
part.Flip(part.GetPosition(),pcb.FLIP_DIRECTION_LEFT_RIGHT)
part.SetPosition(pcb.VECTOR2I(10000000,10000000))
other.SetPosition(pcb.VECTOR2I(11000000,10000000))
pad=part.FindPadByNumber('2' if ref=='R507' else '1')
mac=board.FindFootprintByReference('U5').FindPadByNumber('25')
ids=('732ee2dd','a9a65379','736e79e1','f91f620d')
removed=[t for t in board.GetTracks() if t.m_Uuid.AsString().startswith(ids)]
assert len(removed)==4
for t in removed:board.Remove(t)
box=(60.8,26.5,66.1,30.2)
grid=Grid(board,box,.0125)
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
area=pcb.BOX2I(pcb.VECTOR2I(60800000,26500000),pcb.VECTOR2I(5300000,3700000))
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
 for x in range(61900000,65000001,25000):
  for y in range(27000000,29400001,25000):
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
print(json.dumps(dict(window_mm=box,grid_mm=.0125,pose_grid_mm=.025,counts=counts,poses=landings,
                      reach_cells=int(visited.sum()))),flush=True)
