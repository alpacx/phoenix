import pcbnew as k,math,hashlib,json,subprocess
from pathlib import Path
p=Path('/work/hardware/phoenix-g1/migration-rk3562/review/board-continuity/sw1-arco/phy-joint.kicad_pcb')
assert hashlib.sha256(p.read_bytes()).hexdigest()=='81f809a72f73f89b660821c022ea7303129141a8f7ea8c864af57f39f8eccf30'
b=k.LoadBoard(str(p))
def xy(v):return tuple(round(i/1000,2) for i in v)
def pt(a):return k.VECTOR2I(*(i*1000 for i in a))
from uuid import uuid5,NAMESPACE_URL
for t in list(b.GetTracks()):
 if t.GetNetname()=="EXP_I2C_SCL" and t.GetLayer()==8:
  for get,setp in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
   if round(get().x/1000) in (49663,49847):setp(get()+pt((10,7)))
 if t.GetNetname()=="EXP_SPI_CLK" and t.GetLayer()==8:
  for get,setp in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
   if round(get().x/1000)==49432:setp(get()+pt((22,15)))
 if t.GetNetname()=="EXP_SPI_CS0_N" and t.GetLayer()==8:
  for get,setp in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
   if round(get().x/1000)==49179:setp(get()+pt((22,15)))
 if t.GetNetname()=="VDD_CPU" and not isinstance(t,k.PCB_VIA):
  for get,setp in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
   if get()==pt((47960,17337)):setp(pt((47960,17380)))
 if not isinstance(t,k.PCB_VIA):
  for get,setp in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
   x,y=xy(get()); n=t.GetNetname()
   if n=="VDD_GPU" and (x,y)==(47990,16800):setp(get()+pt((0,60)))
 if t.GetNetname()=="EMMC_D0":
  if isinstance(t,k.PCB_VIA) and t.GetPosition()==pt((48005,16243)):t.SetPosition(pt((47966,16331)))
  elif t.GetEnd()==pt((48005,16243)):t.SetEnd(pt((47966,16331)))
 if t.GetLayer()!=0 or isinstance(t,k.PCB_VIA):continue
 a,z=xy(t.GetStart()),xy(t.GetEnd())
 if t.GetNetname()=='LPDDR4_DQ13_B' and min(a[1],z[1])>=15000 and a[0]>47000:b.Delete(t);continue
 if t.GetNetname()=="GND" and a in [(49000,15600),(48640,16000),(48800,15500),(49500,15600),(49500,16100),(48663,16500),(50425,16400)]:b.Delete(t);continue
 if t.GetNetname()=='GND' and (a in [(49000,15600),(49050,15650),(49270,15840)] and (z[0]>49000 or z[1]==16400)):b.Delete(t);continue
 if t.GetNetname()=='RECOVERY_ADC' and 49000<=a[0]<49710:b.Delete(t);continue
def route(n,w,path):
 for j,(a,z) in enumerate(zip(path,path[1:])):
  t=k.PCB_TRACK(b);t.SetLayer(0);t.SetStart(pt(a));t.SetEnd(pt(z));t.SetWidth(w);t.SetNet(b.FindNet(n));t.SetUuid(k.KIID(str(uuid5(NAMESPACE_URL,str((n,a,z))))));b.Add(t)
route('GND',200000,[(48500,15000),(48500,15500)])
route('GND',200000,[(49000,16500),(49500,16500)])
route('GND',200000,[(49500,15600),(49500,16100)])
route('GND',200000,[(49500,15600),(49720,15680)])
for path in [[(48500,16000),(49000,16000),(49000,15500),(48800,15500)],[(48500,16500),(49000,16500)],[(49500,16100),(49500,16500)],[(50425,16400),(49500,16400)]]:route("GND",200000,path)
route("GND",200000,[(48500,15500),(48736,15730),(48500,16000)])
route('RECOVERY_ADC',200000,[(49000,15000),(49100,15000),(49380,15105),(49590,15105),(49710,15120)])
route('LPDDR4_DQ13_B',76200,[(48750,15000),(48750,15100),(48900,15250),(49100,15250),(49250,15400),(49250,16100),(49100,16250),(48500,16244),(48438, 16232), (48418, 16226), (48399, 16218), (48380, 16208), (48362, 16197), (48346, 16184), (48330, 16170), (48316, 16154), (48303, 16138), (48292, 16120), (48282, 16101), (48274, 16082), (48268, 16062), (48264, 16042), (48261, 16021), (48260, 16000),(48260,15900),(48000,15650)])
for n,i,left,right in [('VCCA1V8_IMAGE',0,47392,48622),('PMIC_SDA',1,47487,48881),('EMMC_IO_1V8',2,47541,49132)]:
 ends={}
 for t in list(b.GetTracks()):
  if t.GetNetname()!=n or t.GetLayer()!=8 or isinstance(t,k.PCB_VIA):continue
  a,z=t.GetStart(),t.GetEnd()
  if left<=round(a.x/1000)<right and 16000<a.y/1000<18000:
   ends[round(a.x/1000)]=k.VECTOR2I(a.x,a.y);ends[round(z.x/1000)]=k.VECTOR2I(z.x,z.y);b.Delete(t)
 path=[ends[left]]
 for sign,c,r,theta in [(-1,(48057,18179),1325.18-400.06*i,.31),(1,(47966,16331),525.06+400.06*i,[1.08,.93,.84][i])]:
  for j in (range(30,-1,-1) if sign<0 else range(1,101)):
   angle=math.atan2(91,1848)+j*(theta-math.atan2(91,1848))/(30 if sign<0 else 100)
   path.append(k.VECTOR2I(round(1000*(c[0]+sign*r*math.sin(angle))),round(1000*(c[1]+sign*r*math.cos(angle)))))
 path.append(ends[right])
 for j,(a,z) in enumerate(zip(path,path[1:])):
  t=k.PCB_TRACK(b);t.SetLayer(8);t.SetStart(a);t.SetEnd(z);t.SetWidth(200000);t.SetNet(b.FindNet(n));t.SetUuid(k.KIID(str(uuid5(NAMESPACE_URL,n+str(j)))));b.Add(t)
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
p=p.parent.parent/"d25-tangente"/p.name
assert k.SaveBoard(str(p),b)
print(hashlib.sha256(p.read_bytes()).hexdigest())
