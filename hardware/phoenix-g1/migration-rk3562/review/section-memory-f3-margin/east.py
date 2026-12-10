"""Check the G5/G8 surface return as a separate obstacle without entering G9 or D8."""
import pcbnew as p
from coupons import ROOT, record, save
from replay import vector, compressed
from screen import RESERVES, uid, screen
from verify import island, load, pads

src = ROOT / 'k3-combined/phy-joint.kicad_pcb'
ids=['30df645b-a5ff-4384-ae65-138c35212367','2fba9a4b-277d-4a38-834f-49ae6228d129',
     '707d526f-dfaf-4b4e-a23b-177d139edee1','c5d613e3-c889-4d8f-b44c-3e4ce07a92d3']
box = p.BOX2I(vector([28.7, 5.6]), vector([2.6, 0.7]))
for x,y,u,v in RESERVES.values():
    assert not box.Intersects(p.BOX2I(p.VECTOR2I(x, y), p.VECTOR2I(u - x, v - y)))
b = load(src)
parts = pads(b)
tracks = {uid(t): t for t in b.GetTracks()}
before = island(b, parts['U4.69'])
assert all((box.Contains(tracks[i].GetBoundingBox()) and tracks[i].GetNetname() == 'GND' for i in ids))
save(ROOT/'east-before.json',dict(bounds_mm=[[28.7,5.6],[31.3,6.3]],removed=ids,
     objects=sorted([record(b,t) for t in [*tracks.values(),*b.GetPads()] if box.Intersects(t.GetBoundingBox())],key=lambda t:t['uuid'])))
for i in ids:
    b.Remove(tracks[i])
b.BuildConnectivity()
after = island(b, parts['U4.69'])
missing = sorted((n for (n, t) in parts.items() if uid(t) in before - after))
results = []
for step,extra in [(12500,25000),(6250,25000),(6250,0)]:
    rows = screen(b, step, True, 425000, True, 2, extra)
    results.append(dict(step_nm=step,guard_nm=extra,pads=[{**r,'path_to_L403_2':compressed(r['path_to_L403_2']) if r['path_to_L403_2'] else []} for r in rows if r['pad'] in ('U2.F5','U2.F8','U2.U5','U2.W5')]))
for i in ids:
    b.Add(tracks[i])
b.BuildConnectivity()
assert before == island(b, parts['U4.69'])
save(ROOT/'east.json',dict(cut_from_ground=missing,restored_all_original_ground_objects=len(before),results=results))
