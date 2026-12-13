from check_c1643_banco import *
p=ROOT/'rx1-u6-corridoio'/NAME
assert sha(p)=='af301d3ee0aa80298af52fe63a73022fbb6e6bd3100de69a6e2dee81f9f6762c'
q=ROOT/"rx2-mux-sud"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rx2-mux-sud/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rx2-mux-sud/'+label))))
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
pnet,nnet='USB_RX2_P','USB_RX2_N'
xp,xn='USB_RX1_P','USB_RX1_N'
tp,tn='MUX_TX2_P','MUX_TX2_N'
mp,mn='MUX_TX1_P','MUX_TX1_N'
cc,cc2,en='CC_OUT1_N','CC_OUT2_N','USB_MAIN_ENABLE'
aon,g='+3V3_AON','GND'
uc,uc1='USB_CC2','USB_CC1'
vb='VBUS_PROTECTED'
vs='CC_VBUS_SENSE'
ctl='USB_CC_ENABLE_N'
mode='USB_ORIENTATION'
muxe='USB_MUX_ENABLE_N'
lp='+1V1_LPDDR4'
def unflash(k):
    old[k].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
def ends(k,s,e):
    if s:old[k].SetStart(vec(s))
    if e:old[k].SetEnd(vec(e))
def below(k):
    for key in k.split():
        o=old[key]
        for getter,setter in ((o.GetStart,o.SetStart),(o.GetEnd,o.SetEnd)):
            x,y=xy(getter())
            setter(vec((x,y+.276)))
place('U6',(17,20.276),0,F)
# Keep the six existing exposed-pad holes in their original footprint locations.
for k in '599fb5f a39faf4 b2638eb 4ad0edb a3b0f49 c990208'.split():
    x,y=xy(old[k].GetPosition())
    barrelmove(k,(x,y+.276),g)
below('4db75f2 3045931 ccd2438 3d1af9e 13c9d19 05415cb e1f20dc 8708019 7f86d30')
# North-south bridge for enable. Free the eastbound inner path.
retire('a3581d6 fd6f0d0 b78032b',en)
g5=(13.236,18.24)
barrelmove('d62fbb5',g5,g)
ends('c64fd91',None,g5)
retire('49cd4e1 a8186c3 e5feb96 92146cb',vb)
trace(vb,[(12.5,16.75),(12.032,17.91),(12.032,18.138),(12.278,18.86),(12.256,19.01)],'feed',I2,1.5)
eh,el=(13.77,17.698),(13.39,19.68)
trace(en,[el,(13.39,19.08),(13.768,18.702),(13.768,17.7),eh],'enable',F)
# Take the protected supply from its local trunk, retaining the feed at R601.
retire('31658a7 6552bbf 341e80e 093af38 9bdb296 0b1166e cf51aa9 204fb4f 8bf6dd3 3941df7 4023436 d519dbf 88e1684 79972c2 7d935f8 d27f42b 375b185 de46fbc b5fd0ff 63ec5b5 077cc40 0c59902 f578723 dc0f670 48dc310',vb)
trace(vb,[(7,10.6),(9.8,10.7)],'source',I2,.68)
z0,z1,z2=(13.56,24.89),(14.6,22.8),(14.6,21.616)
barrelmove('4886511',z2,vb)
trace(vb,[z0,(14.46,23.99),z1,z2],'supply',I3,.3)
trace(vb,[(12.5,22.75),(13.55,22.75),z1],'tap',I2,.5)
retire('46179e7 15aec8b',vb)
trace(vb,[(14.8,21.076),(14.8,21.414),z2],'port',F)
# CC, orientation and enable.
ends('0077e2d',(15.2,19.076),None)
ends('1e166b2',(14.8,19.476),None)
retire('3da12a1 1e1d102 30c60cf',ctl)
trace(ctl,[(14.8,20.676),(14.195,20.676),(14,20.9)],'cc-enable',F)
ends('4fc8438',(15.2,21.762),(15.2,21.476))
ends('d64f8c1',(14.777,22.185),(15.2,21.762))
ends('31a72b1',None,(14.777,22.185))
c1=(15.665,22.043)
barrelmove('0f8ce81',c1,uc1)
retire('45db325 cec780a',uc1)
trace(uc1,[(15.6,21.476),(15.6,21.978),c1],'cc1',F)
ends('17aa626',(15.731,22.15),c1)
ends('201562a',None,(15.731,22.15))
barrelmove('473a7e7',(15.324,22.655),g)
unflash('473a7e7')
ends('b736f1e',None,(15.324,22.655))
unflash('0f8ce81')
unflash('a53858b')
unflash('4886511')
unflash('68f4b8b')
sense=(16.8,22.008)
barrelmove('a53858b',sense,vs)
ends('18d0651',(16.8,21.476),sense)
ends('28b4fa7',sense,None)
ends('ef5c1bf',None,(18,21.476))
assert xy(old['0816832'].GetEnd())==(18,21.2)
ends('9d1e7b7',(18.1,22.07),(18,21.97))
ends('9d7b4d4',None,(18.1,22.07))
ends('ef5c1bf',(18,21.97),(18,21.476))
ends('a575afc',(15.19,20.85),None)
retire('e055811',ctl)
trace(ctl,[(15.19,20.85),(15.19,21.17),(15.903,21.315),(16.232,21.965)],'cc-switch')
ends('05a890f',(16.232,22.295),(16.232,21.965))
ends('85fb206',(16.7,22.763),(16.232,22.295))
ends('293ae27',None,(16.7,22.763))
ori=(19.36,21.412)
barrelmove('a829d6f',ori,mode)
ends('6235d80',(19.36,21.076),ori)
ends('f4a7d7c',None,ori)
me=(19.789,20.661)
barrelmove('68f4b8b',me,muxe)
ends('593f8a5',(19.2,20.676),(19.65,20.676))
trace(muxe,[(19.65,20.676),me],'me',F)
ends('bd429e6',None,me)
# Common return adjacent to the bypasses. Keep the 0.50 mm connection through C1663.
capg=(17.586,16.204)
barrelmove('4fe8338',capg,g)
place('C1663',(19,17.36),180,B)
retire('70c3d94 08cec94 58a9c62',g)
trace(g,[(16.97,16.835),(17.39,16.62),capg],'bypass',B,.22)
trace(g,[(18.52,17.36),(18.52,17.25),(18.355,16.98),capg],'cap-ground',B,.3)
retire('285c80b 7b83dbd fc5cf7f ea27a79 517bde6',lp)
trace(lp,[(19.7,17.3),(19.6,17.4),(19.6,17.9)],'cap-trunk',B,.5)
# Rework the four differential approaches.
pt,nt=(16.282,18.356),(17.070,18.247)
pr,nr=(17.6,17.650),(18.139,18.188)
barrelmove('8cc9c1a',pt,tp)
barrelmove('b0c2ba7',nt,tn)
unflash('8cc9c1a')
unflash('b0c2ba7')
via(pr,pnet,'p-mux')
via(nr,nnet,'n-mux')
retire('08c44ee e851437 c43269a d92af9c b018848 8c9d705 f28972b 25a2c2e',tp)
retire('dee2423 cbff90b 095f290 97d2222 e8fcc8e 48c32bd f08f631 9dd1044 65542b3',tn)
trace(tp,[(16.8,19.076),(16.8,18.754),(16.532,18.486),pt],'tx2p',F)
trace(tn,[(17.2,19.076),(17.2,18.615),nt],'tx2n',F)
trace(pnet,[(17.6,19.076),(17.6,18.4),pr],'rx2p',F)
trace(nnet,[(18,19.076),(18,18.52),nr],'rx2n',F)
place('C601',(18.53,17.005),90,F)
place('C602',(19.48,17.232817),90,F)
ends('9c2ae15',None,(18.12,16.045))
ends('3d0fbab',(18.12,16.045),(18.53,16.455))
ends('aa427ad',(18.53,16.455),(18.53,16.525))
ends('a48558b',None,(19.48,16.752817))
retire('c2115b0 c0d5488 fff2aa1',mp)
retire('d9bab6a dceb9be',mn)
trace(mp,[(18.4,19.076),(18.4,18.68),(18.676,18.404),(18.676,17.86),(18.53,17.714),(18.53,17.485)],'tx1p',F)
trace(mn,[(18.8,19.076),(18.8,19.011),(19.626,18.185),(19.626,17.858817),(19.48,17.712817)],'tx1n',F)
trace(tp,[pt,(16.372538,17.575),(17.189,16.746),(18.226,16.746),(18.888,17.408),(19.5299,18.9445)],'tx2p-h',I2)
trace(tn,[nt,(17.068,17.489),(17.395,17.162),(17.975,17.162),(18.482,17.669),(19.03,19.23)],'tx2n-h',I2)
retire('7390af1 bb21bb8 4d1c542',xp)
retire('839d457 531678e 19d1715 d097263 193a4aa',xn)
xp0,xn0=(19.987076,18.7),(20.18,19.46)
trace(xp,[(11.788,18.7),(14.5,18.7),(14.9,18.90),(18.99,18.90),(19.39,18.70),xp0],'rx1p-h')
trace(xn,[(11.53,19.114),(14.36,19.114),(14.76,19.32),(18.433,19.32),(18.901,19.774191),(19.41,19.774191),(19.84,19.46),xn0],'rx1n-h')
trace(xp,[(19.2,19.476),(19.366,19.476),(19.987076,18.854924),xp0],'rx1p',F)

trace(xn,[(19.2,19.876),(19.735,19.876),xn0],'rx1n',F)
# RX2 uses the existing first transitions at U8. Keep the clamp branches.
p0,n0=(11.888,24.889),(12.458,24.568)
barrelmove('4168764',p0,pnet)
barrelmove('69cb2b0',n0,nnet)
ends('ccce32f',p0,None)
ends('d87bf6c',(11.916,24.43),p0)
ends('cedfcc8',None,(11.916,24.43))
retire('a67582f d4ce026',pnet)
trace(pnet,[(10.2,22.855),(10.357792,23.012792),(10.357792,23.567),(10.624792,23.834),(11.089,23.834),(11.57,23.45)],'p-delay',F)
retire('66123da c2d574e ab9dd7a 283f1f2 260d76a',nnet)
trace(nnet,[n0,(12.435,24.989),(12.301,25.306),(12.05,25.6)],'u8n')
ends('f28b7f7',None,n0)
# Skirt the exposed-pad array on In2.
retire('9abf18e 5c466da',tn)
retire('491c698 6544848 034e3c4',tp)
trace(tp,[(19.5299,18.9445),(19.177,20.529),(19.093,20.945),(18.85,21.309),(17.9345,22.3951)],'tx2p-s',I2)
trace(tn,[(18.76,20.43),(18.684,20.78),(18.496,21.061),(17.6,22.13)],'tx2n-s',I2)
trace(pnet,[p0,(12.102,25.114),(12.631,25.114),(12.824,24.971),(12.929,24.843),(12.978,24.726),(12.999,24.598),(13.012,24.465),(13.012,23.86),(12.875,23.22),(12.875,19.375),(13.029,19.221),(16.829,19.221),(17.6,18.45),pr],'rx2p-h',I3)
trace(nnet,[n0,(12.458,19.201),(12.854,18.805),(15.496,18.805),(15.814,18.487),(15.814,17.728167),(16.66,16.882167),(17.695,16.882167),(18.139,17.326167),nr],'rx2n-h',I3)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
