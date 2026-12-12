from check_c1643_banco import *
q=ROOT/'wifi-varco'/NAME
b=load(q)
t=pcb.PCB_TRACK(b)
t.SetStart(vec((72.35,14.28)))
t.SetEnd(vec((75.64,12.26)))
t.SetLayer(pcb.F_Cu)
t.SetWidth(400000)
t.SetNet(b.FindNet('CHASSIS'))
t.SetUuid(pcb.KIID('6bc68fe4-e283-54a9-b34f-20f3f3868d60'))
b.Add(t)
from uuid import uuid5,NAMESPACE_URL
points=[(75.64,12.26),(76.4,13.02),(76.4,26.98),(75.64,27.74)]
for i,(a,z) in enumerate(zip(points,points[1:])):
 t=pcb.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetLayer(pcb.In3_Cu);t.SetWidth(400000);t.SetNet(b.FindNet("CHASSIS"));t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/j2/shield/"+str(i)))));b.Add(t)
pcb.ZONE_FILLER(b).Fill(b.Zones())
out=ROOT/'j2-schermi'/NAME
out.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):shutil.copyfile(q.parent/nm,out.parent/nm)
assert pcb.SaveBoard(str(out),b)

