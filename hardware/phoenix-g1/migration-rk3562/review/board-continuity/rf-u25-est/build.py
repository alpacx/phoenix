import pcbnew as k,math,hashlib,json,subprocess
from pathlib import Path
p=Path('/work/hardware/phoenix-g1/migration-rk3562/review/board-continuity/reset-u4-est/phy-joint.kicad_pcb')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='163651df8a3e7eb78a0bee3e34e0523e62751ed36b584f22b50ad5a2dadd9cf7'
b=k.LoadBoard(str(p))
def pt(x,y):return k.VECTOR2I(x*1000,y*1000)
f=b.FindFootprintByReference('R2001')
f.SetOrientationDegrees(-90)
f.SetPosition(pt(67720,17000))
for t in b.GetTracks():
 for get,setp in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
  if get()==pt(68300,17300):setp(pt(68600,17300))
n=b.FindNet('WIFI_RF')
v=k.PCB_VIA(b);v.SetPosition(pt(68460,16400));v.SetWidth(450000);v.SetDrill(200000);v.SetNet(n);v.SetUuid(k.KIID('da811b27-314e-4951-9af7-345666223410'));b.Add(v)
for i,(l,a,z) in enumerate([(k.B_Cu,(67188,16400),(68460,16400)),(k.F_Cu,(68460,16400),(67720,16490))]):
 t=k.PCB_TRACK(b);t.SetLayer(l);t.SetWidth(200000);t.SetStart(pt(*a));t.SetEnd(pt(*z));t.SetNet(n);t.SetUuid(k.KIID('da811b27-314e-4951-9af7-34566622342'+str(i)));b.Add(t)
k.ZONE_FILLER(b).Fill(b.Zones())
import shutil
dest=p.parent.parent/'rf-u25-est'
dest.mkdir()
for name in ['phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table']:shutil.copyfile(p.parent/name,dest/name)
assert k.SaveBoard(str(dest/p.name),b)
