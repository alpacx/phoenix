"""Audit the reloaded R1503 coupon against the LCSC checkpoint."""
from collections import Counter
import hashlib
from tempfile import TemporaryDirectory
import json
import re
from pathlib import Path
import sys

import pcbnew as p

PARENT_SHA = '8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255'
R1503 = 'e6c4c22b-35f2-4bc2-8b67-d1d0c7333105'
TRUNK = '1b88bece-c8b2-48e8-a828-51522237dd9f'
ROUTE = 'ef321eb0-871d-562f-a83a-92b724c54df4'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signatures(report):
    return Counter(
        (v['type'], v['severity'], tuple(sorted((i['uuid'], i['pos']['x'], i['pos']['y'])
                                              for i in v['items'])))
        for v in report['violations']
    )


def polygon(item, clearance=0):
    shape = p.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, p.F_Cu, clearance, 500, p.ERROR_OUTSIDE)
    return shape


def point(x, y):
    return p.VECTOR2I(p.FromMM(x), p.FromMM(y))


def uid(item):
    return item.m_Uuid.AsString()


def xy(pos):
    return [p.ToMM(pos.x), p.ToMM(pos.y)]


def footprint_bounds(footprint):
    footprint.BuildCourtyardCaches()
    return footprint.GetCourtyard(p.F_Cu).BBox()


def assert_window(bounds):
    x0, y0 = xy(bounds.GetOrigin())
    x1, y1 = xy(bounds.GetEnd())
    assert 32.4 <= x0 <= x1 <= 34.25 and 25.35 <= y0 <= y1 <= 28.25
    return [x0, y0, x1, y1]


def main():
    parent, manifest, directory = map(Path, sys.argv[1:])
    assert sha(parent) == PARENT_SHA
    baseline = json.loads(parent.with_name('drc.json').read_text())
    signatures_before = signatures(baseline)
    assert sum(signatures_before.values()) == 121
    assert len(baseline['unconnected_items']) == 289
    result = {'parent_sha256': PARENT_SHA, 'candidates': {}}
    pairs = json.loads(manifest.read_text())['verified_pairs']
    assert len(pairs) == 917
    for name in ('vertical', 'offset', 'west', 'west2', 'west3', 'diagonal'):
        file = directory / (name + '.kicad_pcb')
        report = json.loads((directory / (name + '.json')).read_text())
        after = signatures(report)
        board = p.LoadBoard(str(file))
        board.BuildConnectivity()
        pads = {f'{f.GetReference()}.{a.GetNumber()}': a
                for f in board.GetFootprints() for a in f.Pads()}
        connectivity = board.GetConnectivity()

        def linked(a, b):
            return uid(pads[b]) in {uid(item) for item in connectivity.GetConnectedItems(pads[a])}

        groups = {}
        for a, b in [*pairs, ('R1503.2', 'L403.2')]:
            if a not in groups:
                groups[a] = {uid(item) for item in connectivity.GetConnectedItems(pads[a])}
            assert uid(pads[b]) in groups[a], (name, a, b)
        assert not linked('R1503.1', 'R1503.2')
        assert not linked('R1503.1', 'U1.1D4')
        assert pads['R1503.1'].GetNetname() == pads['U1.1D4'].GetNetname() == 'DDR_RZQ'
        assert pads['R1503.2'].GetNetname() == '+1V1_LPDDR4'
        result['candidates'][name] = {
            'sha256': sha(file), 'open_joins': len(report['unconnected_items']),
            'open_nets': len({re.search(r'\[([^]]+)\]', v['description'])[1]
                              for e in report['unconnected_items'] for v in e['items']}),
            'preserved_drc': sum((signatures_before & after).values()),
            'removed_drc': list((signatures_before - after).elements()),
            'added_drc': list((after - signatures_before).elements()),
            'verified_previous_pairs': len(pairs), 'rail_continuity': True,
            'pads_isolated': True, 'rzq_to_soc_open': True,
        }
    accepted = result['candidates']['diagonal']
    assert accepted['open_joins'] == 288 and signatures_before == after
    rail = next(t for t in board.GetTracks() if uid(t) == TRUNK)
    route = next(t for t in board.GetTracks() if uid(t) == ROUTE)
    footprint = board.FindFootprintByReference('R1503')
    assert uid(footprint) == R1503 and footprint.GetLayer() == p.F_Cu
    rzq = pads['R1503.1']
    supply = pads['R1503.2']
    north = p.PCB_TRACK(board)
    north.SetLayer(p.F_Cu)
    north.SetWidth(p.FromMM(0.20))
    north.SetStart(rzq.GetPosition())
    north.SetEnd(point(32.85, 25.46))

    def gap(item, obstacles):
        nearby = []
        bounds = item.GetBoundingBox()
        bounds.Inflate(1000000)
        for obj in obstacles:
            if obj.IsOnLayer(p.F_Cu) and bounds.Intersects(obj.GetBoundingBox()):
                nearby.append((uid(obj), polygon(obj)))
        best, nearest = 1000000, None
        for key, shape in nearby:
            if not polygon(item, best).Collide(shape):
                continue
            lo, hi = 0, best
            while hi - lo > 1000:
                mid = (lo + hi) // 2
                if polygon(item, mid).Collide(shape):
                    hi = mid
                else:
                    lo = mid
            best, nearest = lo, key
        return {'lower_bound_mm': p.ToMM(best), 'nearest_uuid': nearest}

    copper = [*pads.values(), *board.GetTracks()]
    for label, item, net in [('rzq_pad', rzq, rzq.GetNetname()),
                              ('rail_pad', supply, supply.GetNetname()),
                              ('rail_branch', route, supply.GetNetname()),
                              ('north_probe', north, rzq.GetNetname())]:
        value = gap(item, [obj for obj in copper if obj.GetNetname() != net])
        assert value['lower_bound_mm'] >= 0.20, (label, value)
        accepted[label + '_clearance'] = value

    accepted.update(
        footprint_uuid=R1503, pads={a.GetNumber(): {'uuid': uid(a), 'xy_mm': xy(a.GetPosition())}
                                   for a in footprint.Pads()},
        courtyard_mm=assert_window(footprint_bounds(footprint)),
        branch_copper_bounds_mm=assert_window(polygon(route).BBox()),
        branch={'uuid': ROUTE, 'start_mm': xy(route.GetStart()), 'end_mm': xy(route.GetEnd()),
                'width_mm': p.ToMM(route.GetWidth()), 'length_mm': p.ToMM(route.GetLength())},
        north_probe={'start_mm': xy(north.GetStart()), 'end_mm': xy(north.GetEnd()), 'width_mm': 0.20},
        trunk={'uuid': TRUNK, 'width_mm': p.ToMM(rail.GetWidth())},
    )
    for label, obj in [('pad2', supply), ('trunk', rail)]:
        overlap = polygon(route)
        overlap.BooleanIntersection(polygon(obj))
        accepted[label + '_overlap_mm2'] = overlap.Area() / 1e12
        assert overlap.Area() > 0

    old_board = p.LoadBoard(str(parent))
    for layer, name in [(p.In1_Cu, 'In1'), (p.In4_Cu, 'In4')]:
        def plane(b):
            shape = p.SHAPE_POLY_SET()
            for zone in b.Zones():
                if zone.GetNetname() == 'GND' and zone.HasFilledPolysForLayer(layer):
                    shape.BooleanAdd(zone.GetFilledPolysList(layer))
            return shape
        ground = plane(board)
        delta = plane(old_board)
        delta.BooleanXor(ground)
        assert delta.Area() == 0
        below = polygon(route)
        area = below.Area()
        below.BooleanSubtract(ground)
        accepted[name] = {'plane_delta_mm2': 0, 'branch_coverage': (area - below.Area()) / area}

    # Cut the new branch in the serialized coupon and rebuild from a fresh board.
    record_pattern = re.compile(r'^\t\((?:footprint|segment)\b[^\n]*\n.*?^\t\)\n',
                                re.M | re.S)

    def record(text, uuid):
        match, = (m.group() for m in record_pattern.finditer(text)
                  if f'\n\t\t(uuid "{uuid}")' in m.group())
        return match

    text = file.read_text()
    original = parent.read_text()
    branch = record(text, ROUTE)
    cut_text = text.replace(branch, '', 1)
    assert cut_text.replace(record(text, R1503), record(original, R1503), 1) == original
    accepted['only_changes'] = {'moved_footprint': R1503, 'added_track': ROUTE}
    with TemporaryDirectory() as temp:
        cut_path = Path(temp) / 'cut.kicad_pcb'
        cut_path.write_text(cut_text)
        cut = p.LoadBoard(str(cut_path))
        cut.BuildConnectivity()
    cut_p2 = cut.FindFootprintByReference('R1503').FindPadByNumber('2')
    cut_l403 = cut.FindFootprintByReference('L403').FindPadByNumber('2')
    accepted['continuity_after_branch_cut'] = uid(cut_l403) in {
        uid(item) for item in cut.GetConnectivity().GetConnectedItems(cut_p2)
    }
    # The pad lands over the trunk edge as well as over the controlled-width branch.
    direct = polygon(supply)
    direct.BooleanIntersection(polygon(rail))
    accepted['direct_pad2_trunk_overlap_mm2'] = direct.Area() / 1e12
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
