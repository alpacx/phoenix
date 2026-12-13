from check_c1643_banco import *
p=ROOT/'tx1-u7-fronte'/NAME
assert sha(p)=='9f18f0c2f3c543e36de91117718ed7bb16ad4ce53f9f9e124be5394d3526334b'
q=ROOT/"tx1-u7-uscita"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/tx1-u7-uscita/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/tx1-u7-uscita/'+label))))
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
vp,vn='USB_TX1_P','USB_TX1_N'
mp,mn='MUX_TX1_P','MUX_TX1_N'
en,ok,rd='USB_MAIN_ENABLE','USB_CURRENT_OK','AON_READY'
aon='+3V3_AON'
g='GND'
place('U7',(11.445,17.625),-90,F)
retire('15d3ee5',vp)
retire('0a6add2',vn)
retire('7665a4c 5ebf7da 5bfe126',g)
pg=(10.43,17.743)
barrelmove('97f91de',pg,g)
trace(g,[pg,(10.65,17.625),(11.045,17.625),(11.845,17.625),(12.48,17.625),(12.98,17.75)],'g7',F,.36)
ccv=(10.389,18.947)
barrelmove('c612288',ccv,'USB_CC1')
old['03feeb9'].SetEnd(vec(ccv))
old['23daf3c'].SetStart(vec(ccv))
p1,n1=(10.483345,16.395),(10.415,17.06)
p2,n2=(18.12,15.016),(18.68,15.585)
for pos,net,lab in [(p1,vp,'pv'),(p2,vp,'pw'),(n1,vn,'nv'),(n2,vn,'nw')]:
    via(pos,net,lab)
trace(vp,[(9.517,16.395),p1,(10.635,16.395),(10.865,16.625),(11.045,16.625)],'p-esd',F)
trace(vn,[(9.794817,16.895),(9.96,16.895),(10.125,17.06),n1,(10.60,17.06),(10.665,17.125),(11.045,17.125)],'n-esd',F)
trace(vp,[p1,(10.483345,15.903345),(10.1,15.52),(10.1,14.59),(13.279203,11.410797),(14.03,11.410797),(14.639203,12.02),(17.16,12.02),(17.8,12.66),(17.8,14.696),p2],'p')
trace(vn,[n1,(10.60,17.06),(11.04,16.62),(11.04,14.3),(12.86,12.48),(16.97,12.48),(17.34,12.85),(17.34,15.17),(17.755,15.585),n2],'n')
place('C601',(18.53,17.105),90,F)
place('C602',(19.48,17.332817),90,F)
retire('71ba2fe 7b3e2b6 32cb5c6',mp)
retire('f149ffd d71760b',mn)
trace(vp,[p2,(18.12,16.145),(18.53,16.555),(18.53,16.625)],'p-end',F)
trace(vn,[n2,(19.48,16.385),(19.48,16.852817)],'n-end',F)
trace(mp,[(18.4,18.8),(18.4,18.15),(18.53,18.02),(18.53,17.585)],'mp',F)
trace(mn,[(18.8,18.8),(18.8,18.492817),(19.48,17.812817)],'mn',F)
# logic nearer to gate
place('U19',(18.09,13.425),0,F)
retire('48e3379 e40e0df fd22602 b55d086',en)
hv=(15.68,10.96)
via(hv,en,'enable')
via((14.96,10.96),g,'enable-gnd')
trace(en,[(16.7,8.95),(16.7,9.94),hv],'en-n')
trace(en,[hv,(16.7,11.98),(16.7,13.55)],'en-x',I3)
trace(en,[(16.7,13.55),(16.7,12.54),(16.79,12.45)],'en4',F)
trace(en,[(8.27,17.23),(9.26,17.23),(10.35,18.32),(10.73,18.32),(12.6,16.45),(13.8,16.45)],'en-s')
retire('f6d93d5 5642ab3 109a193 d95ebbd 679249f',ok)
trace(ok,[(15.35,13.1),(15.67,12.78),(15.67,12.22),(16.08,11.81),(17.45,11.81),(17.7,12.06),(17.7,13.91),(18.14,14.35),(19.39,14.35)],'ok',F)
retire('30394ab c42a975 bcc52d8 6697b6b 9eaa79b 5caa0f5 ec0cf9e 10462c8 9b6c6af',rd)
old['8b8c850'].SetEnd(vec((16.95,10.48)))
trace(rd,[(16.95,10.48),(18.17,11.7),(18.17,12.75),(18.82,13.4),(19.39,13.4),(19.865,13.4),(20.27,13.805),(20.27,15.755),(20.175,15.85),(20.175,16.38)],'ready',F)
retire('d9145c1',aon)
trace(aon,[(16.7,16.17),(17.1,15.77),(17.1,14.685),(16.79,14.375)],'aon',F,.35)
retire('f71c3e7 c7849f2 6393835 ae44db9 e9afc61 1efa645',g)
g19=(18.85,11.7)
g68=(18.38,13.74)
barrelmove('20adf2e',g68,g)
via(g19,g,'g19')
trace(g,[(19.39,12.45),(19.39,12.24),g19],'g19-pad',F,.3)
trace(g,[(19.52,12.5),(19.52,12.37),g19],'g76',B,.3)
trace(g,[(19.52,15.5),(19.52,14.88),g68],'g68',B,.3)
for k in ('b00397b','734f83a'):
    assert old[k].GetNetname()==aon
    old[k].SetWidth(300000)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
