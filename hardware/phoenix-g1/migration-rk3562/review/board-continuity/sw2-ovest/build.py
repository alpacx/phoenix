from uuid import uuid5,NAMESPACE_URL
def ident(t,key):t.SetUuid(k.KIID(str(uuid5(NAMESPACE_URL,"phoenix/sw2-ovest/"+key))))
from check_c1643_banco import *
import pcbnew as k
b=load(ROOT/"gpu-load"/NAME)
def pt(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
b.FindFootprintByReference('C421').Move(pt(0,.17))
b.FindFootprintByReference("C422").Move(pt(0,.18))
c=b.FindFootprintByReference("C445");c.SetOrientationDegrees(0);c.SetPosition(pt(53.6,7.72))
b.FindFootprintByReference("R8006").Move(pt(0,.35))
for t in list(b.GetTracks()):
 a,z=xy(t.GetStart()),xy(t.GetEnd())
 if t.GetLayer()==2 and z==(51.081,8.7915):t.SetEnd(pt(51.425,9.55))
 if t.GetLayer()==2 and a in [(56.35,3.25),(57.3,2.3),(56.3,4.36),(56.3,3.25),(56.82,7.17),(56.4,7.35),(56.4,7.45),(53.,8.3),(53.,9.98)]:b.Delete(t);continue
 if t.GetLayer()==2 and z==(56.82,7.17):b.Delete(t);continue
 if t.GetNetname()=="VCCA_1V8" and (t.GetLayer()==8 and 6.8<=a[1]<=8.3 and 55.5<a[0]<56.2 or a==(55.6,8.69)):
  b.Delete(t);continue
 if t.GetNetname()=='RECOVERY_ADC':
  if isinstance(t,k.PCB_VIA) and a==(54.59,12.88):t.SetPosition(pt(51.18,11.38))
  elif t.GetLayer()==0 and a[0]>=51.54 and 12.7<a[1]<13.3:b.Delete(t);continue
  elif z==(54.59,12.88):b.Delete(t);continue
 if t.GetNetname()=='+3V3_SYS' and a==(56.59,9.35):t.SetStart(pt(56.2,9.39))
 if t.GetNetname()=="+3V3_SYS" and a==(55.85,9.35):t.SetStart(pt(55.85,9.56))
 if t.GetNetname()=="+3V3_SYS" and z==(55.85,9.35):t.SetEnd(pt(55.85,9.56))
paths=[("+1V8_SYS",2,400000,[(51.7,8.3),(52.65,7.72)]),("GND",2,300000,[(53.,9.98),(53.58,8.63),(54.55,7.85)]),("VCCA_1V8",2,300000,[(55.56,6.84),(56.14,7.19),(56.14,7.78),(55.57,8.35),(55.57,10.97)]),('RECOVERY_ADC',0,200000,[(51.54,13.28),(51.18,13.12),(51.18,11.38)]),
('RECOVERY_ADC',2,200000,[(51.18,11.38),(52.47,11.38),(53.39,12.3)]),
('PMIC_SW2',0,200000,[(56.13,9),(55.99,9),(55.55,8.56),(52.31,8.56),(51.56,9.4),(51.56,10.76),(51.78,10.98),(51.78,12.31),(52.3,12.83),(52.3,14)])]
for n,l,width,path in paths:
 for i,(a,z) in enumerate(zip(path,path[1:])):
  t=k.PCB_TRACK(b);t.SetLayer(l);t.SetWidth(width);t.SetStart(pt(*a));t.SetEnd(pt(*z));t.SetNet(b.FindNet(n));ident(t,n+str(l)+'-'+str(i));b.Add(t)
q=ROOT/'gpu-load'/NAME
pcb.ZONE_FILLER(b).Fill(b.Zones())
out=ROOT/'sw2-ovest'/NAME
out.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):shutil.copyfile(q.parent/nm,out.parent/nm)
assert pcb.SaveBoard(str(out),b)
