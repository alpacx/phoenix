"""scl-u10-r414"""
from check_c1643_banco import *
p=ROOT/'pmu-1l11-in3'/NAME
assert sha(p)=='5af9cf2a72b315397208c8ce28a49d07208170246a6b336b802147479e54a162'
q=ROOT/'scl-u10-r414'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/scl-u10-r414/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/scl-u10-r414/'+label))))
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
scl='I2C0_SCL'
sda='I2C0_SDA'
en='CPU_BUCK_EN'
pm='+3V3_PMU'
pw='+5V_MAIN'
phy='+3V3_PHY'
reset='RESET_N'
g='GND'
ps=(58.925,23.725)
sj=(63.55,19.51)
pk=(68.452,21.1)
pl=(73.5,27.6)
sd=(60.42,24.763)
m=(59.237,24.446)
gr=(58.59,24.32)
rs=(64.74,19.25)
z4=(75.56,31.68)
pv=(64.3,18.9)
for i,site in enumerate([ps,sj,pk,pl]):
    via(site,scl,'scl-via-'+str(i))
trace(scl,[(59.795,22.905),(59.75,23.05),ps],'scl-soc',F)
trace(scl,[ps,sj],'scl-rear',B)
trace(scl,[sj,(64.555,18.715),(66.38,18.73),pk],'scl-north',I3)
trace(scl,[pk,(68.805,21.55),(69.75,22.1),(70.3,22.15),(71.25,23.1),(71.3,25.4),pl],'scl-east',F)
trace(scl,[pl,(75.55,30.8),z4],'scl-south',I2)
retire('65c45d7 36ea3d0 cc279ce',reset)
barrelmove('127d109',rs,reset)
trace(reset,[(62.4,21.6),rs],'rst-west',I2)
trace(reset,[rs,(69.2,19.4)],'rst-east',F)
place('R1002',(59.71,24.38),80,F)
place('C519',(59.6,25.94),191,F)
retire('055c82f 825bf9e d1509bf d54b7ae',en)
trace(en,[(60.205,22.905),(60.115,23.565),pad('R1002.2')],'enable',F)
retire('262af78 5691d0c',pm)
barrelmove('c1a9c7d',m,pm)
trace(pm,[m,pad('R1002.1')],'bias',F)
trace(pm,[m,(63.965,19.885),(64.18,19.615),(64.18,19.02),pv],'pm',B,.25)
retire('4e20c1e 1e2f89e 20ad033 ecf44df',sda)
barrelmove('15fed31',sd,sda)
trace(sda,[(61.,24.248),(60.77,24.62),(60.62,24.735),sd],'sda-launch',F)
trace(sda,[(58.977,24.984),sd],'sda-bus',I3)
retire('1c6e6e3 492fd67 4d26472 4d792be 75a7699',phy)
trace(phy,[pad('C519.1'),(61.18,25.727)],'filter',F)
retire('0ca1b36 2fa313d 69ae5fd 7712090 95e427c c0fbc61 cb85330 eecfcdf 0855827 330568b',g)
gv=barrelmove('25bbb7e',gr,g)
gv.SetWidth(450000)
gv.SetDrill(200000)
trace(g,[gr,pad('C519.2')],'return-phy',F)
trace(g,[gr,pad('U25.20')],'return-radio',B,.3)
retire('1916a8d 3cf1ee8 441e4d8 70559b3 778f83e 8e43cc1 a0a3527 a9e3e40 b0e44be',pw)
v1=(58.89,26.04)
v0=(62.,23.)
p1=(59.445,25.224)
p2=(60.402,23.334)
p3=(60.21,25.4426)
p4=(61.22,23.78)
trace(pw,[v1,p1],'west-foot',I2,.80)
trace(pw,[p1,(59.815,24.68),(59.845,24.495),(59.895,23.835),p2],'west-path',I2,.50)
trace(pw,[p2,(60.74,23.),v0],'west-head',I2,.80)
trace(pw,[v1,p3],'east-foot',I2,.65)
trace(pw,[p3,(60.735,25.205),(61.,24.935),(61.,24.265),(61.014,24.24),p4],'east-path',I2,.35)
trace(pw,[p4,v0],'east-head',I2,.55)
via((68.552,20.38),g,'return-scl')
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
