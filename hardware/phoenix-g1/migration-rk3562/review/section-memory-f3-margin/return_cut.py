"""Private A/B of the three-segment G3 return, including its whole pad partition."""
import json
from pathlib import Path
import sys
import pcbnew as p

from coupons import BASE, ROOT, record, save
from replay import vector, xy
from screen import RAIL, RESERVES, screen, uid
from verify import island, load, pads

IDS=['09917c04-8448-4f4d-981f-e461f8be4fd7','38975fec-b654-4ebe-b9aa-71edf601bfef','a5083189-60f2-4afa-9120-3112bff70b17']
b = load(BASE)
objs = {uid(t): t for t in b.GetTracks()}
parts = pads(b)
extended = len(sys.argv) > 2 and sys.argv[2] == 'extended'
prefix = 'g3-j3' if extended else 'g3'
if extended:
    # Follow the J3 surface branch up to (but excluding) the existing GND via.
    end = vector((27.25, 7.45))
    while end != vector((26.25,8.5)):
        matches=[i for i,t in objs.items() if isinstance(t,p.PCB_TRACK) and not isinstance(t,p.PCB_VIA)
                 and t.GetLayer()==p.F_Cu and t.GetNetname()=='GND' and t.GetStart()==end and i not in IDS]
        assert len(matches) == 1, (end, matches)
        IDS.extend(matches)
        end = objs[matches[0]].GetEnd()
before = island(b, parts['U2.G3'])
assert uid(parts['U4.69']) in before
bounds = [[26.0, 5.85], [27.85, 8.65]] if extended else [[26.9, 5.85], [27.8, 7.6]]
box = p.BOX2I(vector(bounds[0]), vector([v - u for (u, v) in zip(*bounds)]))
for x,y,u,v in RESERVES.values():
    assert not box.Intersects(p.BOX2I(p.VECTOR2I(x, y), p.VECTOR2I(u - x, v - y)))
assert all((objs[i].GetNetname() == 'GND' and box.Contains(objs[i].GetBoundingBox()) for i in IDS))
save(ROOT/(prefix+'-before.json'),dict(bounds_mm=bounds,removed=IDS,
     objects=sorted([record(b,t) for t in [*b.GetTracks(),*b.GetPads()] if box.Intersects(t.GetBoundingBox())],key=lambda t:t['uuid'])))
for i in IDS:
    b.Remove(objs[i])
b.BuildConnectivity()
partitions = {}
for name,t in parts.items():
    if uid(t) not in before:
        continue
    for anchor,group in partitions.items():
        if uid(t) in group:
            break
    else:partitions[name]=island(b,t)
group_names=sorted([sorted(n for n,t in parts.items() if uid(t) in ids) for ids in partitions.values()],key=len)
assert group_names[0] == ['U2.G3'] and len(group_names) == (3 if extended else 2)
if extended:
    assert group_names[1] == ['U2.J3']
report = {'interrupted_pad_groups': group_names, 'screen': []}
for step in [12500,6250]:
    rows = screen(b, step, True, 425000, True, 2, 25000)
    report['screen'].append({'step_nm': step, 'pads': rows})
for i in IDS:
    b.Add(objs[i])
b.BuildConnectivity()
assert before == island(b, parts['U2.G3'])
report['restored_parent_g3_island_objects'] = len(before)
save(ROOT / (prefix + '-cut.json'), report)
