"""pmu-1l11-in3"""
from check_c1643_banco import *
p=ROOT/'cpu-l1001-in2'/NAME
assert sha(p)=='b8d1e09d51426dafd04949707d6a295b01c4def577fb23d39ea4036213d1651c'
q=ROOT/'pmu-1l11-in3'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/pmu-1l11-in3/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/pmu-1l11-in3/'+label))))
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
net='+3V3_PMU'
pm='VDDA0V9_PMU'
va='VDDA_0V9'
ddr='+1V1_LPDDR4'
g='GND'
sd='PMIC_SDA'
head=(45.296,21.728)
tail=(40.62,27.47)
gv=(45.198,21.077)
an=(44.066,22.834)
bn=(46.666,21.066)
tap=(45.445,23.854)
via(head,net,'soc')
via(tail,net,'banco')
trace(net,[head,(45.27,22.3),(45.23,22.615),(40.62,27.225),tail],'pmu',I3,.35)
trace(net,[tail,pad('C1626.1')],'load',B,.35)
retire('2262850 43b1f4d 80bdae9 92a4362 b0df36b bf4ed71 f5a7f83',sd)
trace(sd,[(45.085,20.45),(45.49,20.72),(45.84,21.075),(45.84,22.69),(41.3,27.24),(41.3,27.4)],'sda',I3)
retire('36dfaed b3ed189 274a1f5 618a4b3 cf4ecff',va)
trace(va,[(37.5,26.6),(41.53,25.37),an],'analog-west',I3,.30)
trace(va,[an,(44.475,22.92),(44.94,22.9),bn],'analog-east',I2,.30)
retire('7d2a913 b81d4f9',ddr)
trace(ddr,[(43.271429,24.914286),tap],'trunk',I2,1.40)
trace(ddr,[tap,(46.8,22.322)],'tee',I2,.90)
place('C1629',(44.35,21.65),45,B)
retire('2028bc9 2b810c8 bce4560',pm)
trace(pm,[pad('C1629.1'),(44.716,22.366)],'decoupling',B,.35)
retire('1e3068d 2d487f4 3e9ebc0 98c8604 9a3b86c a8f34bc b79084e d33f277',g)
trace(g,[gv,pad('C1629.2')],'return-pmu',B,.35)
trace(g,[(45.39,20.938),(45.755,21.165),(45.915,21.33),(46.02,21.595),(46.01,22.515),(45.751,22.777)],'return-bank',B,.72)
place('C1643',(46.417,21.675),188,B)
retire('41a0127',va)
trace(va,[bn,pad('C1643.1')],'analog-return',B,.30)
trace(g,[gv,(45.39,20.938)],'bond',B,.56)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
