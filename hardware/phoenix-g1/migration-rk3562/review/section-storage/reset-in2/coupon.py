"""Private RESET_N cut, two routings and rollback. Run in the STORAGE replay project."""
import itertools
import math
import shutil
import sys
import uuid

import pcbnew as pcb

import replay as cad

removed = ('84b1f29e-bcea-4b60-9b77-8e69903c2176', 'd1b8701c-4f73-4a78-a5d5-ea05d90c35cb')
rail = 'c304d68f-dc53-4aaa-965c-7e59b7f131ae'
rail_via = '64968671-2932-4574-8f01-d1a0b562afc1'
reset = ('U8001.K5', 'R8003.2')
clock = ('U8001.M6', 'R8004.2')
site = (37.425, 7.200)
launch = [(36.775, 7.350), (37.05, 7.625), (37.20, 7.775),
          (37.60, 7.775), (37.875, 7.50)]
routes = {
    'north': launch + [(39.0, 7.50), (40.8, 5.70), (43.10, 5.70),
                       (43.80, 6.40), (46.90, 6.40)],
    'south': launch + [(38.60, 7.50), (39.20, 8.10), (40.30, 8.10),
                       (42.00, 6.40), (46.90, 6.40)],
}
wide_launch = [(36.775, 7.350), (37.195, 7.770), (37.670, 7.770), (37.940, 7.500)]
for side in ('north', 'south'):
    routes[side + '-wide'] = wide_launch + routes[side][len(launch):]
layers = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu)


def segments(points):
    return itertools.pairwise(points)


def board_path(name):
    return cad.root / ('usb' if name == 'usb' else 'reset-' + name) / cad.source.name


def blank(name, config):
    directory = board_path(name).parent
    directory.mkdir()
    for file in ('fp-lib-table', 'phy-joint.kicad_pro', 'phy-joint.kicad_dru'):
        shutil.copyfile(config / file, directory / file)
    return board_path(name)


def path_ids(name):
    return [str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix/storage-reset-in2/{name}/{i}'))
            for i in range(len(routes[name]) - 1)]


def inventory(board):
    tracks = list(board.GetTracks())
    return {
        'reset_objects': sorted((cad.geometry(board, t) for t in tracks
                                 if t.GetNetname() == 'EMMC_RESET_N'), key=lambda t: t['uuid']),
        'ends': [cad.geometry(board, cad.pad(board, pin)) |
                 {'layer': board.GetLayerName(cad.pad(board, pin).GetParentFootprint().GetLayer())}
                 for pin in (*reset, *clock)],
        'window_in2_objects': sorted((cad.geometry(board, t) for t in tracks
            if t.IsOnLayer(pcb.In2_Cu) and t.GetBoundingBox().Intersects(
                pcb.BOX2I(cad.point(36.1, 5.3), cad.point(11.4, 3.2)))), key=lambda t: t['uuid']),
    }


def prepare(name):
    if name == 'usb':
        cad.prepare_case('usb')
        return
    if name == 'rollback-usb':
        out = blank(name, cad.root / 'usb')
        cad.write_combined_layout(cad.source, board_path('rollback'), board_path('usb'), out)
        return
    parent = cad.source if name == 'cut' else board_path('cut')
    if name == 'rollback':
        parent = board_path('south-wide')
    board = cad.load(parent)
    old = cad.load(cad.source)
    out = blank(name, cad.root)
    old_items = {cad.uid(t): t for t in old.GetTracks()}
    items = {cad.uid(t): t for t in board.GetTracks()}
    state = inventory(board)
    planned = None
    if name in routes:
        planned = dict(zip(path_ids(name), list(segments(routes[name]))))
    cad.write(out.with_name('before.json'), {
        'source_sha256': cad.sha(parent), 'objects': state, 'add_In2_Cu_0p20': planned,
        'remove': list(removed) if name == 'cut' else path_ids('south-wide') if name == 'rollback' else [],
        'restore_from_parent': list(removed) if name == 'rollback' else [],
    })
    remap = {}
    if name == 'cut':
        assert all(items[k].GetNetname() == 'EMMC_RESET_N' and items[k].GetLayer() == pcb.In3_Cu
                   and items[k].GetWidth() == 200000 for k in removed)
        for key in removed:
            board.Remove(items[key])
    elif name == 'rollback':
        for key in path_ids('south-wide'):
            board.Remove(items[key])
        for key in removed:
            replacement = old_items[key].Duplicate()
            remap[cad.uid(replacement)] = key
            board.Add(replacement)
            replacement.SetNet(cad.pad(board, reset[0]).GetNet())
    else:
        for key, (a, b) in planned.items():
            assert all(36.5 <= x <= 47.1 and 5.7 <= y <= 8.1 for x, y in (a, b))
            item = pcb.PCB_TRACK(board)
            remap[cad.uid(item)] = key
            item.SetStart(cad.point(*a))
            item.SetEnd(cad.point(*b))
            item.SetLayer(pcb.In2_Cu)
            item.SetWidth(200000)
            board.Add(item)
            item.SetNet(cad.pad(board, reset[0]).GetNet())
    pcb.SaveBoard(str(out), board)
    if remap:
        text = out.read_text()
        for temporary, fixed in remap.items():
            assert text.count(temporary) == 1
            text = text.replace(temporary, fixed)
        out.write_text(text)


def groups(board):
    pending = {cad.uid(p): p for fp in board.GetFootprints() for p in fp.Pads()}
    partitions = set()
    while pending:
        key, pad = pending.popitem()
        members = {key}
        for item in board.GetConnectivity().GetConnectedItems(pad):
            key = cad.uid(item)
            if key in pending:
                pending.pop(key)
                members.add(key)
        partitions.add(tuple(sorted(members)))
    return partitions


def project(site, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    t = max(0, min(1, ((site[0]-a[0])*dx + (site[1]-a[1])*dy) / (dx*dx + dy*dy)))
    return math.dist(site, (a[0]+t*dx, a[1]+t*dy))


def ground(board, layer):
    fill = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == 'GND' and zone.IsOnLayer(layer):
            fill.BooleanAdd(zone.GetFilledPolysList(layer))
    return fill


def projected_reference(board, items, plane):
    projection = pcb.SHAPE_POLY_SET()
    for t in items:
        poly = pcb.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(poly, t.GetLayer(), 0, 100, pcb.ERROR_OUTSIDE)
        projection.BooleanAdd(poly)
    total = projection.Area()
    projection.BooleanSubtract(ground(board, plane))
    return {'footprint_mm2': round(total / 1e12, 8),
            'outside_GND_mm2_including_terminal_antipads': round(projection.Area() / 1e12, 8)}


def site_clearances(board):
    """Fixed copper only. The plane opening depends on a placed and refilled PTH."""
    result = {}
    pt = cad.point(*site)
    for layer in layers:
        lands = [p for fp in board.GetFootprints() for p in fp.Pads() if p.IsOnLayer(layer)
                 and p.GetNetname() != 'EMMC_CLK']
        copper = lands + [t for t in board.GetTracks() if t.IsOnLayer(layer)
                          and t.GetNetname() != 'EMMC_CLK']
        def nearest(objects, radius):
            if not objects:
                return None
            dist, key = min((o.GetEffectiveShape(layer).Distance(pt), cad.uid(o)) for o in objects)
            return {'mm': round(dist / 1e6 - radius, 6), 'uuid': key}
        result[board.GetLayerName(layer)] = {'annulus_to_fixed_copper': nearest(copper, .225),
                                             'drill_to_foreign_land': nearest(lands, .100)}
    return result


def verify():
    manifest = cad.read(cad.layout / 'layout-c1612-r1503.json')
    source = cad.load(cad.source)
    pairs = manifest['verified_pairs']
    fresh = cad.read(cad.root / 'fresh.json')
    assert cad.signatures(fresh) == cad.signatures(cad.read(cad.root / 'drc.json'))
    assert cad.sha(cad.source) == manifest['sha256']
    data = {'parent_sha256': cad.sha(cad.source), 'before': inventory(source),
            'storage_unconnected': [v for v in fresh['unconnected_items'] if cad.select(v)],
            'via_site_mm': site, 'window_mm': [36.4, 47.2, 5.6, 8.2], 'cases': {}}
    assert len(data['storage_unconnected']) == 19
    for name in ('cut', *routes, 'rollback', 'usb', 'rollback-usb'):
        path = board_path(name)
        board = cad.load(path)
        usb = 'usb' in name
        reference = board_path('usb') if usb else cad.source
        original = cad.load(reference) if usb else source
        before = groups(original)
        after = groups(board)
        report = cad.read(path.with_name('drc.json'))
        sig = cad.signatures(report)
        fill_sig = cad.signatures(cad.read(path.with_name('refill.json')))
        if name not in ('south', 'south-wide'):
            assert fill_sig == sig
        baseline = cad.signatures(fresh)
        a, b = [cad.records(p.read_text()) for p in (reference, path)]
        delta = {'removed': sorted(a.keys() - b.keys()), 'added': sorted(b.keys() - a.keys()),
                 'modified': sorted(k for k in a.keys() & b.keys() if a[k] != b[k])}
        assert not delta['modified']
        assert delta['removed'] == (sorted(removed) if name in ('cut', *routes) else [])
        assert delta['added'] == (sorted(path_ids(name)) if name in routes else [])
        prior = [[('R1104.1' if usb and p == 'U14.2' else p) for p in pair] for pair in pairs]
        islands = {}
        failed = []
        for first, second in prior:
            if first not in islands:
                islands[first] = {cad.uid(i) for i in board.GetConnectivity().GetConnectedItems(cad.pad(board, first))}
            if cad.uid(cad.pad(board, second)) not in islands[first]:
                failed.append([first, second])
        added = sorted((sig-baseline).elements())
        result = {
            'sha256': cad.sha(path), 'delta': delta, 'opens': len(report['unconnected_items']),
            'open_nets': len(set(map(cad.net, report['unconnected_items']))),
            'storage_opens': sum(cad.select(v) for v in report['unconnected_items']),
            'reset_connected': bool(cad.retained(board, [reset])),
            'clk_connected': bool(cad.retained(board, [clock])),
            'previous_pairs': len(prior)-len(failed), 'previous_failed': failed,
            'DRC_signatures': sum(sig.values()), 'DRC_added': added,
            'DRC_removed': sorted((baseline-sig).elements()),
            'DRC_added_at_refill': sorted((fill_sig-baseline).elements()),
            'different_parent_groups': sorted(before-after), 'different_trial_groups': sorted(after-before),
            'physical_groups': len(after), 'plane_hash_equal': cad.plane(original) == cad.plane(board),
        }
        if name != 'usb' and not usb:
            result['before_delta'] = cad.read(path.with_name('before.json'))
        if name in ('cut', *routes):
            result['virtual_M6_fixed_geometry'] = site_clearances(board)
        if name in routes:
            tracks = [t for t in board.GetTracks() if cad.uid(t) in path_ids(name)]
            result['axis_to_M6_mm'] = round(min(project(site, a, b) for a,b in segments(routes[name])), 6)
            result['reset_reference_In1'] = projected_reference(board, tracks, pcb.In1_Cu)
            result['annulus_to_new_reset_mm'] = round(result['axis_to_M6_mm'] - .325, 6)
            assert (result['axis_to_M6_mm'] >= .550) == name.endswith('-wide')
            for current in (sig, fill_sig):
                assert not baseline-current
                errors = list((current-baseline).elements())
                assert any(row[0] == 'tracks_crossing' and rail in {o[0] for o in row[2]} for row in errors)
                for kind, severity, objects in errors:
                    ids = {o[0] for o in objects}
                    assert severity == 'error' and kind in ('shorting_items','clearance','tracks_crossing')
                    assert ids & {rail, rail_via} and ids & set(path_ids(name))
        if name in routes:
            assert before == after and not failed and result['reset_connected']
        if name == 'cut':
            assert len(before-after) == 1 and len(after-before) == 2 and len(failed) == 1
            assert set(failed[0]) == set(reset)
            assert not result['reset_connected'] and result['opens'] == 288
        if name in ('rollback', 'usb', 'rollback-usb'):
            assert result['reset_connected'] and before == after and not failed
            assert result['opens'] == 287 and result['open_nets'] == 189 and sig == baseline
            assert result['plane_hash_equal']
        if usb:
            cad.check_connectivity(board, pairs)
            result['usb_pairs'] = 4
        data['cases'][name] = result
    assert cad.sha(board_path('rollback')) == cad.sha(cad.source)
    assert cad.sha(board_path('rollback-usb')) == cad.sha(board_path('usb'))
    cad.write(cad.root / 'reset-in2.json', data)


if __name__ == '__main__':
    if sys.argv[1] == 'verify':
        verify()
    else:
        prepare(sys.argv[3])
