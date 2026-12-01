import json,sys,math
from collections import deque
import numpy as np
import pcbnew as p
import route_open_join as r
def flood(g,mask,sources):
 q=deque(sources); vis=np.zeros_like(mask)
 for i,j in q:vis[i,j]=1
 while q:
  i,j=q.popleft()
  for di,dj in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
   x,y=i+di,j+dj
   if x<0 or y<0 or x>=g.nx or y>=g.ny or vis[x,y] or mask[x,y]:continue
   if di and dj and (mask[x,j] or mask[i,y]):continue
   vis[x,y]=1;q.append((x,y))
 return vis
b=p.LoadBoard(sys.argv[1])
b.BuildConnectivity()
out=[]
for ref,layer,window in [('U5.39',p.F_Cu,(57.5,30.5,65.,36.0)),
 ('R511.2',p.B_Cu,(59.,25.,70.,36.0)),('U5.25',p.F_Cu,(59.,25.,70.,36.0)),
 ('U5.26',p.F_Cu,(59.,25.,70.,36.0))]:
 a=r.find_item(b,ref)
 for step in (.025,.0125):
  for guard in (.35,0):
   g=r.Grid(b,window,step)
   ts,vs,_=r.build(b,g,a.GetNetname(),.2,.2,[layer],.2,guard)
   ko=(g.X>=61.5)&(g.X<=64.87)&(g.Y>=26.25)&(g.Y<=28.03)
   if ref=='R511.2':
    ko=(g.X>=61.80)&(g.X<=64.57)&(g.Y>=26.55)&(g.Y<=27.73)
   ts[layer]|=ko
   vs|=ko
   visits=flood(g,ts[layer],[(i,j) for _,i,j in r.island_cells(g,r.island(b,a),ts,[layer],.10)])
   ext=lambda a:[float(min(g.X[a])),float(min(g.Y[a])),float(max(g.X[a])),float(max(g.Y[a]))] if np.any(a) else None
   total=visits&~vs
   out.append(dict(endpoint=ref,layer=b.GetLayerName(layer),grid=step,guard=guard,window=window,track_cells=int(visits.sum()),track_extent=ext(visits),via_cells=int(total.sum()),via_extent=ext(total)))
print(json.dumps(out))
