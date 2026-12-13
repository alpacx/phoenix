"""Route AA3 to the series terminator, split the two bypass returns."""
from check_c1643_banco import *
p=ROOT/'txd1-r502-phy'/NAME
assert sha(p)=='c510a7972dff09c8082a37a75247c122c16a40692f334a31e4ae1d829cbfc734'
q=ROOT/'txen-aa3-r505'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/txen-aa3-r505/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/txen-aa3-r505/'+label))))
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
def pad(n):
    r,i=n.split('.')
    return xy(b.FindFootprintByReference(r).FindPadByNumber(i).GetPosition())
place('R505',(36.65,22.505),90)
place('C1644',(38.122,21.67),180)
place('TP8',(35.067,22.36),180)
tx=(37.956,23.181)
gnd=(38.565,23.575)
via(tx,'ETH_TXEN','aa3')
trace('ETH_TXEN',[(37.45,23.445),(37.715,23.268),tx],'escape',F)
trace('ETH_TXEN',[tx,(37.796,23.015),pad('R505.1')],'load')
barrelmove('91eae6b',gnd,'GND')
retire('11b1b6b 025907b 10e3fae 86f32c3 b035329 b37c79d b4fe2eb b5b3a1c b6bca33 ecdef30','GND')
old['e330815'].SetEnd(vec((38.55,23.25)))
trace('GND',[(38.55,23.25),gnd],'gnd-front',F,.3)
trace('GND',[pad('C1644.2'),(37.72,22.11),(38.005,22.265),(38.654,22.67),(38.654,23.486),gnd],'analog',B,.5)
trace('GND',[pad('C1617.2'),(37.29,24.61),(38.05,24.61),pad('C1622.2')],'graphics',B,.5)
trace('GND',[(38.05,24.61),(38.39,24.61),(38.75,24.25)],'gpu-via',B,.5)
old['a1d4b9f'].SetStart(vec(pad('C1644.1')))
gpio=(35.665,21.205)
v=barrelmove('4327882',gpio,'EXP_GPIO1')
v.SetWidth(450000);v.SetDrill(200000)
v.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
old['0fe4365'].SetEnd(vec(gpio))
old['c55991d'].SetEnd(vec(gpio))
retire('453c102 77f7630','VDD_CPU')
trace('VDD_CPU',[pad('C1603.1'),(36.95,20.658),(35.248,22.36),pad('TP8.1')],'probe',B,.3)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
