import sys,json
from collections import Counter
import pcbnew as p
from route_open_join import Grid,build,island_cells,pad_poly
from pathlib import Path
src=Path(sys.argv[1])
b=p.LoadBoard(str(src))
L=p.B_Cu
f=b.FindFootprintByReference('R523')
f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
a,c=f.FindPadByNumber('1'),f.FindPadByNumber('2')
start=b.FindFootprintByReference('R511').FindPadByNumber('2')
obstacles=[]
courts=[]
for fp in b.GetFootprints():
 if fp.GetReference()=='R523':continue
 if fp.GetLayer()==L:
  courts.append((fp.GetReference(),fp.GetCourtyard(L).BBox()))
 for q in fp.Pads():
  if q.IsOnLayer(L) and q.FlashLayer(L):
   obstacles.append((q.GetNetname(),q.GetEffectiveShape(L)))
for t in b.GetTracks():
 if t.IsOnLayer(L):
  obstacles.append((t.GetNetname(),t.GetEffectiveShape(L)))
win=(59.0,25.9,64.0,31.8)
region=p.BOX2I(p.VECTOR2I(59000000,25900000),p.VECTOR2I(5000000,5900000))
obstacles=[(n,s) for n,s in obstacles if s.BBox().Intersects(region)]
courts=[(n,c) for n,c in courts if c.Intersects(region)]
positions=[]
counts=Counter()
body_blockers=Counter()
pad_blockers=Counter()
wifi=p.BOX2I(p.VECTOR2I(61800000,26550000),p.VECTOR2I(2770000,1180000))
for angle in (0,30,45,60,90,120,135,150,180,210,225,240,270,300,315,330):
 f.SetOrientationDegrees(angle)
 for x in range(59500000,63400001,50000):
  for y in range(26400000,31400001,50000):
   f.SetPosition(p.VECTOR2I(x,y))
   rect=f.GetCourtyard(L).BBox()
   counts['poses']+=1
   if rect.Intersects(wifi):
    continue
   counts['outside_wifi']+=1
   block_body={n for n,k in courts if rect.Intersects(k)}
   if block_body:
    body_blockers.update(block_body)
    continue
   counts['courtyard_clear']+=1
   block_pad={n for q in (a,c) for n,s in obstacles
              if q.GetNetname()!=n and q.GetEffectiveShape(L).Collide(s,201000)}
   if block_pad:
    pad_blockers.update(block_pad)
    continue
   counts['copper_clear']+=1
   positions.append([x,y,angle])
print(json.dumps(dict(window_mm=win,pose_step_mm=.05,copper_clear_poses=positions,counts=counts,body_blockers=body_blockers,pad_blockers=pad_blockers)),flush=True)
