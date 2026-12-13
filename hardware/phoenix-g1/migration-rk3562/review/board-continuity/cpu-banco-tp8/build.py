"""cpu-banco-tp8"""
from check_c1643_banco import *
p=ROOT/'logic-soc-l401'/NAME
assert sha(p)=='40e99c978da829dc8d190ded4815a0b1141cb931be35e3f398acabdff9125c22'
q=ROOT/'cpu-banco-tp8'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/cpu-banco-tp8/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/cpu-banco-tp8/'+label))))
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
# Bank at TP8
retire('1168ab9 180ec9b 1d4a220','+3V3_IO')
retire('13de5c1 2349e70 6d483e7 8f3726c f15df00 f45192f','GND')
retire('e46b7e5','VDD_GPU')
retire('0745442 168e3e8 1fcab9d 2dea817 2ef8c0f 468b0e8 4b8f24d 4dcc796 55cf5ce 58b5c0d 5e9a4e1 5fc1e3e 636ae7e 67f51b1 6a62bbe ac03bd8 b46e476 c383fcd cf23b50 dc4a4ca','VDD_NPU')
retire('678f795 cd5cef9','VDD_NPU_COM')
place('C1617',(33.25, 24.59),180)
place('C1683',(32.762, 28.45),190)
place('C454',(36.2, 24.0),0)
barrelmove('cc06a50',(32.587, 29.626),'GND').Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
barrelmove('bcedd68',(34.47, 29.532),'GND').Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
barrelmove('7422dd7',(33.19, 28.92),'+3V3_IO').Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
trace('VDD_CPU',[(31.7, 31.5), (33.83, 29.355), (34.59, 27.53), (35.067, 22.36)],'bank',B,0.3)
trace('VDD_GPU',[(33.73, 24.59), (34.0, 24.59)],'gpu',B,0.8)
trace('GND',[(32.77, 24.59), (32.48, 24.36), (31.85, 24.36), (31.05, 24.3)],'gpu-return',B,0.5)
trace('VDD_NPU',[(36.7, 26.26), (35.588, 25.032), (35.588, 24.132), (35.72, 24.0)],'npu',B,0.2)
trace('VDD_NPU_COM',[(36.7, 25.24), (36.68, 24.0)],'divider',B,0.2)
trace('+3V3_IO',[(33.19, 28.92), (34, 28.5)],'io-inner',I3,0.8)
trace('+3V3_IO',[(33.19, 28.92), (33.234708, 28.366649)],'io-cap',B,0.8)
trace('GND',[(32.289292, 28.533351), (32.587, 29.626)],'io-return',B,0.3)
trace('GND',[(35.02, 29.5), (34.47, 29.532), (34.37, 30.35)],'analog-return',B,0.3)
trace('GND',[(35.09, 29.51), (34.47, 29.532)],'xtal-return',F,0.2)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
