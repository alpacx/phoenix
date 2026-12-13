"""gpu-banco-l402"""
from check_c1643_banco import *
p=ROOT/'cpu-banco-tp8'/NAME
assert sha(p)=='ff26d4a06833d490e5d0914cc4bf79c9249452bebe60003ee2c8ee0330964e63'
q=ROOT/'gpu-banco-l402'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/gpu-banco-l402/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/gpu-banco-l402/'+label))))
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
place('L402',(53.11,14.),0,F)
retire('3378be4','PMIC_SW2')
retire('e3ba02c','VDD_GPU')
trace('VDD_GPU',[pad('L402.2'),(53.34,15.112)],'coil',F,.40)
gpu='VDD_GPU'
gc='VDD_GPU_COM'
adc='RECOVERY_ADC'
sw='PMIC_SW2'
g='GND'
for ref,x,y,a in [('C442',46.8,8.75,180),('C432',46.8,11.05,180),('R422',49.07,9.21,90),('C452',50.13,9.24,90)]:
    place(ref,(x,y),a,F)
retire('06ff942 3426b1b 6035ba9 8094b2e 81059ab ac23253 b49bd99 b587ba7 bf469c0 ecdeb3a',gpu)
retire('4f931f7',gc)
retire('0442d34 4e0209b fcda36e d86c9b0',g)
retire('212d62d 4408dff 758bf7d 7fdf882 f5cc1dc',adc)
retire('37c7b6d 7371f16 93aa58e e88d995',sw)
trace(sw,[(51.56,9.4),(51.56,10.74),(52.04,11.22),(52.04,12.57),(52.41,12.94),pad('L402.1')],'sw2',F)
trace(g,[(52.1,10.55),(52.62,10.55),(53.05,10.98),pad('C422.2')],'supply-gnd',F,.3)
v=(50.28,10.48)
barrelmove('8f63187',v,adc)
trace(adc,[(49.71,15.12),(49.83,15.13),(50.985,13.975),(50.985,12.81),(50.28,12.105),v],'adc',F)
trace(adc,[v,(51.18,11.38)],'sense')
trace(gpu,[(50.912,15.086),(51.51,14.488),(51.51,11.62),(50.96,11.07),(50.96,10.18),(50.50,9.72),pad('C452.1')],'link',F,.40)
trace(gpu,[pad('C452.1'),pad('R422.1'),(47.75,9.72)],'bank',F,.5)
trace(gpu,[pad('C442.1'),(47.75,9.72),pad('C432.1')],'bulk',F,.65)
trace(gc,[pad('C452.2'),pad('R422.2')],'feedback',F,.25)
trace(g,[pad('C442.2'),pad('C432.2')],'ground',F,.50)
for i,(y,v) in enumerate([(8.0,8.75),(9.5,8.75),(11.5,11.05)]):
    trace(g,[(45.85,v),(46.8,y)],'return'+str(i),F,.40)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
