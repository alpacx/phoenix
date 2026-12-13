import pcbnew as k,math,hashlib,json,subprocess
from pathlib import Path
p=Path('/work/hardware/phoenix-g1/migration-rk3562/review/board-continuity/ant-io-sud/phy-joint.kicad_pcb')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='f59cc2e6f24d8c7565785e6119015c03a9cf0fc5b3037d32946b9f0305b29dbb'
b=k.LoadBoard(str(p))
def pt(x,y):return k.VECTOR2I(x*1000,y*1000)
f=b.FindFootprintByReference('R514')
assert not f.IsLocked()
f.Move(pt(65,323))
for t in b.GetTracks():
 for get,put in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
  if tuple(get())==(67550000,30450000):put(pt(67465,30470))
  if tuple(get())==(65790000,30400000):put(pt(65805,30400))
  if tuple(get())==(66350000,30106000):put(pt(66255,30050))
  if tuple(get())==(67160000,31580000):put(pt(67115,32185))
 if tuple(t.GetEnd())==(66340000,30960000):t.SetEnd(pt(66495,31233))
 if tuple(t.GetStart())==(67450000,31050000):t.SetStart(pt(67515,31233))
path=[(65400,30800),(65966,30800),(66216,30608),(67350,30608),(67700,30258),(68850,29540)]
for j,(a,z) in enumerate(zip(path,path[1:])):
 t=k.PCB_TRACK(b)
 t.SetLayer(k.F_Cu)
 t.SetStart(pt(*a))
 t.SetEnd(pt(*z))
 t.SetWidth(200000)
 t.SetNet(b.FindNet('PHY_TXD2'))
 t.SetUuid(k.KIID('da811b27-314e-4951-9af7-34566622362'+str(j)))
 b.Add(t)
v=k.PCB_VIA(b)
v.SetPosition(t.GetEnd())
v.SetWidth(450000)
v.SetDrill(200000)
v.SetLayerPair(k.F_Cu,k.B_Cu)
v.SetNet(t.GetNet())
v.SetUuid(k.KIID("db811b27-314e-4951-9af7-345666223620"))
b.Add(v)
v2=v.Duplicate()
v2.SetPosition(pt(32000,23660))
v2.SetUuid(k.KIID('fb811b27-314e-4951-9af7-345666223620'))
b.Add(v2)
for j,(a,z,l) in enumerate([((33230,23030),(32000,23660),k.F_Cu)]):
 t=k.PCB_TRACK(b)
 t.SetLayer(l)
 t.SetStart(pt(*a))
 t.SetEnd(pt(*z))
 t.SetWidth(200000)
 t.SetNet(b.FindNet('PHY_TXD2'))
 t.SetUuid(k.KIID('ea811b27-314e-4951-9af7-34566622362'+str(j)))
 b.Add(t)
for t in b.GetTracks():
 if t.GetNetname()=='+3V3_IO':
  for get,put in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
   if tuple(get())==(29400000,28875000):put(pt(29660,28875))
   if tuple(get())==(29400000,29875000):put(pt(29660,29615))
for j,pos in enumerate([(32500,25600),(29095,28700)]):
 u=v.Duplicate()
 u.SetPosition(pt(*pos))
 u.SetUuid(k.KIID('af811b27-314e-4951-9af7-345666223620') if not j else k.KIID('af811b27-314e-4951-9af7-345666223621'))
 b.Add(u)
import uuid
for l,path in [(k.In2_Cu,[(32000,23660),(32575,24235),(32575,25525),(32500,25600)]),(k.In3_Cu,[(32500,25600),(32375,25725),(31400,25725),(31125,26000),(31125,27260),(30840,27545),(30840,28060),(30475,28425),(29370,28425),(29095,28700)])]:
 for a,z in zip(path,path[1:]):
  t=k.PCB_TRACK(b)
  t.SetLayer(l)
  t.SetStart(pt(*a))
  t.SetEnd(pt(*z))
  t.SetWidth(200000)
  t.SetNet(v.GetNet())
  t.SetUuid(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,str((a,z))))))
  b.Add(t)
u=v.Duplicate()
u.SetPosition(pt(30925,30400))
u.SetUuid(k.KIID('af811b27-314e-4951-9af7-345666223622'))
b.Add(u)
path=[(29095,28700),(30400,28700),(30650,28950),(30650,29600),(30925,29875),(30925,30400)]
for a,z in zip(path,path[1:]):
 t=k.PCB_TRACK(b)
 t.SetLayer(k.B_Cu)
 t.SetStart(pt(*a))
 t.SetEnd(pt(*z))
 t.SetWidth(200000)
 t.SetNet(v.GetNet())
 t.SetUuid(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,str((a,z))))))
 b.Add(t)

path=[(68400, 37200), (66000, 37200), (65300, 37500), (64600, 37635), (62400, 37635), (61965, 37200), (59200, 37200)]
for t in b.GetTracks():
 for a,z in [((68360,31200),(68490,31200)),((69350,30980),(69025,30760)),((66407,32014),(66407,32014)),((66900,34380),(66650,34235)),((67700,31900),(67525,31806))]:
  if isinstance(t,k.PCB_VIA):
   if tuple(t.GetPosition())==tuple(pt(*a)):t.SetPosition(pt(*z))
  else:
   if tuple(t.GetStart())==tuple(pt(*a)):t.SetStart(pt(*z))
   if tuple(t.GetEnd())==tuple(pt(*a)):t.SetEnd(pt(67380,32030) if a==(67700,31900) else pt(*z))
t=next(t for t in b.GetTracks() if tuple(t.GetStart())==(68400000,37200000) and tuple(t.GetEnd())==(59200000,37200000))
for j,(a,z) in enumerate(zip(path,path[1:])):
 u=t if not j else t.Duplicate()
 u.SetStart(pt(*a))
 u.SetEnd(pt(*z))
 if j:
  u.SetUuid(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,str((a,z))))))
  b.Add(u)

r=[(30925, 30400, 0), (33125, 31550, 0), (34475, 31550, 0), (34600, 31525, 0), (34775, 31425, 0), (37575, 31325, 0), (37700, 31350, 0), (37775, 31375, 0), (37900, 31450, 0), (38050, 31625, 0), (38100, 31750, 0), (38125, 31800, 0), (40400, 32650, 0), (41400, 32650, 0), (41475, 32625, 0), (41575, 32575, 0), (41775, 32375, 0), (43350, 32350, 0), (43475, 32375, 0), (43575, 32425, 0), (43750, 32600, 0), (43800, 32675, 0), (44075, 32825, 0), (44350, 32975, 0), (44625, 33125, 0), (44900, 33275, 0), (45175, 33425, 0), (45300, 33500, 0), (45450, 33575, 0), (45575, 33650, 0), (45725, 33725, 0), (45900, 33825, 0), (46100, 33925, 0), (46375, 34075, 0), (46500, 34150, 0), (46650, 34225, 0), (46775, 34300, 0), (46925, 34375, 0), (47100, 34475, 0), (47300, 34575, 0), (47575, 34725, 0), (47700, 34800, 0), (47850, 34875, 0), (47975, 34950, 0), (48125, 35025, 0), (48300, 35125, 0), (48500, 35225, 0), (48775, 35375, 0), (48900, 35450, 0), (49050, 35525, 0), (49175, 35600, 0), (49325, 35675, 0), (49500, 35775, 0), (49700, 35875, 0), (49975, 36025, 0), (50100, 36100, 0), (50250, 36175, 0), (50375, 36250, 0), (50525, 36325, 0), (55525, 36425, 0), (55525, 36425, 1), (56825, 36150, 1), (58900, 36150, 1), (59025, 36175, 1), (59125, 36225, 1), (59300, 36400, 1), (59350, 36475, 1), (59375, 36600, 1), (59400, 36725, 1), (62025, 36775, 1), (62125, 36800, 1), (62250, 36875, 1), (62650, 37200, 1), (62950, 37200, 1), (63800, 37175, 1), (63975, 37075, 1), (65100, 36950, 1), (65250, 36925, 1), (65350, 36900, 1), (65425, 36875, 1), (65625, 36775, 1), (65850, 36550, 1), (65925, 36450, 1), (65975, 36375, 1), (66000, 36300, 1), (66025, 36250, 1), (66050, 36175, 1), (66075, 36100, 1), (66100, 35925, 1), (66875, 35125, 1), (67075, 35025, 1), (67075, 35025, 3), (67225, 34450, 3), (67250, 34375, 3), (67275, 34200, 3), (67575, 32675, 3), (67890, 32300, 3), (68100, 32075, 3), (68155, 31940, 3), (68205, 31795, 3), (68155, 31640, 3), (68070, 31520, 3), (67945, 31345, 3), (67775, 31200, 3), (67800, 29950, 3), (67825, 29550, 3), (68850, 29540, 3)]
for (x,y,l),(xx,yy,ll) in zip(r,r[1:]):
 if l!=ll:
  u=v.Duplicate()
  u.SetPosition(pt(x,y))
 else:
  u=k.PCB_TRACK(b)
  u.SetLayer([k.In2_Cu,k.In3_Cu,k.F_Cu,k.B_Cu][l])
  u.SetStart(pt(x,y));u.SetEnd(pt(xx,yy))
  u.SetWidth(200000)
  u.SetNet(v.GetNet())
 u.SetUuid(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,str((x,y,l,xx,yy,ll))))))
 b.Add(u)
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
import shutil
dest=p.parent.parent/'txd2-pmu'
dest.mkdir()
for name in ['phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table']:shutil.copyfile(p.parent/name,dest/name)
assert k.SaveBoard(str(dest/p.name),b)
