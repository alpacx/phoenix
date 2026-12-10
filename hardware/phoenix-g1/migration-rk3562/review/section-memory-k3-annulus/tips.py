"""Search from the surviving conductor tips as well as from H5 and F8."""
import pcbnew as p
from coupons import ROOT,save,record
from replay import compressed
from verify import load,pads,island,uid
from ground import connections
import ground

b=load(ROOT/'trunk/phy-joint.kicad_pcb')
ground.WIN=(25200000,1250000,34800000,9650000)
parts=pads(b)
class Tip:
    def __init__(self,t,pos):
        self.t,self.pos=t,pos
    def GetPosition(self):
        return self.pos
    def __getattr__(self,name):
        return getattr(self.t,name)
results=[]
for pin,other,width in [('U2.H5','U2.F8',350000),('U2.F8','U2.H5',200000)]:
    group=island(b,parts[pin])
    tips={}
    for t in b.GetTracks():
        if uid(t) in group and t.GetLayer()==p.F_Cu:
            for point in (t.GetStart(),t.GetEnd()):
                tips[tuple(point)]=(t,point)
    for (x,y),(t,point) in sorted(tips.items()):
        for target in ['L403.2',other]:
            r=connections(b,Tip(t,point),width,6250,25000,supply=target)
            r['path']=compressed(r['path']) if r['path'] else []
            results.append(dict(pin=pin,target=target,source=record(b,t),start_nm=[x,y],width_nm=width,**r))
save(ROOT/'tips.json',results)
