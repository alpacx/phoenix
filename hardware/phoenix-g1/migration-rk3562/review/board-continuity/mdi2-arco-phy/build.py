from check_c1643_banco import *
p=ROOT/'mdi3-lancio-phy'/NAME
assert sha(p)=='378c575482ff132c0cdf08286541882883905e04625e1c78635600e45286014c'
q=ROOT/"mdi2-arco-phy"/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/mdi2-arco-phy/'+key+'/'+str(i)))))
        b.Add(t)
def via(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/mdi2-arco-phy/'+label))))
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
v='+1V0_PHY'
g='GND'
cfg='PHY_CFG_LDO1'
place('C512',(61.97,35.765),-90,F)
retire('0cd04c2 1e90385 3259a8f 3f9f79b 5337958 565092c 5fa624f 604bb06 60b54a6 6fc768e 7b95ed5 7fa8e61 8164923 81a8b38 896d390 a577c17 b097ad0 b4c692b cd844e5 ed91941 ee2fdd5 f12a83a',v)
retire('00ad6a3',g)
barrelmove('c247f44',(63.758,35.47),g)
old['a7ff7ce'].SetEnd(vec((63.758,35.47)))
trace(v,[(62.,33.4),(62.,34.4),(61.9,34.5)],'phy3',F)
trace(v,[(61.90,34.5),(62.45,34.5)],'pbridge',F,.40)
trace(v,[(61.97,34.5),(61.97,35.285)],'c512',F,.30)
barrelmove('182f4bc',(61.38,36.08),g)
trace(g,[(61.97,36.245),(61.38,36.08)],'g512',F,.30)
cv=(62.84,36.655)
barrelmove('e84e004',cv,cfg)
retire('1abf755 61d6f8b db279ea 0f7c242 828ca21',cfg)
trace(cfg,[(61.9,35.35),(62.14,35.59),(62.14,36.19),(62.605,36.655),cv],'cfgi',I2)
trace(cfg,[cv,(63.475,37.29),(64.05,37.29),(64.32,37.02),(64.32,36.75),(64.55,36.75)],'cfgf',F)
sda='PMIC_SDA'
retire('1a1022a 3cafd03 088292b',sda)
trace(sda,[(63.7,38.4),(64.40,37.70),(72.48,37.70),(75.30,34.88),(75.30,33.60)],'south',I2)
retire('025faf7','PMIC_INT_N')
trace('PMIC_INT_N',[(69.60,38.80),(72.64,38.80),(74.40,37.04),(74.40,36.4)],'int',I2)
barrelmove('36ca8b0',(74.55,30.868),g)
bus='I2C0_SDA'
barrelmove('a4c4e98',(74.575,31.765),bus)
old['60f3ed5'].SetStart(vec((74.575,31.765)))
retire('4f2affa 6eb6b16 7c21c7b',bus)
trace(bus,[(72.57,28.15),(72.735,28.315),(72.735,29.925),(74.575,31.765)],'sda',I2)
scl='I2C0_SCL'
retire('13b23b4 8783e54 b8ccb6a',scl)
trace(scl,[(73.16,27.87),(73.16,28.50),(75.56,30.90),(75.56,31.68)],'scl',I2)
xp='EXP_I2C_SDA'
retire('5f4a02d 9209222 1b6ef4e',xp)
trace(xp,[(74.,29.7),(73.885,29.815),(73.885,31.89),(74.1,32.105),(74.1,34.3)],'exp-mid',I3)
trace(xp,[(74.7,15.8),(74.7,20.80),(75.75,21.85),(75.75,23.08),(74.85,23.98),(74.85,26.51)],'exp',I3)
pnet,nnet='ETH_MDI2_P','ETH_MDI2_N'
p0=(62.72,35.985)
n0=(63.63,36.645)
p1=(74.50,22.565)
n1=(75.20,22.602279)
for net,label,x,y in [(pnet,'p',p0,p1),(nnet,'n',n0,n1)]:
    via(x,net,'phy-'+label)
    via(y,net,'jack-'+label)
trace(pnet,[(63.2,33.4),(63.2,33.85),(63.12,33.93),(63.12,34.725),(62.76,35.085),(62.76,35.945),p0],'p-launch',F)
trace(nnet,[(63.6,33.4),(63.6,34.04),(63.54,34.10),(63.54,34.905),(63.18,35.265),(63.18,35.66),(63.63,36.11),n0],'n-launch',F)
trace(pnet,[p0,(63.07,35.985),(63.13,36.045),(63.87,36.045),(64.175,36.35),(65.25,36.35),(65.44,36.16),(65.44,36.022279),(65.63,35.832279),(66.20,35.832279),(66.39,36.022279),(66.39,36.16),(66.58,36.35),(66.90,36.35),(67.42,36.87),(71.32,36.87),(73.15,35.04),(73.15,33.74),(74.57,32.32),(75.81,32.32),(76.18,31.95),(76.18,30.915),(73.815,28.55),(73.815,27.625),(73.135,26.945),(73.135,25.65),(74.426,24.359),(74.426,22.639),p1],'p-arc',I2)
trace(nnet,[n0,(63.755,36.77),(66.72,36.77),(67.24,37.29),(71.5,37.29),(73.57,35.22),(73.57,33.92),(74.75,32.74),(75.99,32.74),(76.60,32.13),(76.60,30.745),(74.235,28.38),(74.235,27.445),(73.555,26.765),(73.555,25.83),(74.86,24.525),(74.86,23.235),(75.20,22.895),n1],'n-arc',I2)
retire('344b33f 14d8cb0',pnet)
retire('d29253a 1fd94b9',nnet)
trace(pnet,[(74.7,21.08),(74.7,21.67),(74.50,21.87),p1],'p-jack',B)
trace(pnet,[p1,(74.5,23.73),(74.33,23.90)],'p-stub',B)
trace(nnet,[(75.14,19.22),(75.14,21.28),(75.20,21.34),n1],'n-jack',B)
trace(nnet,[n1,(75.20,23.685),(74.885,24.)],'n-stub',B)

retire('4a2b97c 973a07c 2f3680d',nnet)
trace(nnet,[(72.35,19.36),(72.954706,18.755294),(74.675294,18.755294),(75.14,19.22)],'negative',B)

via((76.88,29.75),g,'g-east')
via((72.165,30.655),g,'g-west')
retire('1e8335b','+3V3_PHY')
trace('+3V3_PHY',[(68.8,26.8),xy(old['4830e07'].GetStart()),(71.23,30.55),(72.815,32.204)],'phy-feed',I2)
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
