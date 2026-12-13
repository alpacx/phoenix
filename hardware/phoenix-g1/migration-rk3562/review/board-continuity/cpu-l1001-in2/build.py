"""cpu-l1001-in2"""
from check_c1643_banco import *
p=ROOT/'gpu-banco-l402'/NAME
assert sha(p)=='78145b9380b30c5098c023c1685eace44ba07099fb4e7e29a2043836b1098b50'
q=ROOT/'cpu-l1001-in2'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/cpu-l1001-in2/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/cpu-l1001-in2/'+label))))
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
cpu='VDD_CPU'
gpu='VDD_GPU'
io='+3V3_IO'
ddr='+1V1_LPDDR4'
wake='WIFI_HOST_WAKE'
txd='PHY_TXD1'
mdc='ETH_MDC'
g='GND'
ed='EMMC_D0'
src3='+3V3_SYS'
# Connect L1001.2 directly. R1001 stays on its own branch.
place('C423',(57.28,17.16),-90,F)
retire('9551b98',src3)
trace(src3,[pad('C423.1'),(57.83,15.66),(57.83,14.1),(57.55,13.82)],'supply',F,.5)
retire('6e8de26 73b98d0 1d35b60',g)
trace(g,[pad('C423.2'),(58.,17.2)],'return423',F,.3)
gs=(57.,15.2)
for k in ('86d7971','09aad86'):
    old[k].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
barrelmove('86d7971',gs,g)
trace(g,[(57.,14.3),gs],'return34',B,.3)
head=(54.63,12.85)
via(head,cpu,'supplycpu')
trace(cpu,[head,(56.22,14.25),(56.42,14.45),(56.42,15.01),(56.11,15.97),(56.15,18.64),(56.53,19.02),(58.03,19.02),(58.46,18.59),(58.49,18.19),(58.76,17.92),(59.70,17.92),(60.50,17.12)],'front',F,.4)
trace(cpu,[(60.50,17.12),(61,16.62),pad('L1001.2')],'coil',F,.8)
# Preserve the D0 transition and the G25/F25 returns above the two rails.
d0=(48.003,16.294)
barrelmove('d68483b',d0,ed)
retire('9f848d5 21a8838',ed)
trace(ed,[(48.195,17.115),d0],'data',F)
trace(ed,[(47.525,16.575),(47.775,16.535),d0],'innerdata',I3)
retire('68e6d08 b620efb',g)
trace(g,[(48.663,16.5),(49.,16.5)],'g25',F,.5)
trace(g,[(48.64,16.),(49.,15.6)],'f25',F,.5)
retire('2f938a0 30bb09a 3a217bc 473d13c 4a0fd46 4e9cfb6 653345c',gpu)
trace(gpu,[(45.235,19.135),(45.34,17.425),(45.46,17.174),(45.74,16.894),(45.99,16.894),(47.23,16.79)],'gpu-west',I2,.4)
trace(gpu,[(47.23,16.79),(47.99,16.8),(48.37,16.79),(48.4,16.76)],'gpu-neck',I2,.28)
trace(gpu,[(48.4,16.76),(50.912,15.086)],'gpu-east',I2,.4)
trace(cpu,[(42.025,20.325),(44.555,19.777),(45.505,19.767),(46.095,19.157),(46.115,18.687),(47.455,17.417),(47.55,17.417)],'cpu-west',I2,.4)
trace(cpu,[(47.55,17.417),(47.96,17.337),(48.48,17.397)],'cpu-neck',I2,.33)
trace(cpu,[(48.48,17.397),(50.45,16.445),(52.3,14.595),(52.3,14.265),head],'cpu-east',I2,.4)
retire('29aac3a 49a0fd0 4aada01 5f67f16 6f47cbc 70bbd1f baaf135 2a324bc 38af7a6 ddfdedd f7dad38',io)
trace(io,[(39.2,23.336084),(46.03,20.175)],'io-west',I2)
trace(io,[(46.03,20.175),(46.67,19.855),(47.316,19.584)],'io-local',I2,.5)
trace(io,[(47.316,19.584),(47.54,20.18),(47.83,20.415),(48.41,20.415),(49.68,19.13),(49.7,18.06),(51.12,16.66),(51.86,16.65),(52.14,16.36),(52.9,14.79),(53.74,14.04),(59.2,10.65)],'io-east',I2)
# Rebalance the parallel 1.1 V branches around the fixed clock and USB barrels.
retire('3a6bb3f 512a4b5 51ad62f 5da7521 867a106 cc5320d 46d6e28 4eddb70 9688790 eabdea2',ddr)
trace(ddr,[(47.425,21.446),(47.95,20.97),(48.91,20.96)],'ddr-neck',I2,.48)
trace(ddr,[(48.91,20.96),(49.27,20.915),(49.921894,20.745)],'ddr-top',I2,.8)
trace(ddr,[(45.40,23.76),(46.55,23.29),(47.01,23.24),(47.26,23.48),(47.54,23.615),(47.8,23.662),(48.15,23.596),(48.47,23.35),(50.303526,21.379)],'ddr-south',I2,.94)
retire('7711191 8a9e292 9a2a6f0 cf8e2c3 e74d062 f099fbb',wake)
trace(wake,[(41.8,26.7),(46.96,24.37),(47.37,24.39),(48.12,24.63),(48.33,24.82),(48.7,24.82),(50.13,23.34),(50.132,23.112)],'wake',I2)
retire('057a013 26a580b 2734e80 6ae80f2 749c3f1 7aa32ff b042ed0 bf546ee',txd)
trace(txd,[(47.96,25.616),(49.03,25.12),(50.6,23.55)],'data1',I2)
retire('13dbfb6 382225c 9716901 cd93b33 de2eb65',mdc)
trace(mdc,[(46.89,25.977),(48.17,26.04),(49.55,25.31),(50.75,24.12),(50.79,24.12)],'management',I2)
gv=(48.506,24.361)
barrelmove('c17bf6c',gv,g)
retire('2357363 2f7ef4b 59941ba e7ef7b7',g)
trace(g,[pad('U1.AB25'),gv],'ab25',F,.3)
trace(g,[(48.53,23.55),gv],'r1639',B,.5)
trace(g,[(47.634,24.333),gv,(49.127,24.165)],'r1628',B,.5)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
