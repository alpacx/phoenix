"""Find candidate obstructions to a front connection from F5/F8 on the combined control."""
import pcbnew as p
from coupons import ROOT, record, save
from verify import load,pads,uid
from replay import compressed
from ground import connections
import ground

b=load(ROOT/'south-control/phy-joint.kicad_pcb')
items={uid(t):t for t in b.GetTracks()}
parts=pads(b)
ground.WIN=(25950000,4830000,31700000,7360000)
def box(bounds):
    a,b,c,d=bounds
    return p.BOX2I(p.VECTOR2I(a,b),p.VECTOR2I(c-a,d-b))
area=box(ground.WIN)
mobile={i for i,t in items.items() if not isinstance(t,p.PCB_VIA) and t.GetLayer()==p.F_Cu and
        area.Contains(t.GetBoundingBox()) and not any(box(r).Intersects(t.GetBoundingBox()) for r in ground.RESERVES.values())
        and (t.GetNetname()=='GND' or t.GetNetname().startswith('LPDDR4_'))}
class View:
    def __init__(self,skip):
        self.skip=skip
    def __getattr__(self,name):
        return getattr(b,name)
    def GetTracks(self):
        return [t for i,t in items.items() if i not in self.skip]
out={}
for pad in ('U2.F5','U2.F8'):
    rows=[]
    for category,skip in [('fixed',set()),('GND',{i for i in mobile if items[i].GetNetname()=='GND'}),('GND_and_DDR',mobile)]:
        row=connections(View(skip),parts[pad],200000,6250,25000,supply='L403.2')
        if row['path']:
            row['path']=compressed(row['path'])
        rows.append(dict(hypothesis=category,ignored=sorted(skip),**row))
    out[pad]=rows
save(ROOT/'north.json',dict(read_only=True,window_nm=ground.WIN,reserves_nm=ground.RESERVES,
    objects_before=sorted((record(b,t) for t in [*items.values(),*b.GetPads()] if area.Intersects(t.GetBoundingBox())),key=lambda v:v['uuid']),results=out))
