"""logic-banco-sud"""
from check_c1643_banco import *
p=ROOT/'emmc-io-c6'/NAME
assert sha(p)=='c0513473873a85960ce6a826ed7207bf9d0f3c769b495c7107fc4f03725bece5'
q=ROOT/'logic-banco-sud'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/logic-banco-sud/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/logic-banco-sud/'+label))))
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
logic='VDD_LOGIC'
cpu='VDD_CPU'
pmu='+3V3_PMU'
gd='GND'
spi='EXP_SPI_CS0_N'
place('C1601',(41.54,21.475),270)
place('C1625',(41.998,24.578),95)
place('C1621',(40.005,20.4),0)
place('TP1',(42,26.605),180)
place('R2103',(74.54,1.55),0)
assert pad('C1601.1')==(41.54,20.995)
assert pad('C1625.1')==(42.039835,25.056173)
assert pad('R2103.1')==(74.03,1.55)
retire('4e643d5 5170593 5d154a8 5ff29da 8c73576 a5c3684 fd7968c d7c26e7',cpu)
retire('449d436 7020437 60e5325 cae3252',gd)
retire('c259180 73c2367 58db33a',pmu)
retire('273543b',spi)
old['2cc4846'].SetEnd(vec(pad('C1621.1')))
old['663a64b'].SetEnd(vec(pad('C1621.1')))
old['a101f7e'].SetStart(vec(pad('C1621.2')))
old['b281405'].SetStart(vec(pad('TP1.1')))
stitch=(41.355,24.755)
barrelmove('2adc0d6',stitch,gd)
retire('0c6f7a9 5d15fbd 66f42c1',gd)
trace(gd,[pad('U1.1R5'),stitch,pad('U1.1R6')],'soc-ground',F,.30)
old["37c2420"].SetWidth(500000)
trace(logic,[(44.55,20.35),(43.44,21.036),(43.256,21.232),(43.26,22.864),(43.808,23.408),
    (43.94,23.416),(44.16,23.476),(44.604,23.924),(44.656,26.632),(44.817,26.876),
    (44.817,27.535),pad('C1615.1')],'bank',B,.30)
trace(cpu,[(42.83,20.4),(42.475,21.075),(42.5,23.245),(43.589,24.36)],'cpu',B,.80)
trace(cpu,[pad('C1601.1'),(42.025,20.325)],'local',B,.35)
trace(gd,[(40.7,23.18),pad('C1601.2'),(40.7,21.50),(40.7,20.9375)],'cpu-ground',B,.30)
trace(gd,[pad('C1625.2'),(41.35,24.2)],'pmu-ground',B,.35)
trace(pmu,[(41.5,25.6),(42.04,25.55),pad('C1625.1')],'pmu',B,.35)
# Terminate the pull-up at the CS0 transition next to J3.
trace(spi,[(73.2,1.55),pad('R2103.1')],'cs0',B,.20)
trace(pmu,[pad('R2103.2'),(77.89,1.55),(80.108,3.77),(80.344,4.58),(81.8,6.037),(85.84,6.037),(86.4,6.6)],'east',B,.35)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
