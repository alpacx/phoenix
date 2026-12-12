from check_c1643_banco import *
q=ROOT/'mdi1-varco'/NAME
b=load(q)
from uuid import uuid5,NAMESPACE_URL
for t in list(b.GetTracks()):
 if t.GetNetname()=="ETH_MDI1_P" and xy(t.GetStart()) in [(73.915,23.1),(72.715,21.9)]:b.Delete(t)
path=[(73.915,23.1),(73.55,22.735),(71.2,22.735),(70.99,22.525),(70.99,21.25),(71.18,21.06),(72.87,21.06),(73.07,21.26),(73.07,21.50),(72.67,21.9),(72.35,21.9)]
for i,(a,z) in enumerate(zip(path,path[1:])):
 t=pcb.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetLayer(pcb.B_Cu);t.SetWidth(200000);t.SetNet(b.FindNet("ETH_MDI1_P"));t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/tune/"+str(i)))));b.Add(t)
n="ETH_MDI1_N"
for t in b.GetTracks():
 if t.GetNetname()=="EXP_I2C_SDA" and xy(t.GetStart())==(74.7,21.4):
  z=vec(xy(t.GetEnd()));t.SetEnd(vec((74.85,26.51)))
  u=pcb.PCB_TRACK(b);u.SetNet(t.GetNet());u.SetLayer(t.GetLayer());u.SetWidth(t.GetWidth());u.SetStart(t.GetEnd());u.SetEnd(vec((74.05,27.51)));u.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/sda"))));b.Add(u)
  a=pcb.PCB_TRACK(b);a.SetNet(t.GetNet());a.SetLayer(t.GetLayer());a.SetWidth(t.GetWidth());a.SetStart(u.GetEnd());a.SetEnd(z);a.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/sda2"))));b.Add(a);break
site=(74.12,26.53)
for layer,path in [(pcb.B_Cu,[(73.58,26.12),(73.71,26.12),site]),(pcb.In3_Cu,[site,(73.48,21.6),(73.3,21.25),(73,20.98),(71.74,20.26),(71.5,20.04),(69.81,18.1)])]:
 for i,(a,z) in enumerate(zip(path,path[1:])):
  t=pcb.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetLayer(layer);t.SetWidth(200000);t.SetNet(b.FindNet(n));t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/n/"+str(layer)+str(i)))));b.Add(t)
v=pcb.PCB_VIA(b);v.SetWidth(450000);v.SetDrill(200000);v.SetPosition(vec(site));v.SetNet(b.FindNet(n));v.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/u22/mdi1n"))));b.Add(v)
pcb.ZONE_FILLER(b).Fill(b.Zones())
out=ROOT/'mdi1-in3'/NAME
out.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):shutil.copyfile(q.parent/nm,out.parent/nm)
assert pcb.SaveBoard(str(out),b)

