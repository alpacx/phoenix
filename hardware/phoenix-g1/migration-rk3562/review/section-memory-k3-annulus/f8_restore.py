"""Reverse the four-object experiment on a serialized private copy, then refill."""
import sys
import pcbnew as p
from coupons import ROOT,BASE,save,record
from verify import load,uid
from f8 import ids
name=sys.argv[2]
src=ROOT/name/'phy-joint.kicad_pcb'
out=ROOT/(name+'-restore')
baseline=load(BASE)
base={uid(t):t for t in baseline.GetTracks()}
b=load(src)
new={uid(t):t for t in b.GetTracks()}
original_cut=set(ids)
if name.startswith('trunk'):
    import json
    original_cut.update(json.loads((ROOT/name/'trunk-cut.json').read_text())['removed'])
assert set(base)-set(new)==original_cut
added=sorted(set(new)-set(base))
save(out/'restore-plan.json',dict(remove=[record(b,new[i]) for i in added],
    reinstate=[record(baseline,base[i]) for i in sorted(original_cut)]))
for i in added:
    b.Remove(new[i])
for i in sorted(original_cut):
    t=base[i].Duplicate()
    t.SetUuid(p.KIID(i))
    b.Add(t)
b.BuildConnectivity()
p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(str(out/'phy-joint.kicad_pcb'),b)
