"""SDIO D3 pull-up with adjacent D2 and PHY breakout."""
from check_c1643_banco import *
p=ROOT/'mdi1-in3'/NAME
assert sha(p)=='0fc70b50411d161ba70116884b32f445ac13cff2ebc8aab011de2df6c2cad071'
q=ROOT/'sdio-d3-est'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-d3-est/'+key+'/'+str(i)))))
        b.Add(t)
def place(ref,pos,ang):
    f=b.FindFootprintByReference(ref)
    if f.GetLayer()!=B:
        f.Flip(f.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(ang)
    f.SetPosition(vec(pos))
    return f
place('R2013',(64.69,27.695),-90)
place('R2012',(65.64,27.665),-90)
place('R511',(62.77,28.395),0)
place('R522',(61.32,28.7),-90)
place('R525',(67.38,28.22),0)
g=(64.007,27.15)
io=(66.27,27.691)
rx=(63.35,27.10)
b.FindFootprintByReference('C514').Move(vec((.075,.03)))
old={uid(t)[:8]:t for t in b.GetTracks()}
assert len(old)==len(b.GetTracks())
def relocate(key,pos,strip=False):
    v=old[key]
    assert isinstance(v,pcb.PCB_VIA)
    v.SetPosition(vec(pos))
    if strip:v.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
# Preserve all barrel diameters and connected annuli. Unused rings close escape channels.
relocate('6a8c8193',g,True)
relocate('de08dd4c',io,True)
relocate('54c5d984',(66.45,29.1),True)
relocate('06825925',(66.750,27.30),True)
old['fc46186b'].SetEnd(vec((63.6,27.492)))
old['fac79906'].SetEnd(vec((66.22,26.78)))
trace('+3V3_IO',[(66.22,26.78),io],'feed',pcb.In3_Cu,.25)
old['c999b141'].SetEnd(vec(g))
old['d987e97f'].SetEnd(vec((61.32,28.19)))
old['01cfb74e'].SetStart(vec((61.32,29.21)))
old['c15aa1b9'].SetStart(vec((67.89,28.22)))
# Retire the last IO spur from R2010 to R2013. No other branch shares it.
for k,t in old.items():
    if type(t)!=pcb.PCB_TRACK:continue
    n=t.GetNetname()
    if (k in ('eefa9a86','0a97e754','e9cd4661','04aa0175','3bacf690','cfb87da4')
        or t.GetLayer()==B and n in ('WIFI_D2','PHY_RXDV_CRS','PHY_RXD1')):
        b.Delete(t)
trace('WIFI_D3',[(63.3,25.6875),(63.3,26.18),(63.71,26.59),(64.16,26.59),(64.69,27.12),(64.69,27.185)],'d3')
trace('WIFI_D2',[(64.2,25.6875),(64.2,26.031),(64.749,26.580),(65.038,26.580),(65.64,27.155)],'d2')
trace('+3V3_IO',[(64.69,28.205),(65.61,28.205),(65.64,28.175),io],'bias',w=.25)
trace('PHY_RXDV_CRS',[(63.05,27.69),(63.28,27.92),(63.28,28.395),(63.28,29.02),(63.76,29.5)],'dv')
trace('PHY_RXD1',[rx,(63.35,27.18),(63.90,27.73),(63.90,28.635),(64.64,29.375),(65.265,28.75),(66.01,28.75),(66.32,28.44),(66.65,28.44),(66.87,28.22)],'rxd1')
trace('PHY_RXD1',[rx,(63.35,27.242),(63.6,27.492)],'u5',F)
b.BuildConnectivity()
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
