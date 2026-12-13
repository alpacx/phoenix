from check_c1643_banco import *
p=ROOT/'mdi2-arco-phy'/NAME
assert sha(p)=='c0b71a5d3e9dc0749fc266d9b8effdb5b3520a7cd45048d8f2325583e7aff634'
q=ROOT/"rzq-1d4"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rzq-1d4/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rzq-1d4/'+label))))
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
r=place('R1503',(41.33,16.68),0)
print([(x.GetNumber(),xy(x.GetPosition())) for x in r.Pads()])
c=b.FindFootprintByReference('C1608')
assert not c.IsLocked()
c.SetOrientationDegrees(162)
c.SetPosition(vec((39.97,18.185)))
retire('ef321eb','+1V1_LPDDR4')
trace('+1V1_LPDDR4',[(41.84,16.68),(41.92,17.67)],'ddr',B,.4)
z='DDR_RZQ'
via((40.71,17.226),z,'hole')
trace(z,[(40.4,17.4),(40.71,17.226)],'front',F)
trace(z,[(40.71,17.226),(40.82,16.68)],'rear')
def replace(keys,pts,tag,l,w):
    n=old[keys.split()[0]].GetNetname()
    retire(keys,n)
    trace(n,pts,tag,l,w)
replace('4577d2d 7851bda a4e7ab1 f7704a6',[(41.83,17.02),(41.53,16.61),(40.39,16.61),(39.88,17.33),(39.88,18.96),(38.72,20.16)],'gpu',I2,.4)
replace('48fb5a4',[(42.825,16.95),(41.8,16.95),(41.5,16.68),(40.27,16.685),(39.2,17.045),(35.45,17.15)],'d0',I3,.2)
replace('30cea3f',[(42.849999,16.65),(42.05,16.65),(41.63,16.39),(40.25,16.39),(39.65,16.57),(39.2,16.65)],'reset',I3,.2)
replace('7329bfd c8766e4 6819584',[(40.1,17.3),(40,16.53),(40.47,16.052),(42.362,16.052),(42.39,16.285),(42.72,16.635),(43.32,16.636)],'vcca',B,.2)
old['14c9dfd'].SetStart(vec((39.1,17.89)))
barrelmove("84b957a",(40.725,15.518),"GND")
old["989888c"].SetStart(vec((40.36,16.66)))
old["9cbe51a"].SetStart(vec((41.09,16.69)))
old["4c6939b"].SetEnd(vec((41.09,16.69)))
replace('f347cf7 33aa442 fcf8867 51c0497',[(40.1,17.3),(40.17,17.56),(39.76,18.83),(38.76,20)],'slot',B,.3)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
