"""Check all original pad-and-track islands and all named pairs, including on rejected coupons."""
from collections import Counter
import sys
from pathlib import Path
from coupons import ROOT,BASE,save
from verify import load,read,uid,island,pads,signatures,open_nets,REF,plane
import pcbnew as p

selector=ROOT/'hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector'
sys.path.insert(0,str(selector))
# The selector has its own sibling verify.py. Project functions imported
# above keep their own module globals.
project_verify = sys.modules.pop('verify')
from verify_layout_delta import check_connectivity
sys.modules['verify'] = project_verify
base=load(BASE)
def items(b):
    return {uid(o):o for o in [*b.GetTracks(),*b.GetPads()]}
original=items(base)
remaining=set(original)
groups=[]
while remaining:
    i=min(remaining)
    g=island(base,original[i]) & original.keys()
    groups.append(g)
    remaining-=g
baseparts=pads(base)
base_drc=read(ROOT/'baseline-fresh.json')
pairs=read(selector.parent/'phy-power-parallel/layout-c1612-r1503.json')['verified_pairs']
adjacent=read(ROOT/'F3/audit.json')['adjacent_pairs']
for name in sys.argv[2:]:
    b=load(ROOT/name/'phy-joint.kicad_pcb')
    now=items(b)
    missing=set(original)-set(now)
    parts=pads(b)
    splits=[]
    for group in groups:
        kept=group-missing
        while kept:
            i=min(kept)
            part=island(b,now[i]) & kept
            if len(part)<len(group-missing):
                splits.append(dict(parent_group=min(group),count=len(part),example_pad_names=sorted(n for n,t in parts.items() if uid(t) in part)[:10]))
            kept-=part
    cache={}
    def paired(a,z):
        if a not in cache:
            cache[a]=island(b,parts[a])
        return uid(parts[z]) in cache[a]
    failed=[pair for pair in pairs if not paired(*pair)]
    failed_adjacent=[pair for pair in adjacent if not paired(*pair)]
    drc=read(ROOT/name/'drc.json')
    usb_drc=read(ROOT/(name+'-usb')/'drc.json')
    usb=load(ROOT/(name+'-usb')/'phy-joint.kicad_pcb')
    check_connectivity(usb,[]) # all four selector pairs
    check_connectivity(usb,[q for q in pairs if q not in failed])
    usbparts=pads(usb)
    for a,z in failed:
        a,z=['R1104.1' if n=='U14.2' else n for n in (a,z)]
        assert uid(usbparts[z]) not in island(usb,usbparts[a])
    for a,z in adjacent:
        assert (uid(usbparts[z]) in island(usb,usbparts[a]))==paired(a,z)
    assert signatures(usb_drc)==signatures(drc) and open_nets(usb_drc)==open_nets(drc)
    planes={}
    for layer in set(REF.values()):
        diff=plane(base,layer)
        diff.BooleanXor(plane(b,layer))
        planes[base.GetLayerName(layer)]=diff.Area()/1e6
    data=dict(removed=sorted(missing),split_original_groups=splits,
        pad_pairs_passed=len(pairs)-len(failed),failed_pairs=failed,
        adjacent_passed=len(adjacent)-len(failed_adjacent),failed_adjacent=failed_adjacent,
        rail_to_L403_2={pin:paired(pin,'L403.2') for pin in ('U2.F3','U2.U3','U2.K3','U2.F8')},
        F8_L403=paired('U2.F8','L403.2'),G8_U4=paired('U2.G8','U4.69'),G5_U4=paired('U2.G5','U4.69'),
        open_by_net_added=dict(open_nets(drc)-open_nets(base_drc)),
        open_by_net_removed=dict(open_nets(base_drc)-open_nets(drc)),
        retained_drc=sum((signatures(base_drc)&signatures(drc)).values()),
        added_drc=sorted((signatures(drc)-signatures(base_drc)).elements()),
        lost_drc=sorted((signatures(base_drc)-signatures(drc)).elements()),usb_four=True,
        plane_xor_um2=planes,open_joins=len(drc['unconnected_items']),nets=len(open_nets(drc)))
    if name.endswith('-restore'):
        assert not missing and not splits and not failed and not failed_adjacent
        assert open_nets(base_drc)==open_nets(drc) and signatures(base_drc)==signatures(drc)
    save(ROOT/name/'checked.json',data)
