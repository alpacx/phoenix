from check_c1643_banco import *
b=load(ROOT/'j2-schermi'/NAME)
layers=[pcb.F_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.B_Cu]
for t in b.GetTracks():
 if t.GetNetname()!='CHASSIS':continue
 s=shadow(t,t.GetLayer())
 for o in [*b.GetTracks(),*b.GetPads()]:
  if o.GetNetname()=='CHASSIS' or not t.GetBoundingBox().Intersects(o.GetBoundingBox()):continue
  for l in layers:
   if not o.IsOnLayer(l):continue
   sh=shadow(o,l);sh.BooleanIntersection(s)
   if sh.Area():
    area=sh.Area()/1e12
    if l in (pcb.B_Cu,pcb.F_Cu):sh.BooleanSubtract(reference(b,pcb.In4_Cu if l==pcb.B_Cu else pcb.In1_Cu))
    print(b.GetLayerName(t.GetLayer()),uid(t),o.GetNetname(),b.GetLayerName(l),uid(o),area,sh.Area()/1e12)
