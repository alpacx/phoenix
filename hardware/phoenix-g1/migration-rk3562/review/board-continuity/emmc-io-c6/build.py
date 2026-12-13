"""emmc-io-c6"""
from check_c1643_banco import *
p=ROOT/'emmc-io-f14'/NAME
assert sha(p)=='1231b56232ac585a4e231a27b94a09c83d2babc5930546d507f6769b678ba864'
q=ROOT/'emmc-io-c6'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/emmc-io-c6/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/emmc-io-c6/'+label))))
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
power='EMMC_IO_1V8'
rail='EMMC_3V3'
gd='GND'
g=(37.118,9.18)
k=(38.17,9.648)
vc=(37.0,10.75)
vr=(37.785,8.94)
barrelmove('f16f800',g,gd)
barrelmove('4a29ca3',k,gd)
retire('6ce5168 d0ef105 4c50e1f 85dcf29',gd)
trace(gd,[(36.175,11.575),pad('R8005.2'),(37.06,9.87),g],'strobe-return',F,.4)
trace(gd,[(37.06,9.87),k],'ground-link',F,.4)
trace(gd,[pad('U8001.G5'),g],'g5',B,.3)
trace(gd,[pad('U8001.E7'),(37.82,9.973),k],'e7',B,.3)
# Retain the F5 to E6 link. Bring its feed back through the empty central sites.
retire('0b22d16 1b968a1 3838b87 86209a5 fbd0792 01dddd0 6e7f560 af2df6f d259e91',rail)
via(vr,rail,'feed')
trace(rail,[pad('U8001.E6'),(37.388,9.701),(37.652,9.437),vr],'bank-3v3',B,.25)
trace(rail,[vr,(38.51,9.16),(38.715,9.265),(39.085,9.265),(39.7,8.645),(39.7,8.1)],'trunk-3v3',F,.25)
via(vc,power,'c6-escape')
trace(power,[pad('U8001.C6'),(37.25,11.075),vc],'c6',B,.25)
trace(power,[vc,(35.61,8.805),(35.61,8.32),(35.93,8.0),(36.25,8.0)],'supply',I2,.35)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
