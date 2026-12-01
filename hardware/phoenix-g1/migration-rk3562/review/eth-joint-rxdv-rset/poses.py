import sys,json
from collections import Counter
import pcbnew as p
from pathlib import Path
src=Path(sys.argv[1])
b=p.LoadBoard(str(src))
L=p.B_Cu
f=b.FindFootprintByReference('R523')
f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
a,c=f.FindPadByNumber('1'),f.FindPadByNumber('2')
termination=b.FindFootprintByReference('R511')
released = [item for item in b.GetTracks() if item.m_Uuid.AsString().startswith(('67c1723b','97d91e4a'))]
assert len(released)==2
for item in released:
 b.Remove(item)
rail=[]
bend=tuple(map(int,sys.argv[2:4]))
for start,end in zip(((61300000,31284000),bend),(bend,(64849999,33950000))):
 segment=p.PCB_TRACK(b)
 segment.SetStart(p.VECTOR2I(*start))
 segment.SetEnd(p.VECTOR2I(*end))
 segment.SetLayer(L)
 segment.SetWidth(1550000)
 segment.SetNetCode(b.GetNetcodeFromNetname('+1V0_PHY'))
 b.Add(segment)
 rail.append(segment)
target=sys.argv[4]
moving=b.FindFootprintByReference(target)
if target=='R511':
 f=moving
 a,c=f.FindPadByNumber('1'),f.FindPadByNumber('2')
obstacles=[]
courts=[]
for fp in b.GetFootprints():
 if fp.GetReference() in ('R523','R511'):continue
 if fp.GetLayer()==L:
  courts.append((fp.GetReference(),fp.GetCourtyard(L).BBox()))
 for q in fp.Pads():
  if q.IsOnLayer(L) and q.FlashLayer(L):
   obstacles.append((q.GetNetname(),q.GetEffectiveShape(L)))
for t in b.GetTracks():
 if t.IsOnLayer(L):
  obstacles.append((t.GetNetname(),t.GetEffectiveShape(L)))
wide = '--wide' in sys.argv
win=(59.0,25.9,66.9,34.2) if wide else (59.0,25.9,64.0,31.8)
x_end, y_end = (66500001,33800001) if wide else (63400001,31400001)
region=p.BOX2I(p.VECTOR2I(59000000,25900000),
               p.VECTOR2I(7900000,8300000) if wide else p.VECTOR2I(5000000,5900000))
obstacles=[(n,s) for n,s in obstacles if s.BBox().Intersects(region)]
courts=[(n,c) for n,c in courts if c.Intersects(region)]
positions=[]
counts=Counter()
body_blockers=Counter()
pad_blockers=Counter()
wifi=p.BOX2I(p.VECTOR2I(61800000,26550000),p.VECTOR2I(2770000,1180000))
for angle in (0,30,45,60,90,120,135,150,180,210,225,240,270,300,315,330):
 f.SetOrientationDegrees(angle)
 for x in range(59500000,x_end,50000):
  for y in range(26400000,y_end,50000):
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
print(json.dumps(dict(target=target,bend_nm=bend,window_mm=win,pose_step_mm=.05,copper_clear_poses=positions,counts=counts,body_blockers=body_blockers,pad_blockers=pad_blockers)),flush=True)
