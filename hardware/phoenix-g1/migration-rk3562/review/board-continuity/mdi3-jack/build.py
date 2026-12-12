from check_c1643_banco import *
q=ROOT/'j2-schermi'/NAME
b=load(q)
from uuid import uuid5,NAMESPACE_URL
for n,pts in {
'ETH_MDI2_P':[(74.5,25.1),(74.5,24.99),(74.33,24.82),(74.33,23.9),(74.7,23.53),(74.7,21.08),(74.26,20.64),(69.81,20.64)],
'ETH_MDI2_N':[(75,25.1),(75,24.79),(74.885,24.675),(74.885,24.0),(75.14,23.745),(75.14,19.22),(74.18,18.26),(73.45,18.26),(72.35,19.36)],
'ETH_MDI3_P':[(76,25.1),(76,24.79),(76.115,24.675),(76.115,24),(76.95,23.165),(76.95,23.05),(76.75,22.85),(75.99728,22.85),(75.79728,22.65),(75.79728,22.25),(75.99728,22.05),(76.75,22.05),(76.95,21.85),(76.95,21.6),(76.75,21.4),(75.99728,21.4),(75.79728,21.2),(75.79728,20.8),(75.99728,20.6),(76.75,20.6),(76.95,20.4),(76.95,20.25),(73.52,16.82),(72.35,16.82)],
'ETH_MDI3_N':[(76.5,25.1),(76.5,24.9),(77.5,23.9),(77.5,20.18),(72.88,15.56),(69.81,15.56)]
}.items():
 for i,(a,z) in enumerate(zip(pts,pts[1:])):
  t=pcb.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetLayer(pcb.B_Cu);t.SetWidth(200000);t.SetNet(b.FindNet(n));t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/jack/"+n+str(i)))));b.Add(t)
pcb.ZONE_FILLER(b).Fill(b.Zones())
out=ROOT/'mdi3-jack'/NAME
out.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):shutil.copyfile(q.parent/nm,out.parent/nm)
assert pcb.SaveBoard(str(out),b)

