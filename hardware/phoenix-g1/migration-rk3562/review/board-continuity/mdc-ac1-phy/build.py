from check_c1643_banco import *
p=ROOT/'sdio-clk-u25'/NAME
assert sha(p)=='77b56de73a357f0f02694869f48923e48480f507223e9cd265c872e3d4b31a50'
q=ROOT/'mdc-ac1-phy'/NAME
q.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
    shutil.copyfile(p.parent/nm,q.parent/nm)
b=load(p)
B=pcb.B_Cu
F=pcb.F_Cu
def trace(net,path,key,layer=B,w=.2):
    for i,(a,z) in enumerate(zip(path,path[1:])):
        t=pcb.PCB_TRACK(b)
        t.SetStart(vec(a)); t.SetEnd(vec(z))
        t.SetLayer(layer); t.SetWidth(round(w*1e6))
        t.SetNet(b.FindNet(net))
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/mdc-reset-184/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,label,net="ETH_TXCLK"):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/mdc-reset-184/'+label))))
    b.Add(t)
for t in list(b.GetTracks()):
 if t.GetNetname()=="ETH_TXD3": b.Delete(t)
for ref,pos in [('R504',(34.6,24.61)),('R502',(34.59,26.1))]:
 b.FindFootprintByReference(ref).SetPosition(vec(pos))
trace("ETH_TXD3",[(37,24),(35.72,24),(35.11,24.61)],"mdc3",F)
via((36.06,24.67),"ac1","ETH_MDC")
trace("ETH_MDC",[(36.5,24.5),(36.06,24.67)],"ac1",F)
for t in list(b.GetTracks()):
 if uid(t)=="741f3d4c-09b9-5231-a9e2-8201290d8f37": b.Delete(t)
trace("+1V1_LPDDR4",[(37.54,22.82),(36.94,22.99),(35.0,24.93),(34.6,25.74),(32.66,27.66)],"mdcddr",pcb.In3_Cu,.35)
for t in list(b.GetTracks()):
 if t.GetNetname()=="LCD_CS_N" and xy(t.GetStart())==(32.28,27.25): b.Delete(t)
trace("LCD_CS_N",[(32.28,27.25),(33.75,25.44),(37.1,22.09),(38.55,21.075)],"mdclcd",pcb.In3_Cu)
for t in list(b.GetTracks()):
 n=t.GetNetname();a,z=xy(t.GetStart()),xy(t.GetEnd())
 if n=='+1V0_PHY' and a==(64.95,29.05) and z==(64.95,32.649999):
  t.SetStart(vec((64.735,31.85)))
  trace(n,[a,(64.95,31.13),(64.905,31.365),(64.77,31.68),(64.735,31.85)],'wide',pcb.In3_Cu,1.55)
 if n=='+3V3_PHY' and a==(67.22,32.46):t.SetStart(vec((67.30,32.46)))
 if n=='+3V3_PHY' and t.GetLayer()==pcb.In2_Cu:
  if z==(65.6,33.2):t.SetEnd(vec((65.25,33.2)))
  if a==(65.6,33.2):t.SetStart(vec((65.25,33.2)))
 if n=='+1V0_PHY' and t.GetLayer()==pcb.In3_Cu:
  for pt,move in [(a,t.SetStart),(z,t.SetEnd)]:
   if pt in [(64.95,32.649999),(64.8,32.799999),(65.2,33.2)]:move(vec((pt[0]-.24,pt[1])))
 if n=='+3V3_PHY' and t.GetLayer()==F and a==(65.4,32.8):t.SetEnd(vec((65.59,32.8)))
 if n=="+3V3_PHY" and z==(66.9,32.0):
  if a==z:t.SetPosition(vec((67.16,31.58)))
  elif t.GetLayer()==pcb.In2_Cu:t.SetEnd(vec((67.16,31.58)))
 if n=='PHY_RESET_N' and a[0]<66.87 and a[0]>65 and a[1]>31: b.Delete(t)
 if n=='ETH_MDIO' and a[0]>=65: b.Delete(t)
 elif n=='+3V3_PHY' and a in [(65.67,32.8),(65.8,32.98),(66.6,32.98),(67.31,31.98)] and t.GetLayer()==pcb.In2_Cu and z==(65.3,30.77): b.Delete(t)
 elif n=='+3V3_PHY' and t.GetLayer()==F and a in [(65.67,32.8),(65.8,32.98),(66.6,32.98)]:b.Delete(t)
 elif n=='+3V3_PHY' and t.GetLayer()==B and 66.43<a[0]<66.48:b.Delete(t)
trace('+3V3_PHY',[(67.38,31.98),(67.36,31.06),(65.65,31.06),(65.3,30.77)],'rail',pcb.In2_Cu,1.05)
trace('+3V3_PHY',[(65.59,32.8),(65.84,33.14),(66.49,33.14),(66.9,32.72)],'cap',F)
f=b.FindFootprintByReference('R526');f.SetOrientationDegrees(0);f.SetPosition(vec((66.224376,30.854376)))
trace('+3V3_PHY',[(66.734376,30.854376),(67.16,31.58)],'pull',B)
b.FindFootprintByReference('R514').SetPosition(vec((66.94,30.91)))
trace('ETH_MDIO',[(65.4,31.6),(65.91,31.6),(66.34,30.96)],'mdio',F)
via((66.115,32.597),'rst','PHY_RESET_N')
trace('PHY_RESET_N',[(65.4,32.4),(65.82,32.4),(66.115,32.597)],'rstf',F)
trace('PHY_RESET_N',[(66.115,32.597),(65.88,32.32),(65.88,31.90),(65.961,31.685),(66.16,31.49),(66.87,30.72)],'rsti',pcb.In3_Cu)
via((66.407,32.014),"phy13","ETH_MDC")
trace("ETH_MDC",[(65.4,32),(66.01,32),(66.407,32.014)],"phy13",F)
trace("ETH_MDC",[(66.407,32.014),(61.9,32.04),(60.58,30.72),(60.58,29.3),(59.365,28.085),(59.30,26.97)],"in2",pcb.In2_Cu)
for t in b.GetTracks():
 if uid(t)=="f8340131-9a64-4b0a-b9f7-ebd0bf201f6f": t.SetEnd(vec((67.38,31.98)))
 if uid(t)=="34504188-d79c-4f52-96af-08181384a07f": t.SetPosition(vec((66.35,30.106)))
 if uid(t)=="bd629004-f2e3-4a6a-abe2-7a2f0c389f47" or uid(t)=="3fdb5914-8bc4-408c-baa5-b649b6b8df71": t.SetStart(vec((67.38,31.98)))
for t in list(b.GetTracks()):
 if xy(t.GetEnd()) in [(59.359,27.02),(58.8,26.404)]: b.Delete(t); continue
 if not isinstance(t,pcb.PCB_VIA):
  for pt,move in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
   if pt==(59.079,26.101):move(vec((58.89,26.04)))
   if pt==(58.4,25.6):move(vec((58.32,25.54)))
   if pt==(58.683,26.655):move(vec((58.46,26.655)))
via((59.30,26.97),"fronte","ETH_MDC")
trace("ETH_MDC",[(59.30,26.97),(58.48,27.06),(57.36,27.06)],"fronte",F)
src=p;dst=q
moves={(52.395,22.761):(52.35,22.761),(53.335,22.99):(53.297,22.954),(53.504,24.858):(53.39,25.37),(53.492,24.278):(53.47,24.24),(53.322,23.646):(53.322,23.605),(54.985,26.2):(55.045,26.22)}
for t in list(b.GetTracks()):
 a,z=xy(t.GetStart()),xy(t.GetEnd())
 if t.GetNetname()!='+3V3_IO':continue
 if a==(54.25,25.5) and z==(52.3,25.5):b.Delete(t)
 elif t.GetLayer()==pcb.In2_Cu and 53<=a[0]<=54.15 and 24.96<a[1]<26.25:b.Delete(t)
trace('+3V3_IO',[(54.25,25.5),(54.05,26.04),(52.89,26.04),(52.3,25.5)],'bypass',B,.4)
trace('+3V3_IO',[(54.142,24.966),(54.04,25.58),(53.75,25.97),(53,26.25)],'bypass2',pcb.In2_Cu,.5)
for t in list(b.GetTracks()):
 a,z=xy(t.GetStart()),xy(t.GetEnd())
 if isinstance(t,pcb.PCB_VIA):
  if a in moves:t.SetPosition(vec(moves[a]))
 else:
  if a in moves:t.SetStart(vec(moves[a]))
  if z in moves:t.SetEnd(vec(moves[z]))
trace("ETH_MDC",[(54.16,24.49),(53.49,24.79),(53.19,24.79),(52.85,24.49),(52.43,24.49)],"north",F)
b.FindFootprintByReference('C1020').SetPosition(vec((57.53,26.4)))
for t in b.GetTracks():
 if isinstance(t,pcb.PCB_VIA):continue
 for pt,move in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  if pt in [(56.92,26.4),(57.88,26.4)]:move(vec((pt[0]+.13,26.4)))
  if pt in [(56.6,25.1),(56.6,25.7)] and t.GetNetname()=='WIFI_BUCK_OUT':move(vec((56.87,pt[1])))
for t in list(b.GetTracks()):
 if uid(t)=='b8f621e2-541f-4328-8e03-f26c0c25ac4b':b.Delete(t);continue
 if xy(t.GetStart())==(56.134,26.555):t.SetPosition(vec((56.24,26.555)))
 elif xy(t.GetEnd())==(56.134,26.555):t.SetEnd(vec((56.24,26.555)))
trace('+3V3_IO',[(57,25.7),(56.7,25.84),(55.57,25.84),(54.65,25.7)],'rear',B,.3)
site=(56.145,25.215)
for t in list(b.GetTracks()):
 if t.GetNetname()!='VDD_CPU':continue
 if xy(t.GetEnd()) in [(56.5,28.5),(56.9,28.1),(56.614,27.086),(56.896,26.27),(56.857,25.605),(56.9,26.4)]:b.Delete(t)
via(site,'sense','VDD_CPU')
trace('VDD_CPU',[(56.185,24.715),site],'cpu2',pcb.In2_Cu)
trace('VDD_CPU',[(56.89,25.2),site],'cpu1',F)
trace('ETH_MDC',[(57.36,27.06),(56.47,27.28),(55.59,27.28),(55.59,24.49),(54.16,24.49)],'ovest',F)
for t in list(b.GetTracks()):
 if xy(t.GetStart())==(52,23.15) and xy(t.GetEnd())==(52,25.35):b.Delete(t)
via((51.615,24.15),"yio","+3V3_IO")
trace("+3V3_IO",[(52,23.15),(51.615,24.15)],"yfront",F)
trace("+3V3_IO",[(51.615,24.15),(51.55,25.15)],"yback",B)
trace("ETH_MDC",[(52.43,24.49),(52.16,24.68),(51.28,24.68)],"ypass",F)
for t in list(b.GetTracks()):
 if t.GetNetname()=="EXP_SPI_MOSI" and xy(t.GetStart()) in [(51.55,23.72),(51.7,24.6)]:b.Delete(t)
trace("EXP_SPI_MOSI",[(51.7,24.6),(51.57,24.73),(51.2025,24.59),(51.2025,23.74),(51.368,23.264)],"mosi",pcb.In3_Cu,.1)
via((50.79,24.12),"escape","ETH_MDC")
trace("ETH_MDC",[(51.28,24.68),(50.79,24.12)],"jump",F)
trace("ETH_MDC",[(50.79,24.12),(49.99,24.16),(48.99,25.16),(48.51,25.16),(47.88,25.79),(46.78,25.79),(46.22,26.24),(45.22,26.42),(44.89,26.75),(44.76,27.50),(44.28,28.22),(43.85,28.60),(43.53,29.14),(43.03,29.14),(42.60,29.02),(42.27,29.01),(41.97,29.36),(40.53,29.36),(39,28.04),(38.12,28.04),(37.66,27.91),(37.245,27.39),(37.245,26.8),(37.04,25.65),(36.06,24.67)],"west",pcb.In2_Cu)
for t in list(b.GetTracks()):
 for pt,move in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
  if pt==(50.79,24.28): (t.SetPosition if isinstance(t,pcb.PCB_VIA) else move)(vec((50.64,24.95)));break
for t in list(b.GetTracks()):
 if uid(t)=="3217745d-1d41-4f42-96e6-11d27c9c3bda":b.Delete(t)
trace("GND",[(49.85,23.652),(50.12,23.94),(50.12,24.61),(50.64,24.95)],"gbridge",F,.3)
for t in list(b.GetTracks()):
 if t.GetNetname()=="EXP_I2C_SDA" and t.GetLayer()==pcb.In2_Cu and xy(t.GetEnd()) in [(47.7,25.2),(47.75,25.075),(45.1,26.7),(44.4,27.7),(44,27.9)]:b.Delete(t)
trace("EXP_I2C_SDA",[(43,27.8),(43.65,27.48),(43.67,26.37),(44.32,26.07),(45.55,25.78),(46.40,25.48),(46.82,25.42),(47.26,25.42),(47.75,25.075)],"sda",pcb.In2_Cu,.10)
for t in list(b.GetTracks()):
 if t.GetLayer()==pcb.In2_Cu and xy(t.GetStart()) in [(42.6,29.6),(41.6,31.2),(36.2,25.238997),(33.97,26.25),(36.025,25.35)] and not isinstance(t,pcb.PCB_VIA): b.Delete(t)
trace("PMIC_INT_N",[(42.6,29.6),(43.66,29.60),(44.53,28.89),(46.8,28.06)],"pmic",pcb.In2_Cu)
trace("RESET_N",[(41.6,31.2),(38.55,28.55),(37.52,28.55),(36.57,27.30),(36.55,26.83),(35.8,26.2)],"rstwest",pcb.In2_Cu)
trace("+3V3_IO",[(33.97,26.25),(35.64,25.49),(35,24.286)],"ioshort",pcb.In2_Cu)
trace("+3V3_IO",[(35,24.286),(30.8,19.926582)],"iodiag",pcb.In2_Cu,.25)
trace("+3V3_IO",[(35,24.286),(35.38,24.03),(36.66,24.03),(38.22,25.59),(38.81,25.59)],"ionorth",pcb.In2_Cu)
for ref,dx in [("C2005",.56),("R2011",.64)]:
 f=b.FindFootprintByReference(ref);f.SetPosition(f.GetPosition()+vec((dx,0)))
for t in list(b.GetTracks()):
 if xy(t.GetEnd()) in [(51.532,23.197),(51.532,24.217)]: t.SetEnd(t.GetEnd()+vec((.64,0)))
 if xy(t.GetStart())==(50.638,25.121):t.SetStart(vec((51.198,25.121)))
for t in list(b.GetTracks()):
 if t.GetLayer()==B and t.GetNetname()=="+3V3_IO" and not isinstance(t,pcb.PCB_VIA):
  for pt,move in [(xy(t.GetStart()),t.SetStart),(xy(t.GetEnd()),t.SetEnd)]:
   if 51.39<=pt[0]<51.95 and 24.19<pt[1]<25.5:move(vec((pt[0]+.56,pt[1])))
pcb.ZONE_FILLER(b).Fill(b.Zones());assert pcb.SaveBoard(str(dst),b);b=load(dst)
