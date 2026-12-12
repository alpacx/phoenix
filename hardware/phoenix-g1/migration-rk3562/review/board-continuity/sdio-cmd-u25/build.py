"""Phoenix sdio-cmd-u25."""
from check_c1643_banco import *
p=ROOT/'sdio-d1-v25'/NAME
assert sha(p)=='df0f47633171020c18254d2c3f93a3ab40a6f8db94f2ee3b8aa7169ff44fa298'
q=ROOT/'sdio-cmd-u25'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-cmd-u25/'+key+'/'+str(i)))))
        b.Add(t)
def place(ref,pos,ang):
    f=b.FindFootprintByReference(ref)
    if f.GetLayer()!=B:
        f.Flip(f.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(ang)
    f.SetPosition(vec(pos))
    return f
old={uid(t)[:8]:t for t in b.GetTracks()}
assert len(old)==len(b.GetTracks())
def retire(keys,net):
    for k in keys.split():
        assert old[k].GetNetname()==net
        b.Delete(old[k])
def barrel(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-cmd-u25/'+label))))
    b.Add(t)
def shift(key,site):
    v=old[key]
    v.SetPosition(vec(site))
    v.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
I2=pcb.In2_Cu
I3=pcb.In3_Cu
place('R2014',(54.255,23.13),90)
w=(53.499,22.417)
e=(61.54,24.378)
io=(54.797,22.410)
barrel(w,'WIFI_CMD','host')
barrel(e,'WIFI_CMD','module')
barrel(io,'+3V3_IO','bias')
old['cd5e5fc1'].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
retire('e0df3122 482740da','+3V3_IO')
retire('850a1000','WIFI_CMD')
retire('8a600a92 4b9684fe','GND')
place('C1612',(52.754,21.770),-90)
old['339692ae'].SetStart(vec((52.754,21.29)))
trace('GND',[(52.698,22.25),(53.175,21.895),(53.32,21.8),(54.0,21.8)],'C1612',B,.3)
trace('WIFI_CMD',[(51.50,21.57),(52.135,21.57),(52.275,21.71),(52.96,21.71),(53.499,22.249),w],'cmdF',F)
trace('WIFI_CMD',[w,(53.499,22.884),(54.255,23.64)],'cmdBias')
trace('+3V3_IO',[(54.255,22.62),(54.587,22.62),io],'feed',B,.25)
trace('+3V3_IO',[(54.75,22.4),io],'feed2',I2,.25)
# Shoulder under the SDIO channel.
retire('61eb45a0 ecfd1ba9 1928002a 3d19c057','WIFI_VBAT')
trace('WIFI_VBAT',[(58.1,22.0),(62.16,22.0),(63.46,23.3),(65.75,23.3)],'vbat',I3,1.0)
old['f78b0051'].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
trace('WIFI_CMD',[w,(53.881,22.417),(54.411,22.947),(56.068,22.947),(56.18,22.835),(59.997,22.835),e],'channel',I3)
trace('WIFI_CMD',[e,(62.40,25.403),(62.40,25.6875)],'moduleB')
a=(62.472,24.700)
d=(63.03,24.631)
shift('296002c9',a)
shift('cf5ff126',d)
b.FindFootprintByReference('C515').SetPosition(vec((63.114,23.945)))
b.FindFootprintByReference('C517').SetPosition(vec((61.87,26.22)))
b.FindFootprintByReference('R524').SetPosition(vec((63.71,25.551)))
retire('3ee8c237 c03a6c98 4133ac1a 06cb3e20 6a1cf93e b30b53dd ef094645','+3V3_PHY')
trace('+3V3_PHY',[(65.885,23.3),(64.32,23.714),d,a,(62.32,25.79)],'phy2',I2,1.05)
trace('+3V3_PHY',[(62.44,24.086),(62.44,24.52),(62.454,24.60)],'phy1',F,1.05)
trace('+3V3_PHY',[(62.454,24.60),d],'parallel_PTH',F,.60)
trace('+3V3_PHY',[(62.454,24.60),(62.334,24.797),(62.156,25.035),(61.907,25.208),(61.707,25.280),(61.56,25.37),(61.18,25.727)],'phy',F,1.05)
retire('8046f813 db07be00 0cd95c2d 1bf69b2b 46a3ff41 4961aef6 fe107b03 1c5f8d17 6736ff73','GND')
trace('GND',[(61.7,22.5),(61.7,23.096),(64.654,23.096),(65.3,22.45)],'cpu',F,.3)
trace('GND',[(63.889,23.945),(63.896,22.929),(64.5,22.325)],'decG',F,.5)
trace('GND',[(63.889,23.945),(64.401,24.335),(64.401,24.738),(63.957,24.738),(63.2,25.551)],'gstrap',F,.2)
b.BuildConnectivity()
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
