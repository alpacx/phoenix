"""Outer-toe coexistence on actual RK809 pads, independently of other traces."""
from n5 import *
from math import sqrt,hypot
import csv
b=k.LoadBoard(str(parent))
b.BuildConnectivity()
fp=b.FindFootprintByReference('U4')
ep,=[t for t in fp.Pads()if t.GetNumber()=='69' and t.GetSize().x==5500000]
assert tuple(ep.GetPosition())==(60000000,9000000) and ep.GetShape()==k.PAD_SHAPE_RECT
assert ep.GetSize().y==5500000 and ep.GetNetname()=='GND'
rules=parent.with_suffix('.kicad_dru').read_text()
assert '(rule "Non DDR width" (constraint track_width (min 0.2mm)))' in rules
classes=read(parent.with_suffix('.kicad_pro'))['net_settings']['classes']
assert len(classes)==1 and classes[0]['clearance']==.2
def pad(i):return fp.FindPadByNumber(str(i))
def net(i):return pad(i).GetNetname()
def other(i):return (i-1,i+1)
def normal(i):return [(-1,0),(0,1),(1,0),(0,-1)][(i-1)//17]
def p0(i):return [d/1000 for d in pad(i).GetPosition()]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return [x-y for x,y in zip(a,b)]
def leg(i):
 t=pad(i);n=normal(i);center=p0(i)
 assert t.GetShape()==k.PAD_SHAPE_OVAL and sorted(t.GetSize())==[150000,740000]
 assert dot(n,sub(center,[60000,9000]))==3410
 assert dot(n,[z/1000 for z in t.GetSize()])in (-740,740)
 assert t.GetLocalClearance() is None
 return t
def incident(i):
 t=leg(i)
 return sorted((uid(x),x.GetWidth())for x in b.GetConnectivity().GetConnectedItems(t)if type(x)==k.PCB_TRACK and x.IsOnLayer(k.F_Cu)and x.GetEffectiveShape(k.F_Cu).Collide(t.GetEffectiveShape(k.F_Cu),0))
def copper(i):
 t=leg(i)
 return sorted(uid(z) for z in b.GetDrawings()if z.IsOnLayer(k.F_Cu)and z.GetNetname()==net(i)and z.GetEffectiveShape(k.F_Cu).Collide(t.GetEffectiveShape(k.F_Cu),0))
def qualify(i):
 if i<=1 or i>=68 or normal(i-1)!=normal(i+1):return False
 if not net(i)or net(i)in ('GND','PMIC_SW5','+3V3_SYS','+1V8_SYS','+3V3_IO','+5V_ADDON')or net(i).startswith(('EXP_','LPDDR4_')):return False
 if net(i) in [net(j)for j in other(i)]:return False
 for j in other(i):
  leg(j)
  assert math.dist(p0(i),p0(j))==350 and not net(j).startswith('LPDDR4_')
 assert all(w>=200000 for key,w in incident(i))
 return True
# Exact dimensions (um). For a trace to touch its own capsule, theta to
# the tip must not exceed 175. Within the straight part of that capsule
# one adjacent pad always blocks. Beyond its end both neighbours constrain it.
pitch=350;land=75;r=100;gap=200;reach=land+r;foreign=reach+gap
dmin=sqrt(foreign**2-pitch**2)
side=pitch-sqrt(foreign**2-reach**2)
dmax=hypot(pitch+2*side,reach-dmin)
needed=gap+2*r
assert dmax<needed and side>0
# Inner contact would have to move toward the EP by at least dmin.
inner=3410-295-2750-gap-r
assert 0<inner<dmin
# The centre of a 450 um plated via would have to stay near the toe.
# The same inequality also covers any larger disk.
via_r=225
via_min=sqrt((land+via_r+gap)**2-pitch**2)
assert via_min>via_r+land
pairs=[];tested=set();missing={}
anchors=read(p4/'pad-cad.json')['private']['open']
def tag(n):return 'U4.'+str(n)
for i in range(1,68):
 if not qualify(i) or not qualify(i+1):continue
 # Ensure the projection of both inner tips lies safely inside the EP.
 j=i+1
 if any(abs(dot(sub(p0(h),[60000,9000]),normal(h)[::-1]))+reach>2750 for h in (i,j)):continue
 assert net(i)!=net(j)
 if incident(i)and incident(j):raise AssertionError((i,j))
 empty=[h for h in (i,j)if not (incident(h)or copper(h))]
 for h in empty:
  assert not any(uid(z)!=uid(pad(h))for z in b.GetConnectivity().GetConnectedItems(pad(h)))
  missing[h]=[key for key,edge in anchors.items()if tag(h)in [a['pad']for a in edge['ends']]]
 pairs.append(dict(pins=[i,j],nets=[net(i),net(j)],unrouted=empty,objects=[incident(i),incident(j)],shaped_existing=[copper(i),copper(j)]))
 tested.update([i,j])
# Confirm on the native shapes that each launch taken separately at the
# nominal toe touches its own pad and clears its neighbours. Test the pair.
for pair in pairs:
 arms=[]
 for i in pair['pins']:
  start=tuple(round((x+445*y)*1000)for x,y in zip(p0(i),normal(i)))
  finish=tuple(round((x+745*y)*1000)for x,y in zip(p0(i),normal(i)))
  t=make(b,start,finish,200000,pad(i).GetNetCode(),k.F_Cu)
  shape=t.GetEffectiveShape(k.F_Cu)
  assert shape.Collide(pad(i).GetEffectiveShape(k.F_Cu),0)
  assert all(not shape.Collide(pad(j).GetEffectiveShape(k.F_Cu),200000)for j in other(i))
  arms.append((t,shape))
 pair['native_separation_nm']=arms[0][1].GetClearance(arms[1][1])
 assert arms[0][1].Collide(arms[1][1],200000)
assert {tuple(q['pins'])for q in pairs}>={(20,21),(28,29)}
result=dict(parent=sha(parent),dru=sha(parent.with_suffix('.kicad_dru')),units='um',pitch=pitch,tip_radius=land,track_radius=r,clearance=gap,contact=reach,min_depth=dmin,side_upper=side,inward_limit=inner,max_separation=dmax,required=needed,deficit=needed-dmax,via_min=via_min,via_contact=via_r+land,pairs=pairs,pins_to_open_ids=missing)
(root/'pin.json').write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
print(dmax,dmin,side,sorted(missing.items()),[p['pins']for p in pairs])
