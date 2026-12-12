"""Phoenix phy-rxd0-dual."""
from check_c1643_banco import *
p=ROOT/'phy-rxd3-short'/NAME
assert sha(p)=='5d8c711ec1729b7ee4825fe91e65834c6c695e120fadcee4c14fd2d717c336e9'
q=ROOT/'phy-rxd0-dual'/NAME
q.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
    shutil.copyfile(p.parent/nm,q.parent/nm)
b=load(p)
B=pcb.B_Cu
F=pcb.F_Cu
def trace(net,path,key,layer=F,w=.2):
    for i,(a,z) in enumerate(zip(path,path[1:])):
        t=pcb.PCB_TRACK(b)
        t.SetStart(vec(a)); t.SetEnd(vec(z))
        t.SetLayer(layer); t.SetWidth(round(w*1e6))
        t.SetNet(b.FindNet(net))
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/phy-rxd0-dual/'+key+'/'+str(i)))))
        b.Add(t)
def place(ref,pos,ang):
    f=b.FindFootprintByReference(ref)
    if f.GetLayer()!=F:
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
    t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/phy-rxd0-dual/'+label))))
    b.Add(t)
def move(ref,pos,ang):
    f=b.FindFootprintByReference(ref)
    assert f.GetLayer()==B
    f.SetOrientationDegrees(ang)
    f.SetPosition(vec(pos))
def shift(key,site):
    v=old[key]
    v.SetPosition(vec(site))
    v.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
for t in list(b.GetTracks()):
    if t.GetNetname() in ['PHY_RXCLK','PHY_RXDV_CRS','PHY_RXD3','PHY_RXD2'] and not isinstance(t,pcb.PCB_VIA):
        b.Delete(t)
clk=(62.342,27.030)
dv=(62.606,27.626)
d0=(63.168,27.188)
d1=(63.671,27.613)
g0=(62.850,26.617)
g1=(63.798,27.045)
shift('34266047',clk)
shift('c6df997f',dv)
shift('fcdc36d0',d1)
shift('2980ba33',g0)
barrel(g1,'GND','stitch')
barrel(d0,'PHY_RXD0','d0')
retire('90fcb408 af96872c fc46186b 3165b31a d3e7818c c0149fa8 6d2d8446','PHY_RXD1')
place('R510',(65.36,27.50),180)
place('R521',(65.39,26.52),0)
old['b584a7c2'].SetStart(vec((65.90,26.52)))
io=(66.50,27.683)
gv=(66.773,27.134)
shift('de08dd4c',io)
shift('06825925',gv)
old['3a888410'].SetEnd(vec((66.22,27.15)))
trace('+3V3_IO',[(66.22,27.15),io],'feedIO',pcb.In3_Cu,.25)
old['d4d971ec'].SetEnd(vec(io))
place('C514',(67.264,28.538),135)
old['808314f2'].SetStart(vec((67.603411,28.877411)))
old['808314f2'].SetEnd(vec((67.05,29.1)))
retire('503e003b b89d8a4c','GND')
trace('GND',[(66.924589,28.198589),(66.99,27.895),(66.99,27.453),(66.773,27.236),gv],'g514')
retire('63f22e72 73ef05b7 564e473d 3c0dcf6a 7a7d9232 23d67562 c5d157d5 eee113fd 1b81c176 23a6be5f a9ad6b53','PHY_RESET_N')
for t in list(b.GetTracks()):
    if t.GetNetname()=='PHY_RESET_N' and t.GetLayer()==F:
        x,y=xy(t.GetStart()); u,v=xy(t.GetEnd())
        if min(x,u)>67.29 and max(x,u)<67.31 and min(y,v)>=27.15 and max(y,v)<=27.175:b.Delete(t)
old['eb999bf2'].SetStart(vec((67.21,26.696)))
trace('PHY_RESET_N',[(67.21,26.696),(67.43,26.916),(67.43,27.355),(67.675,27.6)],'rst')
move('R508',(65.26,29.375),180)
old['6b8eae3c'].SetStart(vec((64.75,29.375)))
move('R525',(67.61,28.22),0)
old['52a1d179'].SetEnd(vec((67.10,28.22)))
old['c15aa1b9'].SetStart(vec((68.12,28.22)))
place('C517',(61.832,26.137),0)
retire('a88b6b30 2d2df481','GND')
trace('GND',[(63.165,26.04),(63.068,26.137),(62.312,26.137)],'g524')
trace('GND',[(62.312,26.137),(62.370,26.137),g0],'g517',F,.3)
retire('5ee63a15 c1350608 76cde055 498de7d1 dbb3985f 2c7d68ae 498387d1 2e1a05fe 34c2442d af3c8731','+3V3_PHY')
trace('+3V3_PHY',[(61.975,24.2),(61.975,24.932),(61.18,25.727),(61.26,26.32),(61.294,26.464),(61.328,26.590),(61.390,26.722)],'feed',F,1.05)
trace('+3V3_PHY',[(61.60,27.80),(61.6,28.11),(61.97,28.48),(61.97,28.6)],'u528')
old['23c91187'].SetEnd(vec((61.32,26.81)))
old['50fa6963'].SetStart(vec((61.32,26.81)))
def arc(c,r,start,step,n):
    return [(round(c[0]+r*math.cos(math.radians(start+k*step)),6),round(c[1]+r*math.sin(math.radians(start+k*step)),6)) for k in range(n)]
trace('PHY_RXCLK',[(62.4,28.60),(62.4,28.26),(62.389,28.20),(62.355,28.125),(62.296,28.057),(62.216,28.010),(62.10,27.966),(62.06,27.91),(62.06,27.56),(62.084,27.414),clk],'clock')
trace('PHY_RXDV_CRS',[(62.8,28.6),(62.8,28.006),(62.76,27.910),dv],'dv')
trace('PHY_RXD0',[(63.2,28.6),(63.2,27.885),(63.139,27.766),(63.14,27.615),(63.1355,27.525),d0],'d0f')
trace('PHY_RXD1',[(63.6,28.6),(63.6,27.93),(63.669,27.76),d1],'d1f')
trace('PHY_RXD2',[(64,28.6),(64,28.235)]+arc((64.7,28.3),.708,190,5,9)+[(64.258,27.739),(64.258,26.09),(64.185,26.017),(64.185,25.5),(65.02,25.5),(65.06,25.54)],'d2')
trace('PHY_RXD3',[(64.4,28.6),(64.4,28.258)]+arc((64.7,28.3),.303,190,5,10)+[(64.85,27.731),(64.85,27.50),(64.85,26.57),(64.88,26.52)],'d3')
move('R2010',(61.143,27.668),-90)
retire('488f5ff8 b9da474f','+3V3_IO')
trace('+3V3_IO',[(60.445,26.704),(60.445,27.707),(60.916,28.178),(61.143,28.178)],'pull',B,.25)
retire('50cd5861 5260df9c 5803ffb8','WIFI_D0')
trace('WIFI_D0',[(61.143,26.575),(61.143,27.158)],'wifi',B)
move('C2003',(56.235,28.50),-90)
move('L2001',(58.715,28.517),180)
retire('d435e613 9b33558d beb2bb8c','WIFI_BUCK_SW')
trace('WIFI_BUCK_SW',[(59.121,27.69),(59.515,28.084),(59.515,28.517)],'sw',B,.5)
move('R512',(61.143,29.071),0)
move('R522',(61.143,30.012),0)
move('R511',(62.544,28.62),90)
move('R513',(61.03,32.648),0)
old['9f5198c8'].SetEnd(vec((60.52,32.648)))
old['172bf102'].SetStart(vec((61.54,32.648)))
move('R523',(63.006,30.025),180)
retire('01cfb74e b3f31c12 c1ad6e33 dc1eb2e7 0391f298 4a8846f2 aa3d6466','GND')
trace('GND',[(61.653,30.012),(62.483,30.012),(62.496,30.025)],'g522',B,.3)
trace('GND',[(62.496,30.025),(62.55,30.025),(63.234,30.709),(63.409,30.709),(63.70,31.0)],'g523',B,.2)
old['67c1723b'].SetStart(vec((62.198,31.338)))
old['67c1723b'].SetEnd(vec((61.3,31.338)))
old['97d91e4a'].SetEnd(vec((62.198,31.338)))
trace('PHY_RXCLK',[clk,(62.105,27.267),(61.805,27.567),(61.805,28.723),(61.653,28.875),(61.653,29.071),(60.633,30.012)],'clockb',B)
trace('PHY_RXDV_CRS',[dv,(62.609,27.991),(62.544,28.11),(62.773,28.11),(63.168,28.505),(63.168,29.677),(63.516,30.025)],'dvb',B)
trace('PHY_RXD0',[d0,(63.1355,27.525),(63.14,27.615),(63.139,27.819),(63.582,28.312),(63.582,28.991),(64.107,29.516),(64.107,29.699),(64.575,30.167),(64.575,30.715)],'d0b',B)
trace('PHY_RXD1',[d1,(63.669,27.80),(64.03,28.161),(64.03,28.765),(64.75,29.375)],'d1b',B)
b.BuildConnectivity()
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
