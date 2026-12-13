from check_c1643_banco import *
p=ROOT/'rx1-u7-ponte'/NAME
assert sha(p)=='9aa78d4368bd29ba203cc09fb62900ab45b2623f85fee736f458f646cf9a8014'
q=ROOT/"rx1-u6-corridoio"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rx1-u6-corridoio/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rx1-u6-corridoio/'+label))))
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
pnet,nnet='USB_RX1_P','USB_RX1_N'
cc,cc2,en='CC_OUT1_N','CC_OUT2_N','USB_MAIN_ENABLE'
aon,g='+3V3_AON','GND'
uc='USB_CC2'
vb='VBUS_PROTECTED'
def unflash(k):
    old[k].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
# Shift the feed without reducing its width.
retire('2b67854 6f6b8b6 a5b9ac7 0929deb 8a5472b',vb)
trace(vb,[(12.5,15.2),(12.50,16.75),(12.17,17.92),(12.18,18.24),(12.256,18.72),(12.256,19.01),(12.265,19.7),(12.34,20.52),(12.50,21.55),(12.50,22.75)],'rail',I2,1.5)
# Separate the B.Cu through route from the enable.
eh,el=(13.77,17.698),(13.39,19.68)
retire('4c21cfd 8b61b00 c45ced8',en)
via(eh,en,'eh')
via(el,en,'el')
trace(en,[(11.4,19.51),(12.12,19.59),el],'enable-s')
trace(en,[el,(13.39,18.978),(13.77,18.598),eh],'enable-x',I3)
trace(en,[eh,(13.77,16.48),(13.8,16.45)],'enable-n')
# Preserve separate common returns at C1105 and at the CC2 change of layer.
g5,g2=(13.31,18.24),(14.055,19.895)
barrelmove('d62fbb5',g5,g)
unflash('d62fbb5')
barrelmove('1bf83ee',g2,g)
old['c64fd91'].SetEnd(vec(g5))
c2=(13.50,20.35)
barrelmove('d5d7882',c2,uc)
old['60433f8'].SetStart(vec(c2))
old['941b5d2'].SetEnd(vec(c2))
# Feed R603 locally beside U14.
place('R603',(15.113,16.882),180,B)
place('C1107',(16.54,16.8),-90,B)
retire('2ed8589 ff90bbc',cc)
retire('7bfa535 858ea45 89bc1e6 8f77e6c 8b54ec6 a6d8a16 b00397b 734f83a',aon)
retire('69a45f4 935e50d',g)
trace(aon,[(15.623,16.882),(15.978,16.882),(16.54,16.32)],'r-pull',B)
trace(aon,[(16.54,16.32),(16.8,16.07),(17.10,15.77)],'bypass',B,.3)
trace(g,[(16.54,17.28),(16.97,16.835),(17.75,16.95)],'g-bypass',B,.22)
trace(cc,[(14.603,16.882),(14.603,16.718),(15.054,16.267)],'pull',B)
c1o,c2o=(15.2,18.137),(14.38,18.168)
barrelmove('1746aa1',c1o,cc)
barrelmove('20e1cef',c2o,cc2)
unflash('1746aa1')
unflash('20e1cef')
old['0077e2d'].SetEnd(vec(c1o))
retire('a8f2e61',cc)
via((15.054,16.267),cc,'cc1-north')
old['0a56cdf'].SetStart(vec((15.054,16.267)))
retire('95086c3 cc06930',cc)
trace(cc,[(15.054,16.267),(15.35,16.563),(15.35,17.987),c1o],'cc1-x',I3)
via((14.842,17.57),g,'cc-return-s')
old['a3da3da'].SetEnd(vec((14.38,17.53)))
old['89f63ea'].SetStart(vec((14.38,17.53)))
old['89f63ea'].SetEnd(vec(c2o))
retire('3fc8404',cc2)
trace(cc2,[c2o,(14.38,18.38),(14.8,18.8)],'cc-f',F)
# Use the common ground next to C1646 on the east side of the connector pair.
retire('4b71d8b db52d25 8c00742',g)
trace(g,[(21.02,20),(21.02,19.4),(20.945,19.325)],'g46',B,.3)
# Route above U6's ground barrels.
p0,n0=(10.39,18.412),(11.14,18.954)
p1,n1=(19.987076,18.70),(20.18,19.46)
via(p1,pnet,'p1')
via(n1,nnet,'n1')
trace(pnet,[p0,(11.5,18.412),(11.788,18.70),p1],'p-mid')
trace(nnet,[n0,(11.37,18.954),(11.53,19.114),(19.56,19.114),(19.906,19.46),n1],'n-mid')
trace(pnet,[(19.2,19.2),(19.487076,19.2),p1],'p-mux',F)
trace(nnet,[(19.2,19.6),(20.04,19.6),n1],'n-mux',F)
old['bbbdcce'].SetEnd(vec((11.51,19.960)))
old['941b5d2'].SetStart(vec((11.51,19.960)))
via((15.85,16.159),g,'cc-return')
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
