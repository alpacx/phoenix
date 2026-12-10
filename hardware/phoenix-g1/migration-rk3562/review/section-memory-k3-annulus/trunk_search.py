"""Look beyond the local four-stem cut for a full-width H5 feed and an F8 branch."""
from coupons import ROOT,save
from replay import compressed
from verify import load,pads
from ground import connections
import ground

b=load(ROOT/'trunk/phy-joint.kicad_pcb')
ground.WIN=(25200000,1250000,34800000,9650000)
rows=[]
for pin,supply,width in [('U2.H5','L403.2',350000),('U2.F8','L403.2',200000),('U2.F8','U2.H5',200000)]:
    for guard in (25000,0):
        r=connections(b,pads(b)[pin],width,6250,guard,supply=supply)
        r['path']=compressed(r['path']) if r['path'] else []
        rows.append(dict(pin=pin,target=supply,width_nm=width,guard_nm=guard,**r))
save(ROOT/'trunk-search.json',rows)
