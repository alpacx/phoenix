"""Phoenix phy-rxd3-short."""
from check_c1643_banco import *
p=ROOT/'sdio-d0-bias'/NAME
assert sha(p)=='9ff4e901a910c4126dbc9f4eed3c30cb4168778e23c55bae1a1fa73ae61cabe6'
q=ROOT/'phy-rxd3-short'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/phy-rxd3-short/'+key+'/'+str(i)))))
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
place('R509',(65.57,25.54),180)
place('R510',(65.13,27.50),180)
place('R521',(65.23,26.52),0)
place('R516',(65.525,24.21),0)
retire('7c82612c 1d8c8db4 d57e0bda','PHY_RXD3')
retire('1d4b23e5 6b98e6b8','+3V3_PHY')
retire('fba6cade c999b141','GND')
retire('61131440 42730bc9 cead0d3b 0a284e74 b0ca5061 1e3e19d3 0fb3bae2','PHY_RXD2')
for t in list(b.GetTracks()):
    if t.GetNetname()=='PHY_RESET_N' and t.GetLayer()==F:
        x,y=xy(t.GetStart()); u,v=xy(t.GetEnd())
        if min(x,u)>64 and max(x,u)<=67.05 and max(y,v)<=26.775:
            b.Delete(t)
retire('0006cf96 30a3162a 25a37a46 46e12e86 c2313b67','GND')
trace('GND',[(66.035,24.21),(66.035,23.64),(65.7,23.305),(65.7,22.35)],'g516')
ground=(64.401,24.738)
old['6a8c8193'].SetPosition(vec(ground))
trace('GND',[(63.525,24.2),(63.863,24.2),ground],'stitch')
trace('GND',[(63.525,24.2),(63.525,25.14),(63.165,25.5)],'g524')
d1=(63.332,27.09)
old['fcdc36d0'].SetPosition(vec(d1))
old['fcdc36d0'].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
old['90fcb408'].SetStart(vec(d1))
old['3165b31a'].SetStart(vec(d1))
phy=(66.795,25.420)
old['4fe6979d'].SetPosition(vec(phy))
old['4fe6979d'].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
trace('+3V3_PHY',[(65.74,26.52),(66.16,26.52),(66.795,25.885),phy],'bias')
trace('+3V3_PHY',[phy,(67.526876,24.841757)],'tap',pcb.In2_Cu)
old['9097ad1f'].SetStart(vec((67.21,26.575)))
old['eb999bf2'].SetEnd(vec((67.21,26.575)))
trace('PHY_RESET_N',[(65.015,24.21),(65.667,24.862),(67.14,24.862),(67.40,25.122),(67.40,25.615),(67.21,25.805),(67.21,26.575)],'rst')
trace('PHY_RXD2',[(64,28.225),(64,27.996),(64.025,27.971),(64.025,25.66),(64.185,25.5),(65.02,25.5),(65.06,25.54)],'d2')
trace('PHY_RXD3',[(64.4,28.60),(64.4,28.135),(64.62,27.915),(64.62,27.5),(64.62,26.62),(64.72,26.52)],'d3')
b.BuildConnectivity()
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
