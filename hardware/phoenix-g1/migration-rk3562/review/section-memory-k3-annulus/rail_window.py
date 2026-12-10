"""Upper bound for a simultaneous H8-trunk/return rearrangement after F8 contacts the rail."""
import pcbnew as p
from coupons import ROOT,save,record
from verify import load,pads,uid
from ground import connections
from replay import compressed
import ground

b=load(ROOT/'f8-rail/phy-joint.kicad_pcb')
ground.WIN=(25200000,1250000,34800000,9650000)
# The incoming stems include the contact of the experimental F8 trace.
# Omitting them gives a clearance bound only. Reattachment is compulsory.
ids={'05048700-de66-4ec0-bb15-e33f42551594','f632197c-1db2-4473-b0b2-7d71772b730f',
     'fa3e8d53-a26e-4457-8519-ec3c525425bd','642cec34-3fed-4873-ba11-9221bca90ebf',
     '67885452-f428-4583-8aaf-3f26cc643b37','e941418e-9102-4e09-8e77-8eb0edccb7fc'}
items={uid(t):t for t in b.GetTracks()}
assert all(items[i].GetNetname()=='+1V1_LPDDR4' and items[i].GetLayer()==p.F_Cu for i in ids)
class View:
    def __init__(self,layers):
        self.layers=layers
    def __getattr__(self,name):
        return getattr(b,name)
    def GetTracks(self):
        return [t for i,t in items.items() if i not in ids and (isinstance(t,p.PCB_VIA) or t.GetLayer() not in self.layers)]
    def GetPads(self):
        return [t for t in b.GetPads() if not self.layers or t.HasHole() or not t.IsOnLayer(p.B_Cu) or t.IsOnLayer(p.F_Cu)]
rows=[]
for layers in ([],[p.B_Cu],[p.B_Cu,p.In2_Cu,p.In3_Cu]):
    for guard in (25000,0):
        r=connections(View(layers),pads(b)['U2.G8'],200000,6250,guard,supply='U4.69')
        r['path']=compressed(r['path']) if r['path'] else []
        rows.append(dict(extra_layers=[b.GetLayerName(l) for l in layers],guard_nm=guard,**r))
save(ROOT/'rail-window.json',dict(only_clearance_model=True,ignored_stems=[record(b,items[i]) for i in sorted(ids)],results=rows))
