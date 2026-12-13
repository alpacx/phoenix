from check_c1643_banco import *
p=ROOT/'partitore-ddr-nord'/NAME
assert sha(p)=='946af05f69fcf1a1b613f446cdcfd72e9685ee4ef09b6f5f09bcdd551ac60632'
q=ROOT/"mdi3-lancio-phy"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/mdi3-lancio-phy/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/mdi3-lancio-phy/'+label))))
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
g='GND'
v='+1V0_PHY'
# Preserve both original parallel barrels and the full-width feeds at the PHY.
place('C513',(65.97,36.16),0,B)
retire('ec26526 7b7bbd3 525834c 2d5adc2',v)
retire('1e52273 7e52703 6189c89 8950041',g)
va=(64.17,34.55)
vb=(64.69,35.71)
barrelmove('ef325ad',va,v)
barrelmove('e080ef9',vb,v)
trace(v,[(64.,33.9),(64.,34.38),va],'power-phy',F)
trace(v,[va,(64.69,35.07),vb],'power-tie',F,.40)
trace(v,[(64.86,33.94),(65.01,34.09),(65.01,35.85)],'power-bottom',B,1.55)
trace(v,[(64.96,33.20),(65.01,35.85)],'power-internal',I3,1.55)
trace(v,[va,(65.01,34.55)],'lower-tie',B,.60)
trace(v,[va,(65.01,34.55)],'inner-tie',I3,.60)
trace(v,[vb,(65.14,36.16),(65.49,36.16)],'cap513',B,.4)
trace(g,[(66.45,36.16),(66.48,36.13),(66.48,34.75)],'g513',B,.3)
gc=(63.758,35.163)
barrelmove('c247f44',gc,g)
trace(g,[(63.213644,34.925767),gc],'g512',F,.28)
trace(g,[(63.29,34.42),(63.29,34.695),gc],'g522',B,.28)
cfg='PHY_CFG_LDO1'
barrelmove('e84e004',(63.75,36.40),cfg)
retire('e357ae5 c2cd3b9',cfg)
trace(cfg,[(63.15,35.35),(63.75,35.95),(63.75,36.40)],'cfgi',I2)
trace(cfg,[(63.75,36.40),(64.10,36.75),(64.55,36.75)],'cfgf',F)
place('R529',(73.13,37.5),0,F)
retire('8fa2165 86f9a47 ba8981a f80e8f9',g)
retire('3f1b783 9839c71 a35cba9 b3cbd80 eca17b3 ef8e7d9',cfg)
trace(cfg,[(69.6,38.85),(70.65,38.85),(72.00,37.5),(72.62,37.5)],'cfg',F)
trace(g,[(73.64,37.50),(75.2,37.50)],'g529',F,.25)
# Terminate RESET at its existing barrel below R515.2.
rst='PHY_RESET_N'
place('C501',(68.87,30.23),180,B)
retire('baf7bcc',g)
retire('132c0ae 27d715b 5aa092c 6fe8aec 7183518 9191470 bea1dad d3a2a61 dec9f93 fb274dd 06f4be3 9097ad1 0249ca6 04b9a7f 0b4add7 0e23b8e 0f1c2e4 1105386 1220962 1e063fe 20667ea 20f4df1 21a5162 222368b 26d94ff 2eec531 2f6184b 313888d 339d067 3626b0b 37e1ed3 38918e8 3a2fd0b 3ca35a8 3e4643d 4176d2c 4274e4b 4630561 472b343 4a7d469 4a7e880 4c3f8e4 545d68d 5655335 5769dc2 593e0f8 59675e5 5b79535 616856f 63cf90a 6668b26 6739d0e 6871e26 6a57464 6a77a81 6d9b5fb 7086383 72f8aa0 7306233 7324a47 748130d 7676654 78cedaa 79a9b2c 7a1a2ec 7cf9b51 7d6602f 829f6a4 82b79aa 82d47e2 842dcdd 8851d58 88bff58 8a816f3 8ed2dc1 93936bf 9488be3 9ec7776 9f19214 a20d380 a2e3a3c a3f594a aafb474 ab71ee3 afb3830 b39da0c b501480 b65b422 c386a79 c3c75c8 c5e3d77 c65ab71 caf53e0 cb5f842 ccc322a cdf694a dbbdd6f e0ff265 e2d1b3b e6540b2 e9cf119 ebd3195 ed77d0a f034b30 f07c4c7 f2fee25 f57127d f7e6d72 f7ecd8a',rst)
trace(rst,[(69.35,30.23),(69.35,30.98)],'reset',B)
trace(g,[(68.39,30.23),(68.36,30.26),(68.36,31.20)],'g501',B,.26)
# Shorten the path between the tap and its capacitor.
tap='ETH_CENTER_TAP'
place('C531',(72.01,30.10),0,F)
retire('b6edafc',g)
retire('14ea832 2441891 2709322 3a36ac9 6317cef 641da52 758d76c 7913366 7e5fa5f 86c7c3b 8d26ba4 97faa78 9a6cf25 a1a4c58 af25e18 afc6a4c be08fe1 c22bba9 c3509d1 c42b618 c54f11f cc82133 d44f21d d6b3ed1 d95f846 dae5261 e1595d4 e8b31a8 eb351e2 ebf2342 f7d1337 fc0d401',tap)
trace(tap,[(69.81,25.72),(70.70,26.61),(70.7,28.71),(71.53,29.54),(71.53,30.10)],'tap',F,.30)

trace(g,[(72.49,30.10),(72.49,29.70),(71.5,28.71),(71.5,27.89)],'g531',F,.30)
via((78.135,23.53),g,'mdi3-ground')
rail='+3V3_PHY'
barrelmove('1c8521b',(72.815,32.204),rail)
old['1e8335b'].SetEnd(vec((72.815,32.204)))
old['fcfaa22'].SetStart(vec((72.815,32.204)))
# Keep the chassis link between the two through transitions.
retire('fe3107f','CHASSIS')
trace('CHASSIS',[(76.4,13.02),(76.4,22.94),(76.712,23.252),(76.712,24.788),(76.4,25.10),(76.4,26.98)],'shield',I3,.4)
scl='I2C0_SCL'
sda='I2C0_SDA'
sv=(73.16,27.87)
barrelmove('2351801',sv,scl)
retire('85656a4 75450b3',scl)
trace(scl,[(71.30,25.40),(71.30,25.87),(73.16,27.73),sv],'sclf',F)
trace(scl,[sv,(74.9,29.61),(75.55,30.80)],'scli',I2)
retire('f3cdb36 64b0127 336cdae',sda)
trace(sda,[(71.875,26.925),(72.57,27.62),(72.57,28.15),(72.87,28.45),(72.875,29.775)],'sdai',I2)
pnet,nnet='ETH_MDI3_P','ETH_MDI3_N'
vp=(76.115,23.802122)
vn=(77.31,24.09)
for key in 'bcf1a1e 8d0cc17 9ab9eb3 f2c97a6 5f693a1 c032e11 1428bf5'.split():
    t=old[key]
    for end,setter in [(t.GetStart(),t.SetStart),(t.GetEnd(),t.SetEnd)]:
        x,y=xy(end)
        if 22.25<y<=24.:setter(vec((x,y-.197878)))
via(vp,pnet,'tp')
via(vn,nnet,'tn')
trace(pnet,[(64.4,33.4),(64.4,33.89),(65.51,35.00),(65.51,35.51),(67.42,37.42),(67.66,37.42),(67.90,37.66),(67.90,37.925661),(68.14,38.165661),(68.58,38.165661),(68.82,37.925661),(68.82,37.66),(69.06,37.42),(71.48,37.42),(73.56,35.34),(73.56,33.96),(73.88,33.64),(73.88,30.371),(74.397,29.854),(74.397,28.683),(74.226,28.512),(74.226,27.546),(73.46,26.78),(73.46,25.64),(75.297878,23.802122),vp],'mdip',F)
trace(nnet,[(64.8,33.4),(64.8,33.70),(65.93,34.83),(65.93,35.34),(67.59,37.),(71.30,37.),(73.14,35.16),(73.14,33.78),(73.46,33.46),(73.46,30.211),(73.977,29.694),(73.977,28.855),(73.806,28.684),(73.806,27.72),(73.04,26.954),(73.04,25.46),(75.27,23.23),(76.45,23.23),vn],'mdin',F)
# Make the negative take-off an explicit node of the original diagonal.
old['22c9f1d'].SetEnd(vec(vn))
trace(nnet,[vn,(77.50,23.90)],'negative-jack',B)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
