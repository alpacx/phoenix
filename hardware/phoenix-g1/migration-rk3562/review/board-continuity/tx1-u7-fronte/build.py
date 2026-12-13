from check_c1643_banco import *
p=ROOT/'pmu-u431-c465'/NAME
assert sha(p)=='52856daef15fbbba074c008ce0f0e8abd67582c92276285305fe7ca3198b2885'
q=ROOT/"tx1-u7-fronte"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/tx1-u7-fronte/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/tx1-u7-fronte/'+label))))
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
# Swap the positions of U7 and U9. Both clamps stay on F.Cu.
dp,dm,cc1,cc2='USB_DP','USB_DM','USB_CC1','USB_CC2'
vp,vn='USB_TX1_P','USB_TX1_N'
vb='VBUS_RAW'
place('U7',(10.625,17.395),-90,F)
place('U9',(11.72,20.49),-90,F)
retire('f76cdd5 1ff4e7f f07d4b6 1ed26ce f8ff26e 0f37ac4 5f5d582 8741a3e 3516e49 7d8c096 3a68563 d1dfab9 0a63cbe',dp)
retire('42a7d85 1a66891 d5d839d 252612c 684bb2f f4e6e80 99e5047',dm)
retire('2bc51ed 7284835 87e1829 4bf3abb ab69c38 28989b7 a9b2025 71e5fb2 fb8b01f f6cdfdf c831131 c1f3916 48cfe75 6372062',cc1)
retire('b12a893 d49a00e 18a406c 03b68c5 10279e9 bb32242 39a1bab 25b359f 094f87e 6493e57 f6a7652 0ec7aba 5887ddc',cc2)
retire('cd8627a 3239294 9b5b364 aae2d7a 2d883ee 499d0b5 8b3c324 8c46a67 4fd52d8 19f21f8 69c56c8 554bd62 9bdd7d1','GND')
# Ground on the existing local returns.
G=(9.3,20.3)
barrelmove('3288e1e',G,'GND')
trace('GND',[(10.225,17.395),(11.025,17.395),(11.522,17.395),(12.98,17.75)],'g7',F,.36)
trace('GND',[G,(9.68,20.343),(10.36,20.46),(10.822,20.462)],'g9a',F)
trace('GND',[(10.822,20.462),(11.32,20.49),(12.12,20.49)],'g9',F,.3)
# Add a short ground return at the right-hand clamp pad.
via((11.522,17.395),'GND','clamp')
via((10.822,20.462),'GND','clamp9')
retire('d7c424f','VBUS_PROTECTED')
trace('VBUS_PROTECTED',[(12.5,11),(12.5,15.2),(12.66,16.9),(12.66,17.32),(12.58,17.82),(12.5,18.6),(12.5,22.75)],'rail',I2,1.5)
# Retain both 0.60/0.30 VBUS barrels. Maintain the 1.5 mm collector on In2.
V1=(7.11,18.69)
V2=(9.263,18.36)
barrelmove('b8911a1',V1,vb)
barrelmove('c5b7296',V2,vb)
retire('74302a8',vb)
old['af982c7'].SetEnd(vec((9.016,18.5)))
trace(vb,[(9.016,18.5),V2],'vbus',F,.3)
# Centre the tap on V1 between the two connector rows.
retire('db7f7d0',vb)
trace(vb,[(6.95,18.75),V1,(7.3,18.5)],'left-vbus',F,.3)
old['af982c7'].SetStart(vec((7.3,18.5)))
trace(vb,[(7.11,18.2),V1],'tap',I2,.62)
old['ae5f606'].SetEnd(vec((7.82,17.23)))
old['8540595'].SetStart(vec((7.82,17.23)))
old['8540595'].SetEnd(vec((5.95,19.10)))
old['e44e4b7'].SetStart(vec((5.95,19.10)))
for k in ('3288e1e','c5b7296','b8911a1'):
    old[k].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
# Straight connector launches, identical diagonal excursions, no extra layer transitions.
for label,net,y,x in [('p',vp,17.5,8.412),('n',vn,18.0,8.689817)]:
    z=round(y-1.105,6)
    trace(net,[(7.94,y),(x,y),(x+.225,y-.225)],label+'-land',F,.25)
    trace(net,[(x+.225,y-.225),(x+.73,z+.375)],label+'-pair',F,.3)
    trace(net,[(x+.73,z+.375),(x+.85,z+.255)],label+'-approach',F,.25)
    trace(net,[(x+.85,z+.255),(x+1.105,z),(10.225,z)],label+'-esd',F,.2)
# Rejoin the existing connector pads directly at U9. No remote branches on USB2.
trace(dp,[(7.94,19.5),(8.44,19.5),(9.016,19.368),(9.76,19.368),(10.37,19.49),(11.32,19.49)],'dp',F)
trace(dm,[(8.635,20.26),(8.94,19.846),(9.16,19.773),(9.60,19.773),(10.32,19.911),(10.85,19.911),(11.32,19.94)],'dm',F)
C1=(10.55,18.944)
C2=(10.70,21.107)
via(C1,cc1,'cc-in')
barrelmove('3a43051',C2,cc1).Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
trace(cc1,[(8.6,19),(9.015,18.964),(9.83,18.964),C1],'cc1-in',F)
trace(cc1,[C1,(10.22,19.32),(10.31,20.54),(10.46,20.89),C2],'cc1-link',I2)
trace(cc1,[C2,(10.956,20.99),(11.32,20.99)],'cc1-pad',F)
trace(cc1,[C2,(11.47,20.975),(11.6,20.85)],'cc1-out',B)
# Shorten the path to U9.5 and stitch the transition back to the mux.
C3=(13.662,20.017)
barrelmove('d5d7882',C3,cc2).Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
via((13.685,19.27),'GND','cc2-return')
retire('726e3d9 57ae9e7 80ee623 3c4d3d6 0ba73e5',cc2)
trace(cc2,[(7.164,20.75),(8.44,19.658),(10.47,19.59),C3],'cc2-b',B)
trace(cc2,[C3,(13.15,20.529),(13.15,21.31),(13.15,22.25)],'cc2-out',F)
trace(cc2,[(11.32,21.49),(11.32,21.68),(11.575,21.935),(12.525,21.935),(13.15,21.31)],'cc2-pad',F)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
