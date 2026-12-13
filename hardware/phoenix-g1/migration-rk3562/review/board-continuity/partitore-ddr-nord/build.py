from check_c1643_banco import *
p=ROOT/'rx2-mux-sud'/NAME
assert sha(p)=='ea78e7138076a85fae212d90a9c4d5eba1510b8074250b9c4c63b1c81a9ed879'
q=ROOT/"partitore-ddr-nord"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/partitore-ddr-nord/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/partitore-ddr-nord/'+label))))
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
        b.Delete(old.pop(k))
def barrelmove(k,site,net):
    v=old[k]
    assert isinstance(v,pcb.PCB_VIA) and v.GetNetname()==net
    v.SetPosition(vec(site))
    return v
I4=pcb.In4_Cu
# Keep the sense point at R431.1. Return the bottom leg to a short dedicated ground via.
place('R432',(80.46,6.25),180,F)
retire('b5978ee','GND')
via((79.635,5.26),'GND','r432-gnd')
trace('GND',[(79.635,6.25),(79.635,5.26)],'r432-return',F,.3)
trace('DDR_FB',[(84.825,6.5),(83.895,7.43),(81.75,7.43),(81.285,6.965),(81.285,6.25)],'ddr-divider',F)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
