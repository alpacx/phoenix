"""debug-ae20"""
from check_c1643_banco import *
p=ROOT/'sda-ae23-uscita'/NAME
assert sha(p)=='9c675e10d204ff384cf07e03ecb14d243c6454ddb8d8a30990b6ba9f702352d2'
q=ROOT/'debug-ae20'/NAME
q.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
    shutil.copyfile(p.parent/nm,q.parent/nm)
b=load(p)
B,F,I2,I3=pcb.B_Cu,pcb.F_Cu,pcb.In2_Cu,pcb.In3_Cu
def trace(net,path,key,layer=B,w=.2):
    for i,(a,z) in enumerate(zip(path,path[1:])):
        t=pcb.PCB_TRACK(b)
        t.SetStart(vec(a)); t.SetEnd(vec(z))
        t.SetLayer(layer); t.SetWidth(round(w*1e6))
        t.SetNet(b.FindNet(net))
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/debug-ae20/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/debug-ae20/'+label))))
    b.Add(t)
def place(ref,pos,ang,side=B):
    f=b.FindFootprintByReference(ref)
    assert not f.IsLocked()
    if f.GetLayer()!=side:f.Flip(f.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(ang)
    f.SetPosition(vec(pos))
    return f
old={uid(t)[:7]:t for t in b.GetTracks()}
def retire(keys,net):
    for k in keys.split():
        assert old[k].GetNetname()==net
        b.Delete(old[k])
def barrelmove(k,site,net):
    v=old[k]
    assert isinstance(v,pcb.PCB_VIA) and v.GetNetname()==net
    v.SetPosition(vec(site))
    return v
def move(r,x,y):b.FindFootprintByReference(r).Move(vec((x,y)))
move('TP12',9.585,-10.51)
v=(46.25,25.078)
via(v,'DEBUG_TX','foro')
trace('DEBUG_TX',[(46,25.5),v],'ae20',F)
trace('DEBUG_TX',[v,(46.25,25.54),(45.585,26.49)],'tp')
def dev(k,l,pts):
 t=old[k];n=t.GetNetname()
 trace(n,[(t.GetStart().x/1e6,t.GetStart().y/1e6)]+pts+[(t.GetEnd().x/1e6,t.GetEnd().y/1e6)],k,l)
 b.Delete(t)
retire('baace2b','GND')
trace('GND',[(47.137711,25.621534),(46.96,24.6),(46.699,24.399)],'g',B,.5)
dev('abc5a35',I3,[(45.48,25.19),(46.06,24.61)])
move('C1606',-.17,0)
dev('2fe4617',I3,[(45.05,25.04),(46.22,23.87)])
old['f285fdb'].SetStart(vec((46.68,25.4)))
retire('1e4ee40','EXP_I2C_SCL')
for t in list(b.GetTracks()):
 if t.GetNetname()=='EXP_I2C_SCL' and t.GetEnd()==vec((46.4,24.815949)):t.SetEnd(vec((47.18,23.869)))
dev('63442e6',I2,[(45.39,25.08),(46.07,24.653)])
retire('c554ec9 a248366','VDD_LOGIC')
trace('VDD_LOGIC',[(44.16,23.476),(44.46,23.8),(44.46,25.36),(44.656,26.632)],'logic',B,.3)
v=barrelmove('ef2d147',(45.415,27.378),'EXP_SPI_MOSI')
v.SetWidth(450000);v.SetDrill(200000)
old['4aeea77'].SetEnd(v.GetPosition())
retire('5b88d46','EXP_SPI_MOSI')
old['a0e0f59'].SetStart(v.GetPosition())
v.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
for t in list(b.GetTracks()):
 if t.GetNetname()=='EXP_SPI_CS0_N' and t.GetLayer()==F and not isinstance(t,pcb.PCB_VIA) and t.GetStart().y>26700000:b.Delete(t)
trace('EXP_SPI_CS0_N',[(44.95,26.95),(44.89,27.54),(45.19,27.86),(45.76,27.86),(46.29,27.33)],'cs',F,.0762)
old['dc24f4a'].SetStart(vec((45.64,24.26)))
old['8246040'].SetEnd(vec((45.88,24.45)))
old['8b31522'].SetEnd(vec((45.88,24.45)))
retire('78ee1d7','GND')
trace('GND',[(45.64,24.26),(46.45,24.35),(46.699,24.38)],'gg',B,.53)
pcb.ZONE_FILLER(b).Fill(b.Zones())
pcb.SaveBoard(str(q),b)
