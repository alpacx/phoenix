from check_c1643_banco import *
p=ROOT/"rset-locale"/NAME
q=ROOT/"wifi-varco"/NAME
assert sha(p)=="58492d32f38ec50e78db81fa676b3b780312a79972298e248ecc2e7f51f63171"
b=load(p)
v=pcb.PCB_VIA(b)
v.SetWidth(450000)
v.SetDrill(200000)
v.SetPosition(vec((59.9,26.53)))
v.SetNet(b.FindNet('WIFI_D1'))
v.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/d1-via/U25'))))
b.Add(v)
old={uid(t)[:8]:t for t in b.GetTracks()}
for key in ('57e72235','661062cc'):b.Delete(old[key])
def route(n,l,w,points,key):
    for i,(start,end) in enumerate(zip(points,points[1:])):
        t=pcb.PCB_TRACK(b)
        t.SetLayer(l)
        t.SetWidth(round(w*1e6))
        t.SetNet(b.FindNet(n))
        t.SetStart(vec(start))
        t.SetEnd(vec(end))
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/d1/'+key+str(i)))))
        b.Add(t)
route('+5V_MAIN',pcb.In2_Cu,.8,[(60.125,24.525),(60.06875,25.06875)],'5v-start')
route('+5V_MAIN',pcb.In2_Cu,.8,[(60.06875,25.06875),(58.3,27.06),(57.06,31.86),(56.94,32.06),(56.9,32.1)],'5v')
route('WIFI_D1',pcb.B_Cu,.2,[(59.7,25.6875),(59.9,26.53)],'module')
q.parent.mkdir(exist_ok=True)
for t in list(b.GetTracks()):
 x,y=xy(t.GetStart())
 if (x,y)==(51.7,27.55):t.SetEnd(vec((51.7,24.6)))
 for src,dst in [((56.,26.45),(56.134,26.555)),((54.61,26.675),(54.59,26.69)),((55.11,27.05),(55.018,27.045))]:
  if (x,y)==src:
   if isinstance(t,pcb.PCB_VIA):t.SetPosition(vec(dst))
   else:t.SetStart(vec(dst))
  elif xy(t.GetEnd())==src:t.SetEnd(vec(dst))
 if t.GetLayer()!=pcb.In3_Cu:continue
 if t.GetNetname()=="+5V_MAIN":
  if xy(t.GetEnd())==(52.8,19.75):t.SetEnd(vec((52.78,19.75)))
  if (x,y)==(52.5,24.05):t.SetStart(vec((52.52,24.05)));t.SetEnd(vec((52.52,27.35)))
  if (x,y)==(52.5,27.35):t.SetStart(vec((52.52,27.35)))
 if t.GetNetname()=='+5V_MAIN' and 52.5<=x<=52.8 and 19.75<=y<24.05:b.Delete(t)
 elif t.GetNetname()=="EXP_SPI_MOSI" and 51.7<=x<=52 and 23.2<=y<=23.75:b.Delete(t)
route('+5V_MAIN',pcb.In3_Cu,1,[(52.78,19.75),(52.78,20.2),(52.38,21.46),(52.38,23.72),(52.52,24.05)],'5move')
route('EXP_SPI_MOSI',pcb.In3_Cu,.2,[(51.7,24.6),(51.55,23.72),(51.56,21.19),(51.95,19.83),(52,19.45)],'mosi')
f=b.FindFootprintByReference("FB2001");f.SetPosition(f.GetPosition()+vec((0,-.44)))
for t in list(b.GetTracks()):
 x,y=xy(t.GetStart())
 if t.GetNetname()=="GND" and t.GetLayer()==0 and 49.85<=x<=50.8 and 21.3<=y<=22.05 and not isinstance(t,pcb.PCB_VIA):b.Delete(t)
route('GND',0,.25,[(49.85,21.3),(50.13,21.61),(51.8,21.61),(52.27,22.05),(53.575,22.05)],'ground')
v=pcb.PCB_VIA(b);v.SetWidth(450000);v.SetDrill(200000);v.SetPosition(vec((51.02,22.17)));v.SetNet(b.FindNet('WIFI_D1'));v.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/d1-via/end'))));b.Add(v)
route('WIFI_D1',pcb.B_Cu,.2,[(49.7,21.99),(50.84,21.99),(51.02,22.17)],'end')
route('WIFI_D1',pcb.In2_Cu,.2,[(51.02,22.17),(52.47,22.17),(53.338,23.48)],"mid")
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
    shutil.copyfile(p.parent/nm,q.parent/nm)
v=pcb.PCB_VIA(b);v.SetWidth(450000);v.SetDrill(200000);v.SetPosition(vec((53.338,23.48)));v.SetNet(b.FindNet("WIFI_D1"));v.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,"phoenix/d1-via/mid"))));b.Add(v)
route("WIFI_D1",pcb.In3_Cu,.2,[(53.338,23.48),(53.97,23.48),(54.19,23.7),(54.19,25.15),(53.87,25.47),(53.97,25.81),(54.73,25.81),(55.323,26.22),(55.82,27.36),(56.7,27.42),(57.92,26.53),(59.9,26.53)],"mid3")
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
