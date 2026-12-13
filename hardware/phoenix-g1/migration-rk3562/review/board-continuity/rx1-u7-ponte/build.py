from check_c1643_banco import *
p=ROOT/'tx1-u7-uscita'/NAME
assert sha(p)=='105a1786fe1b756c216adb70ff5ac413149dafc5d769c15f346ea5308ec6cd6b'
q=ROOT/"rx1-u7-ponte"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rx1-u7-ponte/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rx1-u7-ponte/'+label))))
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
vp,vn='USB_TX1_P','USB_TX1_N'
cc,cc2,en='USB_CC1','USB_CC2','USB_MAIN_ENABLE'
raw,g='VBUS_RAW','GND'
place('U7',(11.48,17.645),-90,F)
retire('516d5d1 5cec884 2d3a0a7',vp)
retire('e9df1cb 05e17fa 7c9378b',vn)
trace(vp,[(10.483345,16.395),(10.635,16.395),(10.885,16.645),(11.08,16.645)],'txp',F)
trace(vn,[(10.415,17.06),(10.6,17.06),(10.685,17.145),(11.08,17.145)],'txn',F)
retire('4c00ef2 ce782e7 cf093ec 3dda874',g)
trace(g,[(10.524,17.708),(10.72,17.645),(11.08,17.645),(11.88,17.645),(12.48,17.625)],'g7',F,.36)
barrelmove('97f91de',(10.524,17.708),g)
# Move the common connector return up into the space between the shield and RX1.
g1=(7.155,16.666)
barrelmove('0e836e3',g1,g)
retire('a5b4c30 a3b171f 8fbbdb9',g)
trace(g,[(6.25,16.95),(6.51,16.95),(6.794,16.666),g1,(7.39,16.666),(7.724,17),(7.95,17)],'g1',F)
# Preserve the two raw input barrels and the 1.50 mm trunk.
retire('160adbb 3469061 d683d56 af982c7 4f31d8f 3f9231e',raw)
retire('e732909 a38c665 5745e36 9b43408 4ad5973 18a42cd',vp)
retire('8e28bec 90866f7 fbf4244 4d47a6c 66adc25 98c5b9a',vn)
trace(vp,[(7.94,17.5),(8.29,17.5),(8.45,17.424),(9.479,16.395),(10.483345,16.395)],'p-row',F)
trace(vn,[(7.94,18),(8.29,18),(8.606,17.85),(9.577888,16.878112),(9.943112,16.878112)],'n-row',F)
v1=(7.1005,18.7255)
barrelmove('b8911a1',v1,raw)
trace(raw,[(6.95,18.75),v1],'b9',F,.3)
trace(raw,[(3.8,18.2),(5.5,18.2),(6.105,18.68)],'trunk',I2,1.5)
# Reinforce each shoulder of the two-barrel branch up to the narrow connector crossing.
trace(raw,[(6.105,18.68),(6.335,18.684)],'shoulder',I2,1.10)
trace(raw,[(6.335,18.684),(6.51,18.689)],'shoulder2',I2,.84)
trace(raw,[(6.51,18.689),(6.89,18.696),(7.12,18.728),(7.57,18.728)],'rail',I2,.62)
trace(raw,[(7.57,18.728),(7.69,18.68),(7.82,18.55)],'flare',I2,.73)
trace(raw,[(7.82,18.55),(8.47,17.9),(9.08,17.9),(9.17,17.99)],'collect',I2,.96)
trace(raw,[(9.17,17.99),(9.25,18.236)],'tap',I2,.62)
trace(raw,[v1,(7.490,18.5),(8.375,18.5),(8.917,18.24),(9.25,18.236)],'port',F,.3)
v2=(9.25,18.236)
barrelmove('c5b7296',v2,raw)
# Clear A5 and the access to the clamp.
c1=(8.91,18.89)
barrelmove('c612288',c1,cc)
retire('03feeb9 8f99cd1 f23ed67 23daf3c',cc)
trace(cc,[(8.6,19),c1],'cc-f',F)
trace(cc,[c1,(9.79,18.89),(10.22,19.32)],'cc-in',I2)
dm,dp='USB_DM','USB_DP'
d2=(8.636,20.324)
barrelmove('5714d84',d2,dm)
d1=(7.05,19.476)
barrelmove('e0ba505',d1,dm)
old['68bed52'].SetEnd(vec(d1))
old['d099ed9'].SetStart(vec(d1))
old['d099ed9'].SetEnd(vec(d2))
retire('25a6293 2b13c72 294ecc8 715258e',dp)
trace(dp,[(6.77,20.18),(6.94,20.06),(7.26,20.01),(7.47,19.82),(7.94,19.5)],'dpB',F)
old['8d673f0'].SetEnd(vec(d2))
retire('51d4da8 379889a edbf05c f4dfd3c',dm)
trace(dm,[d2,(8.943,19.847),(9.30,19.755),(9.60,19.76),(10.32,19.911)],'dm',F)
retire('fbcf173 0f8c2bb 8e2f790',dp)
trace(dp,[(8.44,19.5),(8.75,19.421),(8.948,19.421),(9.30,19.34),(9.62,19.343),(10.37,19.49)],'dp',F)
# Route slow enables and CC2 south of the shielded row.
retire('8540595 64946bb ae5f606 11edbd3 157dd7c 1e569d4 e44e4b7 d82efdb',en)
trace(en,[(4.4,21.1),(5.47,20.03),(7.36,20.03),(8.026,19.364),(9.30,19.364),(10.05,19.51),(11.40,19.51),(12.60,18.31),(12.6,16.45)],'enable')
retire('caddc74 3b2e815 757e693',cc2)
trace(cc2,[(7.164,20.75),(8.256,19.781),(9.24,19.781),(10.06,19.93),(11.62,19.93),(13.662,20.017)],'cc2')
pa,na=(7.152,17.320),(7.164,17.999)
pz,nz=(10.39,18.412),(11.14,18.954)
for site,net,label in ((pa,pnet,'pa'),(na,nnet,'na'),(pz,pnet,'pz'),(nz,nnet,'nz')):
    via(site,net,label)
trace(pnet,[(6.24,17.75),(6.666,17.75),(6.827,17.589),(6.986,17.32),pa],'p-in',F)
trace(nnet,[(6.24,18.25),(6.733,18.25),(6.984,17.999),na],'n-in',F)
trace(pnet,[pa,(7.7,17.32),(8.297888,16.722112),(8.62,16.722112),(9.217888,17.32),(9.867,17.32),(10.32,18.412),pz],'p-mid')
trace(nnet,[na,(7.572,17.999),(7.844,17.727),(9.582,17.727),(9.785,18.18),(9.785,18.67),(10.069,18.954),nz],'n-mid')
trace(pnet,[pz,(10.89,18.145),(11.08,18.145)],'p-esd',F)
trace(nnet,[nz,(11.08,18.894),(11.08,18.645)],'n-esd',F)
old['f87fe1f'].SetStart(vec((9.943112,16.878112)))
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
