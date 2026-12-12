from uuid import uuid5,NAMESPACE_URL
def ident(t,key):t.SetUuid(k.KIID(str(uuid5(NAMESPACE_URL,"phoenix/mdio-est/"+key))))
from check_c1643_banco import *
import pcbnew as k
b=load(ROOT/"sw2-ovest"/NAME)
def pt(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
r=b.FindFootprintByReference('R514');r.SetOrientationDegrees(0);r.SetPosition(pt(66.94,31.05))
n='PHY_RESET_N'
for t in list(b.GetTracks()):
 a=xy(t.GetStart())
 if a==(66.9,32.) and xy(t.GetEnd())==(65.3,30.7):t.SetEnd(pt(65.3,30.77))
 if a==(66.9,32.) and not isinstance(t,k.PCB_VIA) and t.GetWidth()==1050000:t.SetStart(pt(67.31,31.98))
 if a==(66.9,32.52) and t.GetLayer()==0:t.SetStart(pt(67.22,32.46));t.SetEnd(pt(67.31,31.98))
 if t.GetNetname()==n and 65.39<a[0]<68 and 30.6<a[1]<32.5:b.Delete(t)
 elif t.GetNetname()=='+3V3_PHY' and a in [(63.492622,38.331998),(63.6,37.8),(65.8,34.6),(66.2,31.2),(65.66,32.86)]:b.Delete(t)
for i,p in enumerate([(66.16,32.42),(69.35,30.98)]):
 v=k.PCB_VIA(b);v.SetPosition(pt(*p));v.SetWidth(450000);v.SetDrill(200000);v.SetNet(b.FindNet(n));ident(v,'reset'+str(i));b.Add(v)
paths=[(n,0,200000,[(65.4,32.4),(65.8,32.4),(66.16,32.42)]),(n,k.In3_Cu,200000,[(66.16,32.42),(66.15,31.44),(66.87,30.72),(67.91,30.72),(68.01,30.65),(68.99,30.65),(69.35,30.98)]),(n,0,200000,[(69.35,30.98),(70.075,30.625)]),('ETH_MDIO',0,200000,[(65.4,31.6),(65.9,31.6),(66.43,31.23),(66.43,31.05)]),('+3V3_PHY',0,200000,[(67.45,31.05),(67.45,31.96)]),('+3V3_PHY',0,200000,[(65.4,32.8),(65.67,32.8),(65.8,32.98),(66.6,32.98),(66.9,32.72)])]
paths.append(("+3V3_PHY",k.In2_Cu,200000,[(65.933333,33.466667),(66.9,32.5),(66.9,32)]))
for j,(n,l,width,path) in enumerate(paths):
 for i,(a,z) in enumerate(zip(path,path[1:])):
  t=k.PCB_TRACK(b);t.SetLayer(l);t.SetWidth(width);t.SetStart(pt(*a));t.SetEnd(pt(*z));t.SetNet(b.FindNet(n));ident(t,str(j)+n+str(l)+'-'+str(i));b.Add(t)
q=ROOT/'sw2-ovest'/NAME
pcb.ZONE_FILLER(b).Fill(b.Zones())
out=ROOT/'mdio-est'/NAME
out.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):shutil.copyfile(q.parent/nm,out.parent/nm)
assert pcb.SaveBoard(str(out),b)
