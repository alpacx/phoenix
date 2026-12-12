"""Front-side CMD pull-up between the ferrite bead and LPO."""
from check_c1643_banco import *
p=ROOT/'sdio-d3-est'/NAME
assert sha(p)=='1a960f8106eb83ab74136a82d32b3f7fb9f5c4ae07cfb0b0e082e7552ead3885'
q=ROOT/'sdio-cmd-soc'/NAME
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
        t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-cmd-soc/'+key+'/'+str(i)))))
        b.Add(t)
def place(ref,pos):
    fp=b.FindFootprintByReference(ref)
    assert fp.GetLayer()==F and fp.GetOrientationDegrees()==0
    fp.SetPosition(vec(pos))
place('R2014',(52.36,21.92))
place('FB2001',(52,20.505))
place('Y2001',(53.25,24.485))
place('R530',(52.735,27.07))
old={uid(t)[:8]:t for t in b.GetTracks()}
assert len(old)==len(b.GetTracks())
# Remove only the terminal spur to R2014, up to the In2 supply junction.
for key in ('ec33f3a2','8fed343e','d2e6c185','1e0a52fb','d10af55e','40946a14','c7e8ea9c'):
    t=old[key]
    assert t.GetNetname()=='+3V3_IO'
    b.Delete(t)
old['44d2dbac'].SetEnd(vec((30.8,19.926582)))
# Move the exit of the two outer GND balls next to M27.
def retire(keys,net):
    for k in keys.split():
        assert old[k].GetNetname()==net
        b.Delete(old[k])
retire('e71882ca f682eb99 454ff863 ebda2f40 217bca84 3ee81c01 a492e1a7 e86cc2ed 58232649 17b8e77b 95929b76 82cd7fbe','GND')
g=(49.966,19.82)
v=pcb.PCB_VIA(b)
v.SetViaType(pcb.VIATYPE_THROUGH)
v.SetPosition(vec(g))
v.SetWidth(450000);v.SetDrill(200000)
v.SetLayerPair(F,B)
v.SetNet(b.FindNet('GND'))
v.Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
v.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/sdio-cmd-soc/m27'))))
b.Add(v)
trace('GND',[(49.5,19),(49.5,19.354),g],'m27',w=.25)
retire('ddb2276a e69c610c','+3V58_WIFI')
old['d0f614fa'].Padstack().SetUnconnectedLayerMode(pcb.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
old['80d15419'].SetStart(vec((49.921894,20.745)))
old['612fc483'].SetStart(vec((50.922857,20.52)))
old['249e686c'].SetEnd(vec((50.922857,20.52)))
old['612fc483'].SetEnd(vec((50.112711,21.062)))
old['340199da'].SetStart(vec((50.303526,21.379)))
trace('+3V58_WIFI',[(50.30,18.60),(50.905,19.75),(50.905,20.04),(50.00,21.35),(49.7,22.55)],'wlan',pcb.In3_Cu,1)
# Align the wide end of VBAT with the displaced ferrite land.
retire('4c724b06 d30e8201','WIFI_VBAT')
old['f9f6a595'].SetEnd(vec((52.90,20.95)))
trace('WIFI_CMD',[(49.5,21),(49.74,21),(50.31,21.57),(51.50,21.57),(51.85,21.92)],'cmd')
trace('+3V3_IO',[(52.87,21.92),(52.87,22.26),(51.98,23.15)],'pull',w=.25)
b.BuildConnectivity()
pcb.ZONE_FILLER(b).Fill(b.Zones())
assert pcb.SaveBoard(str(q),b)
