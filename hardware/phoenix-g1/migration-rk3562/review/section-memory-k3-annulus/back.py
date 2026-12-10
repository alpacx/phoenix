"""Upper bound for re-placement of back-side passives at the G8 return."""
import pcbnew as p
from coupons import ROOT,save
from verify import load,pads,uid
from replay import compressed
from ground import connections
import ground

ground.WIN=(25200000,1250000,34800000,9650000)
class View:
    def __init__(self,layers):
        self.layers=layers
    def __getattr__(self,name):
        return getattr(board,name)
    def GetPads(self):
        return [q for q in board.GetPads() if q.HasHole() or not q.IsOnLayer(p.B_Cu) or q.IsOnLayer(p.F_Cu)]
    def GetTracks(self):
        return [t for t in board.GetTracks() if isinstance(t,p.PCB_VIA) or t.GetLayer() not in self.layers]

out=[]
for name in ('f8-rail','f8-ground-E'):
    board=load(ROOT/name/'phy-joint.kicad_pcb')
    for layers in ([p.B_Cu],[p.B_Cu,p.In2_Cu,p.In3_Cu]):
        for guard in (25000,0):
            r=connections(View(layers),pads(board)['U2.G8'],200000,6250,guard,supply='U4.69')
            r['path']=compressed(r['path']) if r['path'] else []
            out.append(dict(board=name,read_only_omitted='all back SMD pads and non-via traces on listed layers',
                            layers=[board.GetLayerName(layer) for layer in layers],guard_nm=guard,**r))
save(ROOT/'back.json',out)
