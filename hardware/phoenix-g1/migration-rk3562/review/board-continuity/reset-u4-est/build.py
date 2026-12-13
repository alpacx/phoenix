import pcbnew as k,math,hashlib,json,subprocess
from pathlib import Path
p=Path('/work/hardware/phoenix-g1/migration-rk3562/review/board-continuity/rzq-1d4/phy-joint.kicad_pcb')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='b2a11598c00b9c7e05ac2795d2aacd9f275dca433de893a4b7f21c9fe5c735ee'
b=k.LoadBoard(str(p))
from uuid import uuid5,NAMESPACE_URL
import shutil
dest=p.parent.parent/'reset-u4-est'
dest.mkdir()
for name in ['phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table']:shutil.copyfile(p.parent/name,dest/name)
def clone(t):
 o=t.Duplicate()
 o.SetUuid(k.KIID(str(uuid5(NAMESPACE_URL,'phoenix/reset-u4-est/'+str(t.m_Uuid.AsString())+str(tuple(t.GetStart()))+str(len(b.GetTracks()))))))
 return o
def pt(x,y):return k.VECTOR2I(x*1000,y*1000)
def route(layer,points):
 for a,z in zip(points,points[1:]):
  t=k.PCB_TRACK(b)
  t.SetLayer(layer);t.SetWidth(200000)
  t.SetStart(pt(*a));t.SetEnd(pt(*z))
  t.SetUuid(k.KIID("da811b27-314e-4951-9af7-%012d"%(a[0]*100000+a[1])))
  t.SetNet(b.FindNet('RESET_N'));b.Add(t)
for t in list(b.GetTracks()):
 if t.GetLayer()==k.In2_Cu and tuple(t.GetStart())==(57300000,3200000) and t.GetNetname()=="+3V3_SYS":
  q=clone(t);t.SetEnd(pt(57480,5200));q.SetStart(t.GetEnd());b.Add(q)
 if t.GetLayer()==k.B_Cu and t.GetNetname()=="GND":
  if tuple(t.GetStart())==(57240000,4550000):t.SetStart(pt(57330,4560))
  if tuple(t.GetEnd())==(57240000,4550000):t.SetEnd(pt(57330,4560))
for t in list(b.GetTracks()):
 if isinstance(t,k.PCB_VIA) or t.GetLayer()!=k.F_Cu:continue
 for get,setpoint in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
  a=tuple(get())
  if t.GetNetname()=="+3V3_SYS" and a==(57900000,5000000):setpoint(pt(57870,4580))
  if t.GetNetname()=="+3V3_SYS" and a==(57300000,4400000):setpoint(pt(57300,4050))
for t in list(b.GetTracks()):
 if t.GetNetname()=="+3V3_SYS" and tuple(t.GetStart())==(57900000,5590000):
  t.SetWidth(127000);q=clone(t);t.SetEnd(pt(57900,5228));q.SetStart(t.GetEnd());q.SetEnd(pt(57926,5115));b.Add(q)
  r=clone(q);r.SetStart(q.GetEnd());r.SetEnd(pt(57870,4580));b.Add(r)
route(k.F_Cu,[(57550,5126),(57550,5100),(57300,4850),(56780,4850)])
y=pt(56780,4850)
v=k.PCB_VIA(b)
v.SetPosition(y)
v.SetWidth(450000)
v.SetDrill(200000)
v.SetLayerPair(k.F_Cu,k.B_Cu)
for j,o in enumerate([v]):
 o.SetNet(b.FindNet('RESET_N'))
 o.SetUuid(k.KIID('da811b27-314e-4951-9af7-766cb808ca2'+str(j)))
 b.Add(o)
import sys
sys.argv=['','retro']
if len(sys.argv)>1:
 layer={"retro":k.B_Cu,"in2":k.In2_Cu,"in3":k.In3_Cu}[sys.argv[1]]
 route(layer,[(56780,4850),(56780,6800),(56650,6930),(56650,8200),(56350,8500),(56350,9250),(55930,9700),(55930,10980),(56300,11620),(56300,12800),(56215,13380),(56215,13750)])
for ref,x,y in [("C480",-565,-190),("TP10",-380,-290),('C485',180,0)]:
 f=b.FindFootprintByReference(ref)
 assert not f.IsLocked()
 f.Move(pt(x,y))
moves={(54480,10840):(53915,10650),(53520,10840):(52955,10650),(56740,11730):(56830,11650),(56750,12650):(56810,12650),(55290,12300):(54910,12010),(56340,10660):(56520,10660),(57300,10660):(57480,10660),(57020,11000):(57330,10800),(55570,10970):(55330,11080),(56200,11850):(55820,11720),(56200,12550):(55820,12550),(55850,13220):(55750,13220)}
for t in b.GetTracks():
 if t.GetLayer()==k.B_Cu:
  for get,put in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
   xy=tuple(i/1000 for i in get())
   if xy in moves:put(pt(*moves[xy]))
for t in list(b.GetTracks()):
 if isinstance(t,k.PCB_VIA) and tuple(t.GetPosition())==(55800000,14700000):t.SetPosition(pt(54720,16130))
 elif t.GetLayer()==k.B_Cu and tuple(t.GetEnd())==(55800000,14700000):t.SetEnd(pt(54810,15803))
route(k.B_Cu,[(56215,13750),(55750,14215),(55750,14700)])
v2=clone(v);v2.SetPosition(pt(55750,14700));b.Add(v2)
for t in b.GetTracks():
 if t.GetNetname()=="GND":
  if isinstance(t,k.PCB_VIA) and tuple(t.GetPosition())==(54810000,15803000):t.SetPosition(pt(54880,15570))
  elif tuple(t.GetStart())==(54810000,15803000):t.SetStart(pt(54880,15570))
  elif tuple(t.GetEnd())==(54810000,15803000):t.SetEnd(pt(54880,15570))
route(k.In3_Cu,[(55750,14700),(56400,15350),(56400,15450),(57550,16590),(58450,16590)])
v3=clone(v);v3.SetPosition(pt(58450,16590));b.Add(v3)
for t in list(b.GetTracks()):
 if t.GetNetname()=='+3V3_PMU' and tuple(t.GetStart())==(65500000,17200000) and t.GetLayer()==k.B_Cu:
  pts=[(65500,17200),(65500,19354),(64800,19862),(64550,19850),(64180,19615)]
  for a,z in zip(pts,pts[1:]):
   q=clone(t);q.SetStart(pt(*a));q.SetEnd(pt(*z));b.Add(q)
  b.Remove(t)
 elif t.GetNetname()=='+3V3_PMU' and tuple(t.GetStart()) in [(64180000,19020000),(64180000,19615000)] and t.GetLayer()==k.B_Cu:b.Remove(t)
route(k.B_Cu,[(58450,16590),(58450,16800),(58650,17000),(58650,17300),(59300,17950),(64100,17950),(64740,18590),(64720,19225)])
for t in b.GetTracks():
 if t.GetNetname()=="WIFI_REG_ON":
  if isinstance(t,k.PCB_VIA) and tuple(t.GetPosition())==(65200000,20000000):t.SetPosition(pt(65380,20135))
  elif tuple(t.GetStart())==(65200000,20000000):t.SetStart(pt(65380,20135))
  elif tuple(t.GetEnd())==(65200000,20000000):t.SetEnd(pt(65380,20135))
for t in b.GetTracks():
 if t.GetNetname()=="RESET_N":
  if isinstance(t,k.PCB_VIA) and tuple(t.GetPosition())==(64740000,19250000):t.SetPosition(pt(64720,19225))
  elif tuple(t.GetStart())==(64740000,19250000):t.SetStart(pt(64720,19225))
  elif tuple(t.GetEnd())==(64740000,19250000):t.SetEnd(pt(64720,19225))
for t in b.GetTracks():
 if t.GetNetname()=="I2C0_SCL":
  if tuple(t.GetStart())==(64555000,18715000):t.SetStart(pt(64555,18675))
  if tuple(t.GetEnd())==(64555000,18715000):t.SetEnd(pt(64555,18675))
k.ZONE_FILLER(b).Fill(b.Zones())
assert k.SaveBoard(str(dest/p.name),b)
