"""Test whether releasing the J2 CA1 transition reopens the two ground launches."""
from corridor import route
from pathlib import Path
import shutil
from coupons import ROOT, record, save
from ground import connections
from replay import vector, compressed
from screen import RESERVES, uid
from verify import island, load, pads
import pcbnew as p

ids=['065c91f3-f922-47f9-923b-f03f50f1aa65','35abb989-6ccf-4109-bed5-e214926e6b1c','37eaac56-6519-42ea-b0e9-aa3dff84d93b']
reports = {}
for kind in ('south','return-west-both'):
    b = load(ROOT / kind / 'phy-joint.kicad_pcb')
    objects = {uid(t): t for t in b.GetTracks()}
    parts = pads(b)
    box = p.BOX2I(vector([26.25, 7.15]), vector([0.9, 0.85]))
    for x,y,u,v in RESERVES.values():
        assert not box.Intersects(p.BOX2I(p.VECTOR2I(x, y), p.VECTOR2I(u - x, v - y)))
    assert all((objects[i].GetNetname() == 'LPDDR4_A1_A' and box.Contains(objects[i].GetBoundingBox()) for i in ids))
    before = island(b, parts['U2.J2'])
    assert uid(parts['U1.A10']) in before
    save(ROOT/(kind+'-ca1-before.json'),dict(removed=ids,box_mm=[[26.25,7.15],[27.15,8.0]],
         objects=sorted([record(b,t) for t in [*b.GetTracks(),*b.GetPads()] if box.Intersects(t.GetBoundingBox())],key=lambda t:t['uuid'])))
    for i in ids:
        b.Remove(objects[i])
    b.BuildConnectivity()
    assert uid(parts['U1.A10']) not in island(b, parts['U2.J2'])
    options = {}
    for n,width in [('U2.G3',250000),('U2.J3',200000)]:
        if uid(parts[n]) in island(b, parts['U4.69']):
            continue
        row = connections(b, parts[n], width, 6250, 25000)
        if row['path']:
            row['path'] = compressed(row['path'])
        options[n] = row
    if kind=='return-west-both':
        n = 'ca1-repair'
        dest = ROOT / n
        dest.mkdir(exist_ok=True)
        for f in ('phy-joint.kicad_dru','phy-joint.kicad_pro','fp-lib-table'):
            shutil.copyfile(ROOT / f, dest / f)
        ground_path = options['U2.J3']['path']
        save(dest/'plan.json',dict(restore_j3=ground_path,restore_ca1=ids,
             prior=sorted([record(b,t) for t in [*b.GetTracks(),*b.GetPads()] if box.Intersects(t.GetBoundingBox())],key=lambda t:t['uuid'])))
        route(b, ground_path, 'GND', 0.2, n)
        b.BuildConnectivity()
        assert uid(parts['U2.J3']) in island(b, parts['U4.69'])
        search = []
        for guard in (25000,0):
            row = connections(b, parts['U2.J2'], 100000, 6250, guard, True, supply='U1.A10')
            if row['path']:
                row['path'] = compressed(row['path'])
            search.append(dict(guard_nm=guard, **row))
        save(dest / 'alternate-ca1.json', search)
    for i in ids:
        b.Add(objects[i])
    b.BuildConnectivity()
    assert before == island(b, parts['U2.J2'])
    if kind=='return-west-both':
        p.ZONE_FILLER(b).Fill(b.Zones())
        p.SaveBoard(str(dest / 'phy-joint.kicad_pcb'), b)
        save(dest/'returns.json',dict(ground_restored={n:uid(parts[n]) in island(b,parts['U4.69']) for n in ('U2.G3','U2.J3')},
             rail_closed={n:uid(parts[n]) in island(b,parts['L403.2']) for n in ('U2.F3','U2.K3','U2.U3')}))
    reports[kind]=dict(ground_options=options,restored_ca1_objects=len(before),
         interrupted_and_restored_pair=['U2.J2','U1.A10'])
save(ROOT / 'ca1.json', reports)
