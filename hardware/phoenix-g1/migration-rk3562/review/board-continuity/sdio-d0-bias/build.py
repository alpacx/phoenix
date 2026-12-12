"""SDIO D0 pull-up with a new IO feed and RX clock breakout."""
from check_c1643_banco import *
p=ROOT/'sdio-cmd-soc'/NAME
assert sha(p)=='d5a4d2ebc63e38a9d3add42ade6e5cabd4111a008928816776c9f4676b6a472f'
q=ROOT/'sdio-d0-bias'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-d0-bias/'+key+'/'+str(i)))))
        b.Add(t)
def place(ref,pos,ang):
    f=b.FindFootprintByReference(ref)
    if f.GetLayer()!=B:
        f.Flip(f.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(ang)
    f.SetPosition(vec(pos))
    return f
place('R511',(62.77,28.52),0)
place('R2010',(61.309,27.214),180)
place('R512',(61.32,28.612),90)
place('R522',(61.34,30.010),0)
place('L2001',(58.805,28.517),180)
old={uid(t)[:8]:t for t in b.GetTracks()}
assert len(old)==len(b.GetTracks())
def retire(keys,net):
    for k in keys.split():
        assert old[k].GetNetname()==net
        b.Delete(old[k])
retire('f2716bf8 13232bb5 e6af6b13','+3V3_IO')
retire('6a3f057b d987e97f','PHY_RXCLK')
def barrel(site,net,label):
    t=pcb.PCB_VIA(b)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetPosition(vec(site))
    t.SetWidth(450000);t.SetDrill(200000)
    t.SetLayerPair(F,B)
    t.SetNet(b.FindNet(net))
    t.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-d0-bias/'+label))))
    b.Add(t)
io=(60.445,26.704)
barrel(io,'+3V3_IO','io')
d1=(59.824,26.494)
old['c81192c4'].SetPosition(vec(d1))
old['c81192c4'].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
old['22b0c214'].SetEnd(vec(d1))
old['c7f898b7'].SetEnd(vec(d1))
retire('1c26244e 78a7dcc4 2475e3e6 244762cf cfc8b9c0','WIFI_BUCK_SW')
trace('WIFI_BUCK_SW',[(58.05,26.75),(58.181,26.75),(59.121,27.69),(59.47,27.69),(59.605,27.825),(59.605,28.517)],'sw',w=.5)
gnd=(59.386,26.99)
barrel(gnd,'GND','stitch')
trace('GND',[(58.8,25.7),(58.8,26.404),gnd],'g20',w=.3)
retire('58bc6162','GND')
old['a6517f8c'].SetStart(vec((56.8,29.6)))
old['5ee63a15'].SetEnd(vec((61.258,26.333)))
old['76cde055'].SetStart(vec((61.372,26.72)))
trace('+3V3_PHY',[(61.258,26.333),(61.372,26.72)],'phy',F,1.05)
old['01cfb74e'].SetStart(vec((61.85,30.010)))
old['67c1723b'].SetStart(vec((62.198,31.315)))
old['67c1723b'].SetEnd(vec((61.3,31.315)))
old['97d91e4a'].SetEnd(vec((62.198,31.315)))
old['97d91e4a'].SetStart(vec((64.860,33.940)))
trace('WIFI_D0',[(60.6,25.6875),(60.6,26.032),(61.143,26.575),(61.46,26.575),(61.819,26.949),(61.819,27.214)],'d0')
trace('+3V3_IO',[io,(60.799,26.999),(60.799,27.214)],'bias',w=.25)
trace('+3V3_IO',[io,(61.119,26.03),(65.47,26.03),(66.22,26.78)],'bus',pcb.In3_Cu,.25)
trace('PHY_RXCLK',[(62.52,27.27),(62.52,27.655),(62.305,27.87),(61.552,27.87),(61.32,28.102),(60.635,28.885),(60.635,29.815),(60.83,30.010)],'clk')
b.BuildConnectivity()
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
