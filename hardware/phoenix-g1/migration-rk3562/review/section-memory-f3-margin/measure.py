"""Measure reload, physical islands, return polygons and exported F3 drill positions."""
from collections import Counter
import json
from pathlib import Path
import re
import sys
import pcbnew as p

from coupons import BASE, DQS, F3, FAN, ROOT, record, save
from barrels import edge_distance
from verify import REF, geometry, island, load, open_nets, pads, plane, read, signatures, uid
from inventory import group

old = load(BASE)
oldparts = pads(old)
oldtracks = {uid(t): t for t in old.GetTracks()}
base = read(ROOT / 'baseline-fresh.json')
manifest=read(ROOT/'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/layout-c1612-r1503.json')
prior = read(ROOT / 'F3/audit.json')

def groups(board,report):
    objs = {uid(t): t for t in [*board.GetPads(), *board.GetTracks(), *board.Zones()]}
    cache = {}
    counts = Counter()
    for r in report['unconnected_items']:
        (a, b) = r['items']
        net = objs[a['uuid']].GetNetname()
        g = group(net)
        if g is None:
            continue
        if net == 'GND' and any(('of U8001 ' in z['description'] for z in [a, b])):
            continue
        if net in ('GND','+1V8_SYS'):
            for z in [a,b]:
                ident = z['uuid']
                if ident not in cache:
                    ids = island(board, objs[ident])
                    cache[ident] = any((uid(q) in ids for ref in ('U1', 'U2') for q in board.FindFootprintByReference(ref).Pads()))
            if not any((cache[z['uuid']] for z in [a, b])):
                continue
        counts[g] += 1
    return counts

def union_members(board):
    items = {uid(o): o for o in [*board.GetPads(), *board.GetTracks()]}
    pending = set(items)
    while pending:
        ident = min(pending)
        members = island(board, items[ident]) & items.keys()
        yield (ident, members)
        pending -= members

def drill_commands(name, kind):
    return [s for s in (ROOT/name/('phy-joint-'+kind+'.drl')).read_text().splitlines() if not s.startswith(';')]

def drill(name):
    old_rows = drill_commands('parent-drill', 'PTH')
    new = drill_commands(name + '-drill', 'PTH')
    added = list((Counter(new) - Counter(old_rows)).elements())
    (hit,) = added
    i = new.index(hit)
    assert new[:i] + new[i + 1:] == old_rows
    assert drill_commands('parent-drill', 'NPTH') == drill_commands(name + '-drill', 'NPTH')
    tool = next((t for t in reversed(new[:i]) if re.fullmatch('T\\d+', t)))
    assert tool + 'C0.200' in new
    (x, y) = re.fullmatch('X([\\d.]+)Y(-[\\d.]+)', hit).groups()
    return (hit, p.VECTOR2I(p.FromMM(float(x)), p.FromMM(-float(y))))

def gaps(board,point):
    parts = pads(board)
    via = next((t for t in board.GetTracks() if uid(t) == DQS))
    radius = 100000
    items = [(ref, parts[ref]) for ref in ('U2.F3', 'U2.G3', 'U2.F4', 'U2.G4')]
    items.append(('DQS0N_A_annulus', via))
    return {name: round((edge_distance(o.GetEffectiveShape(p.F_Cu), point) - radius) / 1000, 3) for (name, o) in items}

def returns(board):
    by_radius = {}
    for radius in (0,15000,25000):
        losses = []
        for layer in set(REF.values()):
            (before, after) = (plane(old, layer), plane(board, layer))
            for poly in (before,after):
                if radius:
                    poly.Inflate(-radius, p.CORNER_STRATEGY_ROUND_ALL_CORNERS, 500)
            before.BooleanSubtract(after)
            for t in [*board.GetTracks(),*board.GetPads()]:
                ident = uid(t)
                if isinstance(t, p.PCB_VIA):
                    continue
                l = t.GetLayer()
                if REF.get(l) != layer:
                    continue
                if ident not in oldtracks and (not isinstance(t, p.PAD)):
                    continue
                if not before.BBox().Intersects(t.GetBoundingBox()):
                    continue
                patch = p.SHAPE_POLY_SET()
                t.TransformShapeToPolygon(patch, l, 0, 500, p.ERROR_OUTSIDE)
                patch.BooleanIntersection(before)
                if patch.Area()>1e6:
                    losses.append({'uuid':ident, 'net':t.GetNetname(),'layer':board.GetLayerName(layer),
                                   'item':t.GetParentFootprint().GetReference()+'.'+t.GetNumber() if isinstance(t,p.PAD) else 'track',
                                   'area_mm2':patch.Area()/1e12})
        by_radius[radius] = sorted(losses, key=lambda r: r['uuid'])
    return by_radius

def corridor_drills(name,board,items):
    parent = drill_commands('parent-drill', 'PTH')
    current = drill_commands(name + '-drill', 'PTH')
    hits = list((Counter(current) - Counter(parent)).elements())
    assert not Counter(parent) - Counter(current)
    filtered = list(current)
    for h in hits:
        filtered.remove(h)
    assert filtered == parent and drill_commands('parent-drill', 'NPTH') == drill_commands(name + '-drill', 'NPTH')
    result = []
    vias = [t for t in board.GetTracks() if isinstance(t, p.PCB_VIA) and uid(t) not in oldtracks]
    assert len(vias) == len(hits)
    for t in vias:
        pt = t.GetPosition()
        expected=min(hits,key=lambda h:(float(h.split('Y')[0][1:])*1e6-pt.x)**2+
                        (-float(h.split('Y')[1])*1e6-pt.y)**2)
        hits.remove(expected)
        (x, y) = re.fullmatch('X([\\d.]+)Y(-[\\d.]+)', expected).groups()
        actual = p.VECTOR2I(p.FromMM(float(x)), p.FromMM(-float(y)))
        assert (pt - actual).EuclideanNorm() < 710
        i = current.index(expected)
        tool = next((t for t in reversed(current[:i]) if re.fullmatch('T\\d+', t)))
        assert tool + 'C0.200' in current and t.GetDrillValue() == 200000
        row=dict(uuid=uid(t),net=t.GetNetname(),cad_xy_mm=[v/1e6 for v in pt],exported_hit=expected,
                 nominal_ring_um=(t.GetWidth(p.F_Cu)-t.GetDrillValue())/2000)
        near=[(k,o) for k,o in pads(board).items() if o.GetNetname()!=t.GetNetname() and
              o.IsOnLayer(p.F_Cu) and (o.GetPosition()-pt).EuclideanNorm()<1300000]
        for label,point in [('cad',pt),('excellon',actual)]:
            (distance, k) = min(((o.GetEffectiveShape(p.F_Cu).Distance(point), k) for (k, o) in near))
            row[label + '_limiting_pad'] = k
            row[label + '_gap_um'] = (distance - t.GetDrillValue() / 2) / 1000
        result.append(row)
    return sorted(result, key=lambda r: r['uuid'])

def new_copper(board):
    planes = {l: plane(board, l) for l in set(REF.values())}
    rows = []
    for t in board.GetTracks():
        if uid(t) in oldtracks or isinstance(t, p.PCB_VIA):
            continue
        l = t.GetLayer()
        patch = p.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(patch, l, 0, 500, p.ERROR_OUTSIDE)
        area = patch.Area()
        patch.BooleanSubtract(planes[REF[l]])
        rows.append(dict(uuid=uid(t),net=t.GetNetname(),layer=board.GetLayerName(l),
            length_mm=p.ToMM(t.GetLength()),width_mm=p.ToMM(t.GetWidth()),
            area_mm2=area/1e12,unreferenced_mm2=patch.Area()/1e12))
    return sorted(rows, key=lambda r: r['uuid'])

base_groups = groups(old, base)
all_old = list(union_members(old))
for name in sys.argv[2:]:
    board = load(ROOT / name / 'phy-joint.kicad_pcb')
    data = read(ROOT / name / 'drc.json')
    usb = read(ROOT / (name + '-usb') / 'drc.json')
    part = pads(board)
    items = {uid(o): o for o in [*board.GetPads(), *board.GetTracks()]}
    is_corridor = (ROOT / name / 'returns.json').exists()
    info = read(ROOT / name / 'returns.json') if is_corridor else {}
    closures = [n for (n, closed) in info['rail_closed'].items() if closed] if is_corridor else ['U2.F3']
    removed = set(oldtracks) - set(items)
    assert removed == (set(read(ROOT / name / 'plan.json')['removed']) if is_corridor else set())
    changes = sorted((i for (i, t) in oldtracks.items() if i not in removed and geometry(t) != geometry(items[i])))
    assert changes == (sorted([DQS, FAN]) if name in ('moved', 'robust-pads') else [])
    assert all((t.GetNetname() == items[i].GetNetname() for (i, t) in oldtracks.items() if i not in removed))
    assert oldparts.keys() == part.keys()
    for (k, t) in oldparts.items():
        assert record(old, t) == record(board, part[k])
    for _,old_ids in all_old:
        kept = old_ids - removed
        assert kept and kept <= island(board, items[min(kept)])
    if is_corridor:
        assert all(info['ground_restored'].values())
        for n in ('U2.G3','U2.J3','U2.K4'):
            assert uid(part[n]) in island(board, part['U4.69'])
    cache = {}
    for first,last in [*manifest['verified_pairs'],*prior['adjacent_pairs'],*[(n,'L403.2') for n in closures]]:
        if first not in cache:
            cache[first] = island(board, part[first])
        assert uid(part[last]) in cache[first]
    assert (uid(part['U2.U3']) in island(board, part['L403.2'])) == ('U2.U3' in closures)
    assert DQS in island(board, part['U2.E3'])
    assert signatures(usb) == signatures(data) and open_nets(usb) == open_nets(data)
    assert open_nets(base)-open_nets(data)=={'+1V1_LPDDR4':len(closures)} and not(open_nets(data)-open_nets(base))
    actual = groups(board, data)
    assert base_groups - actual == {'Distribuzione 1V1': len(closures)} and (not actual - base_groups)
    (hit, exported) = drill(name) if name not in ('moved', 'robust-pads') and (not is_corridor) else (None, None)
    centre = items[F3].GetPosition() if F3 in items else None
    result=dict(changed_parent_tracks=changes,all_original_pad_and_track_groups_preserved=len(all_old),
                groups_parent=base_groups,groups_reload=actual,prior_pairs=len(manifest['verified_pairs']),
                pad_groups_preserved=prior['preserved_pad_groups'],adjacent_pairs=prior['adjacent_pairs'],
                joins=len(data['unconnected_items']),nets=len(open_nets(data)),rail_pads_closed_to_L403_2=closures,
                u3_open='U2.U3' not in closures,usb_pairs=4,usb_same_signatures=True,usb_same_open_by_net=True,
                retained_drc=sum((signatures(base)&signatures(data)).values()),
                drc_added=list((signatures(data)-signatures(base)).elements()),drc_lost=list((signatures(base)-signatures(data)).elements()),
                board_sha256=__import__('hashlib').sha256((ROOT/name/'phy-joint.kicad_pcb').read_bytes()).hexdigest(),
                f3_drill_to_copper_um=gaps(board,centre) if centre is not None else None,
                return_losses_by_erosion_nm=returns(board))
    if is_corridor:
        result.update(removed_uuids=sorted(removed),drills=corridor_drills(name,board,items),
                      ground_restored=info['ground_restored'],new_copper=new_copper(board))
    if hit:
        result.update(excellon_hit=hit, excellon_drill_to_copper_um=gaps(board, exported), npth_unchanged=True)
    save(ROOT / name / 'measure.json', result)
