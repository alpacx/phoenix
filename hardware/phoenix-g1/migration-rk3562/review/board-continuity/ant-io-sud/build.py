import pcbnew as k,math,hashlib,json,subprocess
from pathlib import Path
p=Path('/work/hardware/phoenix-g1/migration-rk3562/review/board-continuity/rf-u25-est/phy-joint.kicad_pcb')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='c57002d1612dcbe18d3a95fa869db6b921c338a7617b9b7883bab64962406335'
b=k.LoadBoard(str(p))
def pt(x,y):return k.VECTOR2I(x*1000,y*1000)
n=b.FindNet('WIFI_ANT')
for t in list(b.GetTracks()):
 u=t.m_Uuid.AsString()[:8]
 if u=="35bdb89a":t.SetEnd(pt(53470,16150))
 if u=="99ea46d8":t.SetStart(pt(53470,16150))
 if u=="345674e5":t.SetStart(pt(53250,16525))
 if u=="99ea46d8":t.SetEnd(pt(53250,16525))
 for a,z in [((54330,15150),(54417,15150)),((54000,16200),(53760,16200)),((54000,16505),(53900,16505)),((53540,16180),(53250,16180)),((53230,16720),(53230,16720))]:
  if t.GetLayer()==8 and tuple(t.GetStart())==tuple(pt(*a)):t.SetStart(pt(*z))
  if t.GetLayer()==8 and tuple(t.GetEnd())==tuple(pt(*a)):t.SetEnd(pt(*z))
 if u in '38ad499a 7505f5d8 c8117ff8 ce60e17b dc834d3a e4718e1d'.split():b.Delete(t)
 if u=="09aad864":t.SetPosition(pt(54345,16190));t.SetWidth(450000);t.SetDrill(200000)
 if u=='d9673ec2':t.SetPosition(pt(54815,16190));t.SetWidth(450000);t.SetDrill(200000)
 if u=='a80ce997':t.SetEnd(pt(54345,16190))
 if u=='4adc47ce':t.SetEnd(pt(54345,16190))
 if u=="e9abcf87":
  a=pt(53250,16180);t.SetStart(pt(53850,15300));q=k.PCB_TRACK(b);q.SetLayer(8);q.SetStart(a);q.SetEnd(pt(53850,15300));q.SetWidth(200000);q.SetNet(t.GetNet());q.SetUuid(k.KIID("a78129e5-377e-4c6b-acd7-c8e14dc46b1b"));b.Add(q)
for i,(a,z) in enumerate([((55800,15500),(57000,15200)),((54345,16190),(54815,16190))]):
 t=k.PCB_TRACK(b);t.SetLayer(2);t.SetWidth(300000);t.SetStart(pt(*a));t.SetEnd(pt(*z));t.SetNet(b.FindNet('GND'));t.SetUuid(k.KIID('da811b27-314e-4951-9af7-34566622353'+str(i)));b.Add(t)

for t in list(b.GetTracks()):
 if t.GetNetname()!='RESET_N':continue
 if isinstance(t,k.PCB_VIA):
  if t.GetPosition()==pt(55750,14700):t.SetPosition(pt(56060,14630))
 elif t.GetStart()==pt(55750,14700):t.SetStart(pt(56060,14630))
 elif t.GetEnd()==pt(55750,14700):t.SetEnd(pt(56060,14630));t.SetStart(pt(56215,14215))
 elif t.GetEnd()==pt(55750,14215):t.SetEnd(pt(56215,14215))
for t in list(b.GetTracks()):
 changes={}
 if t.GetNetname()=="+3V3_SYS" and t.GetLayer()==0:changes={(57160,13960):(57330,13960)}
 if t.GetNetname()=="GND":changes={(57000,15200):(57172,15170)}
 if t.GetNetname()=="+1V1_LPDDR4":changes={(54999,14745):(54920,14745)}
 if t.GetNetname()=='VDD_CPU' and t.GetLayer()==0:changes={(56220,14250):(56630,14210),(56420,14450):(56770,14660),(56420,15010):(56370,15230)}
 if t.m_Uuid.AsString().startswith("d32077d4"):
  t.SetEnd(pt(56554,15030));q=k.PCB_TRACK(b);q.SetStart(pt(56554,15030));q.SetEnd(pt(56370,15230));q.SetLayer(0);q.SetNet(t.GetNet());q.SetWidth(400000);q.SetUuid(k.KIID("da811b27-314e-4951-9af7-345666223599"));b.Add(q)
 for a,z in changes.items():
  if isinstance(t,k.PCB_VIA):
   if t.GetPosition()==pt(*a):t.SetPosition(pt(*z))
  else:
   if t.GetStart()==pt(*a):t.SetStart(pt(*z))
   if t.GetEnd()==pt(*a):t.SetEnd(pt(*z))
paths={8:[(54813,15530),(55530,15200),(55530,14400),(55980,13950),(57000,13950),(57850,14800),(59130,14800),(59130,16480)]}
for i,pos in enumerate([paths[8][0],paths[8][-1],(68250,17970)]):
 v=k.PCB_VIA(b);v.SetPosition(pt(*pos));v.SetWidth(450000);v.SetDrill(200000);v.SetNet(n);v.SetUuid(k.KIID('da811b27-314e-4951-9af7-34566622351'+str(i)));b.Add(v)

paths[6]=[(59130,16480),(59600,15950),(65600,15950),(68250,17970)]
paths[0]=[(67720,17510),(68250,17970)]
for t in list(b.GetTracks()):
 u=t.m_Uuid.AsString()[:8]
 if u in ['227f26b1','4b02eb96','0de075f1']: b.Delete(t)
 if u=='92496bdc':
  line=[(57300,16800),(57300,17550),(57900,17900),(59700,17900),(60800,16500),(65500,16500),(66400,17200),(67900,19200)]
  t.SetStart(pt(*line[0]));t.SetEnd(pt(*line[1]))
  for j,(a,z) in enumerate(zip(line[1:],line[2:])):
   q=k.PCB_TRACK(b);q.SetStart(pt(*a));q.SetEnd(pt(*z));q.SetLayer(6);q.SetWidth(250000);q.SetNet(t.GetNet());q.SetUuid(k.KIID('da811b27-314e-4951-9af7-34566622358'+str(j)));b.Add(q)
segments=[(l,a,z) for l,path in paths.items() for a,z in zip(path,path[1:])]
segments.extend([(0,(53000,19025),(53000,16400)),(0,(53000,16400),(53830,15530)),(0,(53830,15530),(54813,15530))])
for i,(l,a,z) in enumerate(segments):
 t=k.PCB_TRACK(b);t.SetLayer(l);t.SetWidth(200000);t.SetStart(pt(*a));t.SetEnd(pt(*z));t.SetNet(n);t.SetUuid(k.KIID('da811b27-314e-4951-9af7-34566622'+str(4000+i)));b.Add(t)
k.ZONE_FILLER(b).Fill(b.Zones())
import shutil
dest=p.parent.parent/'ant-io-sud'
dest.mkdir()
for name in ['phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table']:shutil.copyfile(p.parent/name,dest/name)
assert k.SaveBoard(str(dest/p.name),b)
