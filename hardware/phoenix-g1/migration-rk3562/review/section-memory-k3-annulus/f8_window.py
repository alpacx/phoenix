"""Look for G8 return beyond the local cut rectangle, excluding all reserved windows."""
from coupons import ROOT,save
from verify import load,pads
from replay import compressed
from ground import connections
import ground

ground.WIN=(25200000,1250000,34800000,9650000)
rows={}
for name,pin,target in [('f8-rail','U2.G8','U4.69'),('f8-ground','U2.F8','L403.2'),('f8-ground-E','U2.G8','U4.69')]:
    board=load(ROOT/name/'phy-joint.kicad_pcb')
    rows[name]=[]
    for guard in (25000,0):
        r=connections(board,pads(board)[pin],200000,6250,guard,supply=target)
        r['path']=compressed(r['path']) if r['path'] else []
        rows[name].append(dict(pad=pin,guard_nm=guard,**r))
save(ROOT/'wide.json',dict(window_nm=ground.WIN,reserves_nm=ground.RESERVES,results=rows))
