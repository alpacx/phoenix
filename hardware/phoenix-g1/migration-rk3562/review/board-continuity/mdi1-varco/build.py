from check_c1643_banco import *
q=ROOT/'mdi3-jack'/NAME
b=load(q)
from uuid import uuid5,NAMESPACE_URL
for t in list(b.GetTracks()):
 if not isinstance(t,pcb.PCB_VIA) and t.GetNetname()=='GND' and xy(t.GetStart()) in [(66,36.25),(66,35.45),(66,34.62),(66,35.078107)]:b.Delete(t)
f=next(x for x in b.GetFootprints() if x.GetReference()=='U22')
f.Flip(f.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
f.SetOrientation(b.FindFootprintByReference('U23').GetOrientation())
f.SetPosition(vec((72.4,26.52)))
for p in f.Pads(): print(p.GetNumber(),xy(p.GetPosition()))
c=b.FindFootprintByReference('C2002');c.Rotate(c.GetPosition(),pcb.EDA_ANGLE(180,pcb.DEGREES_T));c.Move(vec((-2.18,1.54)))
for t in list(b.GetTracks()):
 if isinstance(t,pcb.PCB_VIA) or t.GetLayer()!=pcb.B_Cu:continue
 x,y=xy(t.GetStart())
 if t.GetNetname()=='GND' and 71<=x<=73.56 and 23<=y<=27.5:b.Delete(t)
 elif t.GetNetname()=='WIFI_VBAT' and x>=71 and y>=26 and y<27:b.Delete(t)
for j,(n,pts) in enumerate([
 ('GND',[(72.4,26.12),(72.4,27.7),(72.21,27.89),(71.5,27.89)]),("GND",[(71.5,27.89),(70.65,27.89),(70.30,27.54)]),
 ('WIFI_VBAT',[(68.6,26.9),(68.7,26.9),(69.34,27.54)]),
 ('ETH_MDI0_P',[(71.4,26.12),(71.4,25.12),(70.93,24.65),(69.71,24.65),(69.51,24.45),(69.71,24.25),(70.77,24.25),(70.97,24.05),(70.97,23.82),(71.17,23.62),(71.4,23.62),(71.6,23.82),(71.6,24.24),(71.8,24.44),(72.35,24.44)]),
 ('ETH_MDI0_N',[(71.9,26.12),(71.9,25.68),(72.06,25.52),(72.99,25.52),(73.5,25.01),(73.5,23.91),(72.77,23.18),(69.81,23.18)])
]):
 for i,(a,z) in enumerate(zip(pts,pts[1:])):
  t=pcb.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetLayer(pcb.B_Cu);t.SetWidth(400000 if n=='WIFI_VBAT' else 300000 if n=='GND' else 200000);t.SetNet(b.FindNet(n));t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/"+n+str(j)+str(i)))));b.Add(t)
for t in b.GetTracks():
 for a,z in [((71.5,27.5),(71.5,27.89)),((72.2,28.),(72.12,28.48))]:
  if isinstance(t,pcb.PCB_VIA):
   if xy(t.GetPosition())==a:t.SetPosition(vec(z))
  else:
   if xy(t.GetStart())==a:t.SetStart(vec(z))
   if xy(t.GetEnd())==a:t.SetEnd(vec(z))
for t in b.GetTracks():
 if t.GetNetname()=="WIFI_REG_ON" and xy(t.GetStart())==(73.6,32.2):
  t.SetEnd(vec((72.12,29.45)))
  u=pcb.PCB_TRACK(b);u.SetNet(t.GetNet());u.SetLayer(t.GetLayer());u.SetWidth(t.GetWidth());u.SetStart(t.GetEnd());u.SetEnd(vec((72.12,28.48)));u.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/reg"))));b.Add(u);break
for t in b.GetTracks():
 if t.GetNetname()=="WIFI_HOST_WAKE" and xy(t.GetStart())==(73.4,29.5) and t.GetLayer()==pcb.In3_Cu:
  z=vec(xy(t.GetEnd()));t.SetEnd(vec((72.0,29.25)))
  u=pcb.PCB_TRACK(b);u.SetNet(t.GetNet());u.SetLayer(t.GetLayer());u.SetWidth(t.GetWidth());u.SetStart(t.GetEnd());u.SetEnd(z);u.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/wake"))));b.Add(u);break
b.FindFootprintByReference("U22").Move(vec((.18,0)))
for t in list(b.GetTracks()):
 if t.GetNetname()=="ETH_MDI0_N":b.Delete(t)
 elif xy(t.GetStart())==(72.4,26.12):t.SetStart(vec((72.58,26.12)));t.SetEnd(vec((72.58,27.7)))
 elif xy(t.GetStart())==(72.4,27.7):t.SetStart(vec((72.58,27.7)))
 elif xy(t.GetStart())==(71.4,26.12):t.SetStart(vec((71.58,26.12)));t.SetEnd(vec((71.58,25.12)))
 elif xy(t.GetStart())==(71.4,25.12):t.SetStart(vec((71.58,25.12)))
for n,pts in {
'ETH_MDI0_N':[(72.08,26.12),(72.08,25.68),(72.24,25.52),(72.57,25.52),(72.94,25.36),(73.275,25.018),(73.44,24.675),(73.44,23.91),(72.71,23.18),(69.81,23.18)],
'ETH_MDI1_P':[(73.08,26.12),(73.08,25.798),(73.915,24.963),(73.915,23.1),(72.715,21.9),(72.35,21.9)],
}.items():
 for i,(a,z) in enumerate(zip(pts,pts[1:])):
  t=pcb.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetLayer(pcb.B_Cu);t.SetWidth(200000);t.SetNet(b.FindNet(n));t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/mdi1/"+n+str(i)))));b.Add(t)
pcb.ZONE_FILLER(b).Fill(b.Zones())
out=ROOT/'mdi1-varco'/NAME
out.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):shutil.copyfile(q.parent/nm,out.parent/nm)
assert pcb.SaveBoard(str(out),b)

