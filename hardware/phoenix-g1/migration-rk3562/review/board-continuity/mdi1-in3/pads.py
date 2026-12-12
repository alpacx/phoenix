from check_c1643_banco import *
p=ROOT/'mdi1-in3'/NAME
b=load(p)
assert len({uid(t) for t in b.GetTracks()})==len(b.GetTracks())
out={}
for ref in ['U22','U23','C2002']:
 f=b.FindFootprintByReference(ref)
 for pad in f.Pads():
  x,y=xy(pad.GetPosition());box=pad.GetBoundingBox()
  gaps=[]
  for via in [*b.GetTracks(),*b.GetPads()]:
   if isinstance(via,pcb.PCB_VIA): diameter=via.GetDrillValue()
   elif isinstance(via,pcb.PAD):diameter=max(via.GetDrillSize().x,via.GetDrillSize().y)
   else:continue
   if not diameter:continue
   u,v=xy(via.GetPosition())
   gap=math.hypot(max(0,abs(u-x)-box.GetWidth()/2e6),max(0,abs(v-y)-box.GetHeight()/2e6))-diameter/2e6
   gaps.append((round(gap-(.10 if via.GetNetname()==pad.GetNetname() else .25),6),uid(via)))
  sh=shadow(pad,pcb.B_Cu);sh.BooleanSubtract(reference(b,pcb.In4_Cu))
  out[ref+'.'+pad.GetNumber()]=dict(at=[x,y],hole_residual_mm=min(gaps),outside_ref_mm2=sh.Area()/1e12)
save(p.parent/'pads.json',out)
assert all(x['hole_residual_mm'][0]>0 and x['outside_ref_mm2']==0 for x in out.values())
