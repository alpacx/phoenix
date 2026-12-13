"""logic-banco-est"""
from check_c1643_banco import *
p=ROOT/'logic-banco-sud'/NAME
assert sha(p)=='7c7531770cbf8f0139d9b4e0ab01e135e22e215eb037f8b5b46f4e8ac871efd4'
q=ROOT/'logic-banco-est'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/logic-banco-est/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label,w=450000,d=200000):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(w);t.SetDrill(d)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/logic-banco-est/'+label))))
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
rail='+5V_MAIN'
mosi='EXP_SPI_MOSI'
g='GND'
retire('3ea5dad 8076c69 aa1910d b01f9e7 b0fd149 ea366fe f2b68a2 c45d639 08a5079 1984f77 23dc367 6ec9844 7368944 9533e34 bf11550 e7d38bc edd069f',rail)
retire('10f9dff 169b95d 1e94cf5 320c855 3413e9d 39db2d6 738a419 7a40a96 7b5e6f4 95ad7fc 9c47ec3 b2ac7d2 d7ee8f4 8b76392',mosi)
retire('c08f2a1 b995d7f 3034489 94c7cfc d3de060',g)
barrelmove('11f09e1',(54.895, 18.963),g)
trace(g,[pad('U25.29'),(55.032,19.10),(54.895, 18.963)],'return',B,.30)
trace(rail,[(52.413, 22.17), (52.905, 21.45), (53.02, 20.23), (53.02, 19.13), (53.044, 18.909), (53.12, 18.5), (53.82, 17.81), (54.465, 17.425), (56.79, 17.425), (57.445, 18.08), (57.835, 18.22), (61.1, 18.2)],'main',I3,1.)
trace(mosi,[(51.56, 21.19), (51.737, 20.23), (51.737, 19.5), (52.06, 19.15), (52.226, 18.55), (52.443, 18.005), (53.36, 17.126), (53.49, 17.045), (54, 16.505), (54, 16.2)],'mosi',I3,.20)
via((53.99, 18.963),logic,'bank')
via((68.075, 14.18),logic,'output',600000,300000)
trace(logic,[(53.99, 18.963),(53.32,19.34)],'capacitor',B,.40)
trace(logic,[(53.99, 18.963), (54.571, 18.423), (54.805, 18.35), (56.408, 18.35), (57.125, 19.025), (57.96, 19.16), (58.54, 19.29)],'escape',I3,.40)
trace(logic,[(58.54, 19.29), (62.145, 19.29), (65.885, 15.55), (67.56, 15.55), (68.075, 15.035), (68.075, 14.18)],'trunk',I3,.60)
trace(logic,[(68.075, 14.18), (68.075, 13.875), (66.7, 12.5)],'coil',F,.80)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
