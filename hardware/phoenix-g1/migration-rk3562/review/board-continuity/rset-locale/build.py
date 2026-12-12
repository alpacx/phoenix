from uuid import uuid5,NAMESPACE_URL
def ident(t,key):t.SetUuid(k.KIID(str(uuid5(NAMESPACE_URL,"phoenix/rset-locale/"+key))))
from check_c1643_banco import *
import pcbnew as k
b=load(ROOT/"mdio-est"/NAME)
def pt(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
r=b.FindFootprintByReference('R513')
r.Flip(r.GetPosition(),k.FLIP_DIRECTION_TOP_BOTTOM)
r.SetOrientationDegrees(0);r.SetPosition(pt(61.03,32.62))
c=b.FindFootprintByReference('C522');c.SetPosition(pt(63.29,33.94))
h=b.FindFootprintByReference("R527");h.SetPosition(h.GetPosition()+pt(-0.15,-0.16))
for t in list(b.GetTracks()):
 a=xy(t.GetStart());n=t.GetNetname()
 if a==(57.365001,31.275):t.SetStart(pt(57.365001,30.715))
 if n=="PHY_CFG_LDO1" and 58.2<a[0]<59 and 30.7<a[1]<33.3:b.Delete(t);continue
 if n=='GND' and a in [(67.01,25.5),(67.,25.5),(67.15,25.65),(67.3,25.65)]:b.Delete(t)
 elif a==(61.3,32.58):t.SetStart(pt(63.29,34.42))
 elif a==(59.94,32.06) and isinstance(t,k.PCB_VIA):t.SetPosition(pt(59.745,32.06))
 elif a==(59.94,32.06):t.SetStart(pt(59.745,32.06));t.SetEnd(pt(61.3,31.62))
 elif a==(60.17,32.) or a==(60.11,32.06):b.Delete(t)
 elif a==(60.6,32.):t.SetEnd(pt(60.04,32))
 elif n=="GND" and a in [(58.85,32.1),(58.85,31.625)] and isinstance(t,k.PCB_VIA):t.SetPosition(pt(58.677,32.245) if a[1]==32.1 else pt(58.82,31.453))
 elif n=="GND" and a==(58.85,32.1):t.SetStart(pt(58.64,32.245));t.SetEnd(pt(58.61,31.75)) if t.GetLayer()==0 else t.SetEnd(pt(58.68,33.08))
 elif n=="GND" and a==(58.75,32.2):b.Delete(t)
 elif n=="GND" and a==(58.,32.2):t.SetEnd(pt(58.64,32.245))
 elif a==(59.41,31.555):t.SetStart(pt(59.397,31.545));t.SetEnd(pt(59.217,31.842))
 elif a==(60.1,31.555):t.SetEnd(pt(59.397,31.545))
 elif a==(59.41,32.6):t.SetStart(pt(59.215,32.6))
 elif a==(59.875,31.) and not isinstance(t,k.PCB_VIA):
  if t.GetLayer()==k.B_Cu:t.SetEnd(pt(59.397,31.543))
 elif a==(59.39,31.525):t.SetStart(pt(59.397,31.543));t.SetEnd(pt(59.205,31.829))
 elif a==(60.3,32.86):t.SetStart(pt(60.55,32.89))
 elif n=='PHY_XIN' and a in [(59.39,32.6),(59.95,33.2),(61.25,33.2)]:b.Delete(t)
v=k.PCB_VIA(b);v.SetPosition(pt(59.84,32.74));v.SetWidth(450000);v.SetDrill(200000);v.SetNet(b.FindNet('PHY_RSET'));ident(v,'rset');b.Add(v)
paths=[("GND",0,300000,[(58.61,31.75),(58.82,31.453)]),("PHY_XOUT",0,200000,[(59.217,31.842),(59.215,32.6)]),("PHY_CFG_LDO1",k.In2_Cu,200000,[(58.915,30.775),(58.51,30.995),(58.11,31.44),(58.11,32.94),(58.25,33.3)]),("GND",k.B_Cu,300000,[(58.68,33.08),(59.14,33.9)]),("+1V0_PHY",0,200000,[(60.04,32),(59.745,32.06)]),("PHY_RSET",0,200000,[(60.6,32.4),(60.2,32.4),(60.12,32.445),(60.02,32.535),(59.84,32.74)]),('PHY_RSET',k.B_Cu,200000,[(59.84,32.74),(60.52,32.62)]),('GND',k.B_Cu,200000,[(61.54,32.62),(61.9,32.98),(63.29,34.42)]),('PHY_XIN',k.B_Cu,200000,[(59.205,31.829),(59.205,32.87),(59.61,33.28),(61.05,33.28),(61.25,33.43),(61.25,34.825)])]
for j,(n,l,width,path) in enumerate(paths):
 for i,(a,z) in enumerate(zip(path,path[1:])):
  t=k.PCB_TRACK(b);t.SetLayer(l);t.SetWidth(width);t.SetStart(pt(*a));t.SetEnd(pt(*z));t.SetNet(b.FindNet(n));ident(t,str(j)+n+str(l)+'-'+str(i));b.Add(t)
q=ROOT/'mdio-est'/NAME
pcb.ZONE_FILLER(b).Fill(b.Zones())
out=ROOT/'rset-locale'/NAME
out.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):shutil.copyfile(q.parent/nm,out.parent/nm)
assert pcb.SaveBoard(str(out),b)
