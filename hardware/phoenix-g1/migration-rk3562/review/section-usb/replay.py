"""Replay the immutable SECTION-USB parent and its current selector variant."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

import pcbnew as pcb

root = Path(sys.argv[2]).resolve()
layout = root / 'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel'
selector = layout.parent / 'usb-current-selector'
sys.path.insert(0, str(selector))
from verify_layout_delta import check_connectivity, records, write_combined_layout

source = root / 'phy-joint.kicad_pcb'
manifest_path = layout / 'layout-c1612-r1503.json'
refs = set('J1 U6 U7 U8 U9 U11 U13 U14 U15 U16 U19 U24 TP2 TP13'.split())
refs.update('C1101 C1201 C1202 C1503 C1679 C1680 C1681 C1682 C1901 C1902 C1903'.split())
refs.update('R1102 R1201 R1202 R1505 R1506 R1601 R1602'.split())
refs.update(f'{prefix}{n}' for prefix, nums in [('C', range(601, 606)),
            ('R', [601, 602, 605, 606, *range(1901, 1906)])] for n in nums)


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def uid(item):
    return item.m_Uuid.AsString()


def xy(point):
    return [point.x / 1e6, point.y / 1e6]


def load(path):
    board = pcb.LoadBoard(str(path))
    board.BuildConnectivity()
    return board


def prepare():
    for name in ('refill', 'selector'):
        directory = root / name
        directory.mkdir()
        config = selector if name == 'selector' else root
        for file in ('phy-joint.kicad_pro', 'phy-joint.kicad_dru', 'fp-lib-table'):
            shutil.copyfile(config / file, directory / file)
        if name == 'refill':
            shutil.copyfile(source, directory / source.name)
            continue
        base = read(layout / 'layout-pmic-image-c468.json')
        variant = read(selector / 'verification.json')
        assert sha(layout / base['board']) == base['sha256'] == variant['parent']
        assert sha(selector / source.name) == variant['pcb_sha256']
        before = records((layout / base['board']).read_text())
        after = records((selector / source.name).read_text())
        parent = records(source.read_text())
        delta = {}
        for key in sorted(before.keys() | after.keys()):
            old, new = before.get(key), after.get(key)
            if old != new:
                assert old == parent.get(key), key
                delta[key] = {'before': old, 'after': new}
        (root / 'selector-delta.json').write_text(json.dumps(delta, indent=2, sort_keys=True) + '\n')
        write_combined_layout(layout / base['board'], source, selector / source.name,
                              directory / source.name)


def signatures(rows):
    return Counter((row['type'], row['severity'],
                    tuple(sorted((i['uuid'], i['pos']['x'], i['pos']['y']) for i in row['items'])))
                   for row in rows)


def open_counts(report):
    return Counter(map(net, report['unconnected_items']))


def changed_open_endpoints(before, after):
    return sum((signatures(before['unconnected_items']) -
                signatures(after['unconnected_items'])).values())


def net(row):
    return re.search(r'\[([^]]+)\]', row['items'][0]['description'])[1]


def plane(board):
    return {board.GetLayerName(layer): [
        hashlib.sha256(str(zone.GetFilledPolysList(layer).Format()).encode()).hexdigest()
        for zone in board.Zones() if zone.GetNetname() == 'GND' and zone.IsOnLayer(layer)]
        for layer in (pcb.In1_Cu, pcb.In4_Cu)}


def inherited_pairs(board, pairs):
    cache = {}
    for first, second in pairs:
        left, right = (board.FindFootprintByReference(ref).FindPadByNumber(number)
                       for ref, number in (first.split('.'), second.split('.')))
        if first not in cache:
            cache[first] = {uid(item) for item in board.GetConnectivity().GetConnectedItems(left)}
        assert uid(right) in cache[first], (first, second)


def copper_layer(pad):
    return next((layer for layer in (pcb.F_Cu, pcb.B_Cu) if pad.IsOnLayer(layer)),
                pad.GetLayer())


def pad_info(board, pad):
    return {'uuid': uid(pad), 'pad': f'{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}',
            'xy_mm': xy(pad.GetPosition()), 'size_mm': xy(pad.GetSize()),
            'layer': board.GetLayerName(copper_layer(pad))}


def classify(name, row):
    descriptions = ' '.join(i['description'] for i in row['items'])
    if name.startswith('ADDON_USB'):
        return 'ADDON_USB_U1_IO'
    if ' of U1 on ' in descriptions:
        return 'U1_ESCAPE'
    if name in ('USB_DP', 'USB_DM'):
        return 'USB2_J1_U9'
    if name.startswith(('USB_RX', 'USB_TX', 'MUX_TX')):
        return 'SS_CONNECTOR_MUX'
    return 'USB_POWER_AND_RETURN'


def inventory(board, rows):
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    assert refs <= footprints.keys(), refs - footprints.keys()
    local = [p for ref in sorted(refs) for p in footprints[ref].Pads() if p.GetNetCode() > 0]
    all_pads = {uid(p): p for f in footprints.values() for p in f.Pads()}
    scoped_nets = {p.GetNetname() for p in local}
    dedicated = {n for n in scoped_nets if n.startswith(('USB_', 'SOC_USB_', 'SOC_VBUS_',
                                                          'VBUS_', 'MUX_', 'CC_'))}
    dedicated.update(p.GetNetname() for p in all_pads.values()
                     if p.GetNetname().startswith('ADDON_USB_'))
    local_ids = {uid(p) for p in local}
    seen = set()
    group_for_item = {}
    connected_copper = set()
    groups = defaultdict(list)
    local_returns = {}
    scoped_pads = local + sorted((p for p in all_pads.values()
                                 if uid(p) not in local_ids and p.GetNetname() in dedicated),
                                key=uid)
    for p in scoped_pads:
        if uid(p) in seen:
            continue
        connected = {uid(i) for i in board.GetConnectivity().GetConnectedItems(p)} | {uid(p)}
        seen.update(connected)
        connected_copper.update(connected)
        if p.GetNetname() not in dedicated:
            group_id = min(connected & local_ids)
            group_for_item.update((item_id, group_id) for item_id in connected)
        member_ids = connected & all_pads.keys()
        if p.GetNetname() not in dedicated:
            anchor = min(member_ids - local_ids, default=None)
            if anchor:
                local_returns[min(member_ids & local_ids)] = pad_info(board, all_pads[anchor])
            member_ids &= local_ids
        groups[p.GetNetname()].append(sorted((pad_info(board, all_pads[i]) for i in member_ids),
                                             key=lambda info: (info['pad'], info['uuid'])))
    open_rows = defaultdict(list)
    interface_rows = defaultdict(list)
    for row in rows:
        n = net(row)
        local_pad = any(i['uuid'] in local_ids for i in row['items'])
        if n in dedicated or n.startswith('ADDON_USB_') or local_pad:
            open_rows[classify(n, row)].append({'net': n, 'items': row['items']})
        elif n in scoped_nets:
            anchors = [group_for_item.get(item['uuid']) for item in row['items']]
            if any(anchors):
                interface_rows[n].append({'items': row['items'], 'local_group_anchors': anchors})
    # For shared rails a DRC edge can end at a trace or at a remote pad in
    # a group that already contains USB loads. Report those as interfaces.
    for islands in groups.values():
        islands.sort(key=lambda island: (island[0]['pad'], island[0]['uuid']))
    interfaces = {}
    for name in sorted(scoped_nets - dedicated):
        open_count = sum(net(row) == name for row in rows)
        interfaces[name] = {'board_open_count': open_count,
                            'local_pad_groups': groups[name], 'adjacent_open_edges': interface_rows[name]}
    placements = {ref: {'uuid': uid(f), 'xy_mm': xy(f.GetPosition()),
                        'orientation_deg': f.GetOrientationDegrees(),
                        'layer': board.GetLayerName(f.GetLayer())}
                  for ref, f in sorted(footprints.items()) if ref in refs}
    copper = []
    for track in board.GetTracks():
        if track.GetNetname() not in dedicated and uid(track) not in connected_copper:
            continue
        if track.GetNetname() not in dedicated:
            x, y = xy(track.GetPosition())
            if not (0 <= x <= 20 and 12 <= y <= 29):
                continue
        via = isinstance(track, pcb.PCB_VIA)
        copper.append({'uuid': uid(track), 'net': track.GetNetname(),
                       'layer': board.GetLayerName(track.GetLayer()),
                       'start_mm': xy(track.GetStart()), 'end_mm': xy(track.GetEnd()),
                       'width_mm': (track.GetWidth(track.GetLayer()) if via else track.GetWidth()) / 1e6,
                       'drill_mm': track.GetDrillValue() / 1e6 if via else None})
    return {'copper': sorted(copper, key=lambda item: item['uuid']), 'open_groups': dict(open_rows), 'dedicated_pad_groups': dict(sorted(
        (name, groups[name]) for name in dedicated)), 'shared_interfaces': interfaces,
        'shared_group_anchors': local_returns, 'placements': placements}


def native_point(coords):
    return pcb.VECTOR2I(*(round(n * 1e6) for n in coords))


def screen():
    board = load(source)
    parts = {f.GetReference(): f for f in board.GetFootprints()}
    trials = [
        ('J1.B6', 'J1.A6', 0.20), ('J1.A6', 'U9.1', 0.20),
        ('J1.A7', 'U9.2', 0.20), ('J1.A11', 'U8.4', 0.30),
        ('J1.A10', 'U8.5', 0.30), ('U8.4', 'U6.19', 0.30),
        ('U8.5', 'U6.18', 0.30), ('U6.17', 'C601.1', 0.30),
        ('U6.16', 'C602.1', 0.30), ('U6.21', 'C603.1', 0.30),
        ('U6.20', 'C604.1', 0.30), ('U1.1P14', 'R1506.1', 0.20),
        ('J1.A2', 'U7.1', 0.30), ('J1.A2', 'C601.2', 0.30),
        ('U7.2', 'C602.2', 0.30), ('C602.2', 'J1.A3', 0.30),
        ('J1.B11', 'U7.4', 0.30), ('U7.4', 'U6.15', 0.30),
        ('J1.B10', 'U7.5', 0.30), ('U7.5', 'U6.14', 0.30),
        ('C603.2', 'J1.B2', 0.30), ('U8.1', 'C603.2', 0.30),
        ('J1.B3', 'U8.2', 0.30), ('C604.2', 'J1.B3', 0.30),
        ('U6.6', 'U1.AD26', 0.30), ('U6.7', 'U1.AD27', 0.30),
        ('U6.9', 'U1.AB26', 0.30), ('U6.10', 'U1.AB27', 0.30),
        ('U9.2', 'U1.AF26', 0.20), ('U9.1', 'U1.AF27', 0.20),
        ('R1601.2', 'U1.1L14', 0.20), ('R1602.2', 'U1.1M15', 0.20),
        ('R1601.1', 'U1.1M10', 0.20), ('C1635.1', 'U1.1K15', 0.20),
        ('J3.19', 'U1.AE27', 0.20), ('J3.21', 'U1.AE26', 0.20),
    ]
    layers = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu)
    shapes = defaultdict(list)
    catalog = {}
    for item in [*board.GetTracks(), *(p for f in parts.values() for p in f.Pads())]:
        if isinstance(item, pcb.PAD):
            geometry = pad_info(board, item)
        else:
            geometry = {'start_mm': xy(item.GetStart()), 'end_mm': xy(item.GetEnd()),
                        'layer': board.GetLayerName(item.GetLayer())}
        catalog[uid(item)] = {**geometry, 'net': item.GetNetname()}
        for layer in layers:
            if not item.IsOnLayer(layer):
                continue
            if isinstance(item, pcb.PAD) and not item.FlashLayer(layer):
                continue
            shapes[layer].append((item.GetNetCode(), uid(item), item.GetEffectiveShape(layer)))
    keepouts = [z for z in [*board.Zones(), *(z for f in parts.values() for z in f.Zones())]
                if z.GetIsRuleArea()]
    for area in keepouts:
        box = area.GetBoundingBox()
        catalog[uid(area)] = {'kind': 'keepout', 'origin_mm': xy(box.GetOrigin()),
                              'size_mm': xy(box.GetSize())}
    clearance = pcb.FromMM(.20)

    def obstacles(shape, layer, code, is_via=False):
        caught = {key for net_code, key, obstacle in shapes[layer]
                  if net_code != code and obstacle.Collide(shape, clearance)}
        for area in keepouts:
            if area.IsOnLayer(layer) and (area.GetDoNotAllowVias() if is_via
                                         else area.GetDoNotAllowTracks()):
                if area.Outline().Collide(shape, 0):
                    caught.add(uid(area))
        return caught

    output = []
    for first, second, width in trials:
        left, right = (parts[ref].FindPadByNumber(number)
                       for ref, number in (first.split('.'), second.split('.')))
        assert left.GetNetCode() == right.GetNetCode()
        a, b = xy(left.GetPosition()), xy(right.GetPosition())
        launch_layer, landing_layer = copper_layer(left), copper_layer(right)
        hypotheses = []
        if launch_layer == landing_layer:
            hypotheses.extend([
                ('direct', [(landing_layer, a, b)], []),
                ('x_then_y', [(landing_layer, a, [b[0], a[1]]),
                              (landing_layer, [b[0], a[1]], b)], []),
                ('y_then_x', [(landing_layer, a, [a[0], b[1]]),
                              (landing_layer, [a[0], b[1]], b)], []),
            ])
        # Two off-pad PTH at a 1 mm offset, in both Y directions.
        # In1/In4 serve as references and the signal runs on In2.
        for offset in (-1, 1):
            v1, v2 = [a[0], a[1] + offset], [b[0], b[1] + offset]
            hypotheses.append((f'In2_PTH_y{offset:+}', [(launch_layer, a, v1),
                              (pcb.In2_Cu, v1, v2), (landing_layer, v2, b)], [v1, v2]))
        for name, segments, vias in hypotheses:
            blocked = []
            for layer, begin, end in segments:
                shape = pcb.SHAPE_SEGMENT(native_point(begin), native_point(end), pcb.FromMM(width))
                blocked.append({'layer': board.GetLayerName(layer), 'start_mm': begin, 'end_mm': end,
                                'obstacles': sorted(obstacles(shape, layer, left.GetNetCode()))})
            pth = []
            for via in vias:
                hole = pcb.SHAPE_CIRCLE(native_point(via), pcb.FromMM(.225))
                colliding = set()
                for layer in layers:
                    colliding.update(obstacles(hole, layer, left.GetNetCode(), is_via=True))
                for pad in (left, right):
                    if pad.GetEffectiveShape(copper_layer(pad)).Collide(hole, pcb.FromMM(.05)):
                        colliding.add(uid(pad))
                pth.append({'xy_mm': via, 'obstacles': sorted(colliding)})
            output.append({'pads': [first, second], 'net': left.GetNetname(),
                           'width_mm': width, 'hypothesis': name, 'segments': blocked, 'vias': pth})
    used = {key for trial in output for element in trial['segments'] + trial['vias']
            for key in element['obstacles']}
    result = {'trials': output, 'parent_objects': {key: catalog[key] for key in sorted(used)}}
    (root / 'screen.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')


def verify():
    fresh, archived = (read(root / name) for name in ('fresh.json', 'drc.json'))
    baseline = signatures(fresh['violations'])
    opens = open_counts(fresh)
    assert baseline == signatures(archived['violations']) and sum(baseline.values()) == 121
    assert opens == open_counts(archived)
    assert sum(opens.values()) == 287 and len(opens) == 189
    original = load(source)
    pairs = read(manifest_path)['verified_pairs']
    assert len(pairs) == 921
    inherited_pairs(original, pairs)
    result = inventory(original, fresh['unconnected_items'])
    archived_inventory = inventory(original, archived['unconnected_items'])
    result['archived_open_groups'] = archived_inventory['open_groups']
    result['fresh_vs_archived_drc_endpoint_changes'] = changed_open_endpoints(archived, fresh)
    result.update(parent_pcb_sha256=sha(source), manifest_sha256=sha(manifest_path), dry_geometry=read(root / 'screen.json'),
                  kicad_version=fresh['kicad_version'], replay={},
                  selector_copper_and_placement_delta=read(root / 'selector-delta.json'))
    for name in ('refill', 'selector'):
        folder = root / name
        board_path = folder / source.name
        board = load(board_path)
        report = read(folder / 'drc.json')
        current = signatures(report['violations'])
        assert current == baseline
        assert open_counts(report) == opens
        if name == 'selector':
            check_connectivity(board, pairs)
        else:
            inherited_pairs(board, pairs)
            assert records(board_path.read_text()) == records(source.read_text())
            assert plane(board) == plane(original)
        result['replay'][name] = {
            'board_sha256': sha(board_path), 'open_items': len(report['unconnected_items']),
            'open_nets': len(opens),
            'endpoint_changes_vs_fresh': changed_open_endpoints(fresh, report), 'preserved_drc_signatures': sum(current.values()),
            'previous_pairs': len(pairs), 'selector_pairs': 4 if name == 'selector' else 0,
            'GND_planes_equal_to_parent': plane(board) == plane(original),
        }
    print(json.dumps(result, indent=2, sort_keys=True))


assert sha(manifest_path) == '808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277'
assert sha(source) == read(manifest_path)['sha256']
{'prepare': prepare, 'verify': verify, 'screen': screen}[sys.argv[1]]()
