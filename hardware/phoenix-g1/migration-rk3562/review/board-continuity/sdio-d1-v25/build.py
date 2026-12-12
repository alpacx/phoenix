"""Phoenix sdio-d1-v25."""
from check_c1643_banco import *
p=ROOT/'phy-rxd0-dual'/NAME
assert sha(p)=='2fcdfda26e6a596c844cad0663ea48ad7abae666703e2308599ebf8758e42fbd'
q=ROOT/'sdio-d1-v25'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-d1-v25/'+key+'/'+str(i)))))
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
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-d1-v25/'+label))))
    b.Add(t)
def shift(key,site):
    v=old[key]
    v.SetPosition(vec(site))
    v.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
# Recover annular clearance at C514 while keeping the parent launch.
b.FindFootprintByReference('C514').SetPosition(vec((67.273,28.525)))
old['808314f2'].SetStart(vec((67.612411,28.864411)))
for t in b.GetTracks():
    if t.GetNetname()=='GND' and xy(t.GetStart())==(66.924589,28.198589):
        t.SetStart(vec((66.933589,28.185589)))
place('R2011',(49.168,21.866),0)
place('C1639',(49.111,23.126),180)
place('C1681',(47.775,24.233),0)
site=(48.163,21.849)
usb=(47.839,22.425)
gs=(48.046,23.724)
barrel(site,'WIFI_D1','launch')
shift('883fe13a',usb)
shift('c17bf6c9',gs)
old['862f19d9'].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
old['f285fdb0'].SetEnd(vec((47.1,24.9)))
for key in 'e7ef7b7a 59941baf f2665f33'.split():
    assert xy(old[key].GetEnd())==(48.45,24.6)
    old[key].SetEnd(vec(gs))
old['e7ef7b7a'].SetStart(vec((48.255,24.233)))
old['f2665f33'].SetStart(vec((48.631,23.126)))
old['f2665f33'].SetEnd(vec((48.53,23.55)))
trace('GND',[(48.53,23.55),gs],'decground',B,.5)
trace('GND',[(48.5,24.0),gs],'stitch',F,.3)
retire('dbdce4e0 979596a2 340199da','+1V1_LPDDR4')
trace('+1V1_LPDDR4',[(50.303526,21.379),(48.52,22.94),(48.3,23.017),(47.56,23.135),(45.505681,24.001257)],'lower',pcb.In2_Cu,.6)
retire('a887aa44 38b6b8fe 0535e8a9','WIFI_HOST_WAKE')
trace('WIFI_HOST_WAKE',[(48.81,23.74),(48.38,24.175),(48.18,24.204),(47.28,24.235)],'wake',pcb.In2_Cu)
old['abc5a357'].SetEnd(vec((46.4,24.815949)))
trace('EXP_I2C_SCL',[(46.4,24.815949),(47.18,23.869),(48.548,22.501),(48.90,22.30)],'scl',pcb.In3_Cu)
old['ee7da055'].SetStart(vec((48.255,24.233)))
old['ee7da055'].SetEnd(vec((49.3,24.19)))
old['eff79721'].SetStart(vec((49.3,24.19)))
retire('97d757a1','WIFI_D1')
trace('WIFI_D1',[(48.5,22),site],'v25',F)
trace('WIFI_D1',[site,(48.658,21.866),(48.959,22.167),(48.959,22.503),(50.096,22.503),(50.609,21.99),(50.84,21.99)],'d1')
retire('60ad6db7 09aee74b 3c3f3b7e 810dbf50 e4d78774','+3V3_IO')
old['9192f66c'].SetEnd(vec((49.678,21.2)))
trace('+3V3_IO',[(49.678,21.2),(49.678,21.866)],'pull',B,.5)
trace('+3V3_IO',[(49.591,23.126),(49.957,23.492),(50.992,23.492),(51.60,24.1)],'dec',B,.5)
retire('622f691d 0214cafe 3e5ef9b9','USB_AVDD_1V8')
old['cb6ff08f'].SetStart(vec((47.40,23.39)))
trace('USB_AVDD_1V8',[(47.295,24.233),(47.4,23.39)],'cap',B,.3)
trace('USB_AVDD_1V8',[(47.645,22.61),usb],'analog',F)
trace('USB_AVDD_1V8',[(47.816654,20.91),(47.556,21.170654),(47.556,22.067),usb,(47.65,23.0)],'analogB',B,.3)
retire('932b8aee 80d15419','+1V1_LPDDR4')
trace('+1V1_LPDDR4',[(49.921894,20.745),(48.15,20.82),(47.79,20.89),(47.60,21.18),(47.392,21.586),(47.122,21.96),(46.80,22.322),(45.124049,23.367256)],'split',pcb.In2_Cu,.9)
retire('de4119e8','VDDA_0V9')
old['274a1f5b'].SetEnd(vec((46.34,21.305)))
trace('VDDA_0V9',[(46.34,21.305),(46.666,21.066)],'analog9',pcb.In2_Cu,.3)
retire('5c3b0a9f 03f31b09 26a30d37','EXP_SPI_CLK')
trace('EXP_SPI_CLK',[(47.118144,22.396967),(47.16,21.86),(47.655,21.365),(48.592,21.365),(49.02,20.0)],'sck',pcb.In3_Cu)
retire('cdc0ed16 8290abba 993038da','EXP_SPI_CS0_N')
trace('EXP_SPI_CS0_N',[(46.718144,21.996967),(46.718144,21.666),(47.444144,20.94),(48.235,20.94),(48.505,19.95)],'cs',pcb.In3_Cu)
b.BuildConnectivity()
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
