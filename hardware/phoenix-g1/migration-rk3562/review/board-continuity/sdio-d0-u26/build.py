"""Phoenix sdio-d0-u26."""
from check_c1643_banco import *
p=ROOT/'sdio-cmd-u25'/NAME
assert sha(p)=='5bd0bb31164b09a69b2dfcee3a475210c496ff263896268d43d26f31062c13cc'
q=ROOT/'sdio-d0-u26'/NAME
q.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
    shutil.copyfile(p.parent/nm,q.parent/nm)
b=load(p)
B=pcb.B_Cu
F=pcb.F_Cu
def trace(net,path,key,layer=B,w=.2):
    for i,(a,z) in enumerate(zip(path,path[1:])):
        t=pcb.PCB_TRACK(b)
        t.SetStart(vec(a)); t.SetEnd(vec(z))
        t.SetLayer(layer); t.SetWidth(round(w*1e6))
        t.SetNet(b.FindNet(net))
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-d0-u26/'+key+'/'+str(i)))))
        b.Add(t)
def place(ref,pos,ang):
    f=b.FindFootprintByReference(ref)
    if f.GetLayer()!=B:
        f.Flip(f.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(ang)
    f.SetPosition(vec(pos))
    return f
old={uid(t)[:8]:t for t in b.GetTracks()}
assert len(old)==len(b.GetTracks())
def retire(keys,net):
    for k in keys.split():
        assert old[k].GetNetname()==net
        b.Delete(old[k])
def barrel(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-d0-u26/'+label))))
    b.Add(t)
def shift(key,site):
    v=old[key]
    v.SetPosition(vec(site))
    v.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
I2=pcb.In2_Cu
I3=pcb.In3_Cu
d0=(51.018,22.114)
d1=(50.858,22.802)
wake=(50.193,22.867)
j0=(53.345,23.431)
j1=(53.424,24.121)
g0=(53.471,24.843)
v0=(60.416,26.581)
io=(60.031,27.114)
d1load=(59.760,26.495)
gload=(59.359,27.020)
phy=(54.513,26.754)
phy2=(54.629,27.315)
for pt,tag in [(d0,'u26'),(j0,'relay'),(v0,'load')]:
    barrel(pt,'WIFI_D0',tag)
for key,pos in [('9ca2fb6e',d1),('072d45d2',wake),('cd5e5fc1',j1),('0503a5a8',g0),('eb79b47e',io),('3b941791',phy),('177913e7',phy2)]:
    shift(key,pos)
b.FindFootprintByReference('R2011').SetPosition(vec((49.168,21.774)))
old['aefc5e74'].SetEnd(vec((49.678,21.774)))
old['a92ceb5a'].SetEnd(vec((48.959,22.410)))
b.FindFootprintByReference('C1639').SetPosition(vec((49.062,23.126)))
old['64326b58'].SetStart(vec((49.542,23.126)))
old['f2665f33'].SetStart(vec((48.582,23.126)))
retire('aa89eb80 43f6f87a','EXP_I2C_SCL')
trace('EXP_I2C_SCL',[(48.548,22.501),(48.548,22.174),(48.78,21.92),(49.02,21.464),(49.46,20.0)],'scl',I3)
retire('a9a2fab7 bf00d64f 12f61ee9','+3V58_WIFI')
trace('+3V58_WIFI',[(50.905,20.04),(50.021,21.43),(49.572,22.241),(49.445,22.426),(49.356,22.65),(49.332,22.867),(49.332,23.225),(49.7,24.2),(49.7,24.9)],'3v58',I3,1)
retire('daa6213e 15210db8 3795b6b1','WIFI_HOST_WAKE')
trace('WIFI_HOST_WAKE',[(49.475,22.325),(49.575,22.425),(49.751,22.425),wake],'wake',F)
trace('WIFI_HOST_WAKE',[wake,(48.81,23.74)],'wake2',I2)
# D1 reaches the first barrel below the new D0.
retire('308da2f2 561714bb eb375132 04942bd3 ae122967 1c444f4b','WIFI_D1')
trace('WIFI_D1',[(48.959,22.410),(50.509,22.410),(50.858,22.759),d1],'d1B')
trace('WIFI_D1',[d1,(51.962,22.802),(52.802,23.806),(53.117,24.121),j1],'d1i2',I2)
trace('WIFI_D0',[(49.0,21.5),(49.574,21.5),(50.068,21.994),(50.898,21.994),d0],'d0F',F)
trace('WIFI_D0',[d0,(52.285,22.114),(53.345,23.174),j0],'d0i2',I2)
retire('bee007b5 4d73d6f7 94324110 608b29a3 a436fb6c 3cce4ec2','+3V3_IO')
trace('+3V3_IO',[(54.15,23.7),(54.20,24.322),(54.142,24.966),(53.915,25.348),(53.57,25.482),(53.35,25.45)],'io2',I2,.5)
old['65014aeb'].SetEnd(vec(g0))
retire('b4a6276b f848be50','GND')
trace('GND',[(53.95,24.35),g0],'g0',B,.3)
retire('7aa2f91d a0d84f43 6f819404 ac3ae85c bfb23251','+3V3_PHY')
trace('+3V3_PHY',[(53.485,26.95),(54.39,26.95),(54.605,27.089)],'supplyF',F,1.05)
trace('+3V3_PHY',[(54.985,26.2),phy,(54.596,27.066)],'supply2',I2,1.05)
trace('+3V3_PHY',[(54.465001,27.675),phy2],'sense',I2)
retire('b393ac6b 7a307a35 6f95106d 4939fcb2 5b47bcdd 17fa0852 145e8ae8 95932169 1393d98d a47e10c2','WIFI_D1')
trace('WIFI_D1',[j1,(53.969,24.126),(54.155,24.312),(54.155,25.643),(54.991,26.384),(55.165,27.35),(55.537,27.722),(56.768,27.722),(57.92,26.53)],'d1i3',I3)
trace('WIFI_D0',[j0,(54.358,23.431),(54.67,23.743),(54.67,25.404),(55.484,26.218),(55.484,26.781),(55.927,27.251),(56.469,27.251),(57.826,25.882),(59.903,25.882),(60.445,26.424),v0],'d0i3',I3)
trace('WIFI_D0',[v0,(60.6,26.549),(60.6,26.032)],'loadB')
retire('0e62f2bc 45192200','+3V3_IO')
trace('+3V3_IO',[io,(60.242,27.265),(60.79,27.265),(61.39,26.658),(61.39,26.03)],'bias3',I3,.25)
old['07ed90b5'].SetStart(vec((61.39,26.03)))
trace('+3V3_IO',[io,(60.265,27.241),(60.445,27.461),(60.445,27.707)],'biasB',B,.25)
shift('c81192c4',d1load)
shift('ed859b5d',gload)
old['c7f898b7'].SetEnd(vec(d1load))
old['22b0c214'].SetEnd(vec(d1load))
old['92ffc622'].SetEnd(vec(gload))
old['610dedcd'].SetStart(vec((59.327,28.180)))
trace('PHY_SW',[(59.327,28.180),(59.804,28.231)],'neck',F,1.55)
trace('PHY_SW',[(59.804,28.231),(60.66,28.225)],'launch',F,1.05)
old['e25ed4be'].SetEnd(vec((52.48,24.07)))
old['bd1bb943'].SetStart(vec((52.52,24.47)))
trace('+5V_MAIN',[(52.48,24.07),(52.52,24.47)],'five3',I3,1)
retire('61cc805c c07f0cf0 0188731a b9227e2e 12ab7d38 9b48e545 c7c6a43b 311541af','WIFI_BUCK_SW')
trace('WIFI_BUCK_SW',[(57.9,25.6875),(57.9,26.575),(58.189,26.864),(58.47,26.999),(58.935,27.755),(59.248,28.084),(59.515,28.084)],'switch',B,.5)
barrel((63.157,23.178),'GND','CMD_return')
old['7ba5b7de'].SetEnd(vec((63.444,22.0)))
old['098e0084'].SetStart(vec((63.444,22.0)))
old['098e0084'].SetEnd(vec((64.744,23.3)))
old['8807f5c4'].SetStart(vec((64.744,23.3)))
retire('9240fbbe','+5V_MAIN')
trace('+5V_MAIN',[(60.06875,25.06875),(60.037,25.316),(59.474,25.759),(59.213,25.949),(59.079,26.101),(58.683,26.655),(58.3,27.06)],'five',I2,.8)
# Recover plot clearance on the two close approaches.
old['7ba5b7de'].SetStart(vec((58.117,22.016)))
old['ed803980'].SetEnd(vec((58.117,22.016)))
old['ab9f16ff'].SetEnd(vec((61.677,22.477)))
old['8e140072'].SetStart(vec((61.677,22.477)))
old['8e140072'].SetEnd(vec((61.689,22.753)))
old['b75ac61a'].SetStart(vec((61.808,23.096)))
trace('GND',[(61.689,22.753),(61.717,22.943),(61.808,23.096)],'pinG',F,.3)
b.BuildConnectivity()
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
