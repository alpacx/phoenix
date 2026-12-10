"""SECTION-STORAGE: immutable parent, local VDDI witnesses, USB combination."""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import sys
import uuid

import pcbnew as pcb

root = Path(sys.argv[2]).resolve()
layout = root / 'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel'
selector = layout.parent / 'usb-current-selector'
sys.path.insert(0, str(selector))
from verify_layout_delta import check_connectivity, records, write_combined_layout

source = root / 'phy-joint.kicad_pcb'
stub_id = '4f8427f4-8385-4701-aae6-fa62d09d4ee2'
capacitor_id = '1de0c0af-8f80-426d-a78d-e32a0c8d477b'
cases = ('refill', 'surface', 'inner', 'south', 'offset', 'returns', 'usb', 'south-usb')
targets = ('C2', 'C4', 'N2', 'N5', 'C6', 'M5', 'M6')


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


def uid(item):
    return item.m_Uuid.AsString()


def xy(point):
    return [point.x / 1e6, point.y / 1e6]


def point(x, y):
    return pcb.VECTOR2I(round(x * 1e6), round(y * 1e6))


def pad(board, name):
    ref, number = name.split('.')
    return board.FindFootprintByReference(ref).FindPadByNumber(number)


def load(path):
    board = pcb.LoadBoard(str(path))
    board.BuildConnectivity()
    return board


def geometry(board, item):
    data = {'uuid': uid(item), 'net': item.GetNetname(),
            'layer': board.GetLayerName(item.GetLayer())}
    if isinstance(item, pcb.PAD):
        data.update(pad=item.GetParentFootprint().GetReference() + '.' + item.GetNumber(),
                    xy=xy(item.GetPosition()), size=xy(item.GetSize()))
    else:
        data.update(start=xy(item.GetStart()), end=xy(item.GetEnd()),
                    width=(item.GetWidth(item.GetLayer()) if isinstance(item, pcb.PCB_VIA)
                           else item.GetWidth()) / 1e6)
        if isinstance(item, pcb.PCB_VIA):
            data.update(drill=item.GetDrillValue() / 1e6, bottom='B.Cu')
    return data


def prepare():
    for name in cases[:-1]:
        prepare_case(name)


def prepare_case(name):
    directory = root / name
    directory.mkdir()
    config = selector if name.endswith('usb') else root
    for file in ('phy-joint.kicad_pro', 'phy-joint.kicad_dru', 'fp-lib-table'):
        shutil.copyfile(config / file, directory / file)
    destination = directory / source.name
    if name == 'usb':
        base = read(layout / 'layout-pmic-image-c468.json')
        variant = read(selector / 'verification.json')
        assert sha(layout / base['board']) == base['sha256'] == variant['parent']
        assert sha(selector / source.name) == variant['pcb_sha256']
        write_combined_layout(layout / base['board'], source, selector / source.name, destination)
        return
    if name == 'south-usb':
        write_combined_layout(source, root / 'south' / source.name, root / 'usb' / source.name,
                              destination)
        return
    board = load(source)
    cap, target = pad(board, 'C8001.1'), pad(board, 'U8001.C2')
    stub = next(item for item in board.GetTracks() if uid(item) == stub_id)
    before = {
        'lands': [geometry(board, pad(board, ref)) for ref in
                  ('C8001.1', 'C8001.2', *('U8001.' + p for p in targets))],
        'existing_GND_stub': geometry(board, stub),
    }
    write(directory / 'before.json', before)
    added = {}

    def track(label, layer, start, end):
        item = pcb.PCB_TRACK(board)
        item.SetStart(start)
        item.SetEnd(end)
        item.SetWidth(200000)
        item.SetLayer(layer)
        board.Add(item)
        item.SetNet(target.GetNet())
        added[label] = item

    def via(label, land, position):
        item = pcb.PCB_VIA(board)
        item.SetViaType(pcb.VIATYPE_THROUGH)
        item.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
        item.SetWidth(450000)
        item.SetDrill(200000)
        item.SetPosition(position)
        board.Add(item)
        item.SetNet(land.GetNet())
        added[label] = item

    if name in ('south', 'offset'):
        cap.GetParentFootprint().SetPosition(point(30.45, 13.55 if name == 'south' else 13.35))
        stub.SetStart(pad(board, 'C8001.2').GetPosition())
    if name == 'surface':
        path = (target.GetPosition(), point(34.5, 12.0), cap.GetPosition())
        for index, (start, end) in enumerate(itertools.pairwise(path)):
            track(f'surface-{index}', pcb.B_Cu, start, end)
    if name in ('inner', 'offset'):
        start = target.GetPosition()
        if name == 'offset':
            start = point(35.175, 11.325)
            track('offset-escape', pcb.B_Cu, target.GetPosition(), start)
        via('c2-via', target, start)
        via('cap-via', cap, cap.GetPosition())
        track('inner-link', pcb.In3_Cu, start, cap.GetPosition())
    if name == 'returns':
        for number in ('C4', 'N2', 'N5'):
            land = pad(board, 'U8001.' + number)
            via(number, land, land.GetPosition())

    pcb.SaveBoard(str(destination), board)
    contents = destination.read_text()
    delta = {}
    for label, item in added.items():
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix/section-storage/{name}/{label}'))
        contents = contents.replace(uid(item), key)
        delta[label] = geometry(board, item) | {'uuid': key}
    if name in ('south', 'offset'):
        delta['restored_GND_stub'] = geometry(board, stub)
        delta['capacitor_pads'] = [geometry(board, pad(board, 'C8001.' + n)) for n in ('1', '2')]
    destination.write_text(contents)
    write(directory / 'delta.json', delta)


def signatures(report):
    return Counter((row['type'], row['severity'],
                    tuple(sorted((i['uuid'], i['pos']['x'], i['pos']['y']) for i in row['items'])))
                   for row in report['violations'])


def net(row):
    return re.search(r'\[([^]]+)\]', row['items'][0]['description'])[1]


def select(row):
    return net(row).startswith(('EMMC_', 'SOC_EMMC_')) or any(
        re.search(r'\b(?:U8001|[CR]800[1-9])\b', i['description']) for i in row['items'])


def retained(board, pairs):
    cache = {}

    def connected(first, second):
        if first not in cache:
            cache[first] = {uid(i) for i in board.GetConnectivity().GetConnectedItems(pad(board, first))}
        return uid(pad(board, second)) in cache[first]

    return sum(connected(first, second) for first, second in pairs)


def plane(board):
    return {board.GetLayerName(layer): [
        hashlib.sha256(str(zone.GetFilledPolysList(layer).Format()).encode()).hexdigest()
        for zone in board.Zones() if zone.GetNetname() == 'GND' and zone.IsOnLayer(layer)]
        for layer in (pcb.In1_Cu, pcb.In4_Cu)}


def verify():
    fresh = read(root / 'fresh.json')
    archived = read(root / 'drc.json')
    baseline = signatures(fresh)
    assert baseline == signatures(archived) and sum(baseline.values()) == 121
    opens = Counter(map(net, fresh['unconnected_items']))
    assert sum(opens.values()) == 287 and len(opens) == 189
    manifest = read(layout / 'layout-c1612-r1503.json')
    pairs = manifest['verified_pairs']
    board = load(source)
    pads = [p for f in board.GetFootprints() for p in f.Pads()]
    reset = sorted((p for p in pads if p.GetNetname() == 'EMMC_RESET_N'), key=uid)
    reset_pair = [geometry(board, p)['pad'] for p in reset]
    assert len(reset_pair) == 2 and retained(board, [reset_pair]) == 1
    rings = {}
    for number in targets:
        target = pad(board, 'U8001.' + number)
        lands = [p for p in target.GetParentFootprint().Pads()
                 if math.isclose(math.dist(xy(p.GetPosition()), xy(target.GetPosition())), 0.5)]
        rings[number] = sorted((geometry(board, p) for p in [target, *lands]), key=lambda d: d['pad'])
    assert len(pairs) == 921 and retained(board, pairs) == 921
    cap_returns = [('C8001.2', geometry(board, p)['pad']) for p in pads
                   if p.GetNetname() == 'GND' and p.GetParentFootprint().GetReference() == 'U8001'
                   and retained(board, [('C8001.2', geometry(board, p)['pad'])])]
    storage_pads = {uid(p) for p in pads if p.GetNetname().startswith(('EMMC_', 'SOC_EMMC_'))}
    groups = {}
    for p in sorted(pads, key=lambda land: geometry(board, land)['pad']):
        if uid(p) not in storage_pads:
            continue
        members = {uid(p)} | {uid(o) for o in board.GetConnectivity().GetConnectedItems(p)}
        storage_pads.difference_update(members)
        groups.setdefault(p.GetNetname(), []).append(
            sorted((geometry(board, land) for land in pads if uid(land) in members),
                   key=lambda row: row['pad']))
    result = {
        'pcb_sha256': sha(source), 'kicad': pcb.Version(), 'parent_pairs': len(pairs),
        'parent_open_items': sum(opens.values()), 'parent_open_nets': len(opens),
        'parent_drc_uuid_xy': sum(baseline.values()),
        'storage_open_items': [row for row in fresh['unconnected_items'] if select(row)],
        'reset': [geometry(board, p) for p in reset], 'C8001_returns': sorted(cap_returns),
        'land_geometry': rings, 'physical_pad_groups': groups,
        'local_before_each_delta': read(root / 'refill' / 'before.json'), 'cases': {},
    }
    parent_plane = plane(board)
    parent_records = records(source.read_text())
    for name in cases:
        directory = root / name
        path = directory / source.name
        saved = load(path)
        report = read(directory / 'drc.json')
        current = signatures(report)
        reference = plane(saved)
        info = {
            'pcb_sha256': sha(path), 'added_drc': sorted((current - baseline).elements()),
            'removed_drc': sorted((baseline - current).elements()),
            'open_items_diagnostic': len(report['unconnected_items']),
            'open_nets_diagnostic': len(set(map(net, report['unconnected_items']))),
            'GND_polygon_serialization_equal': {layer: hashes == reference[layer]
                                               for layer, hashes in parent_plane.items()},
            'reset_pairs': retained(saved, [reset_pair]),
        }
        info['C8001_returns'] = retained(saved, cap_returns)
        if name.endswith('usb'):
            check_connectivity(saved, pairs)
            info.update(previous_pairs=921, usb_pairs=4)
        else:
            info.update(previous_pairs=retained(saved, pairs),
                        delta=read(directory / 'delta.json'))
        result['cases'][name] = info
        if not name.endswith('usb'):
            joins = [('C8001.1', 'U8001.C2'), *[('C8001.2', 'U8001.' + p) for p in ('C4', 'N2', 'N5')]]
            info['local_pair_checks_diagnostic'] = {
                second: bool(retained(saved, [(first, second)])) for first, second in joins}
        if name == 'usb':
            usb_plane = reference
            usb_records = records(path.read_text())
        if name in ('south', 'south-usb'):
            before = usb_records if name == 'south-usb' else parent_records
            after = records(path.read_text())
            assert before.keys() == after.keys()
            changed = sorted(key for key in before if before[key] != after[key])
            assert changed == sorted((capacitor_id, stub_id))
            info['changed_footprint_and_copper_uuids'] = changed
        if name == 'south-usb':
            assert reference == usb_plane
            info['GND_polygons_equal_to_USB_parent'] = True
        if name in ('refill', 'south', 'usb', 'south-usb'):
            assert current == baseline and Counter(map(net, report['unconnected_items'])) == opens
            assert info['previous_pairs'] == 921 and info['reset_pairs'] == 1
            assert info['C8001_returns'] == 8
    assert result['cases']['south']['GND_polygon_serialization_equal'] == {'In1.Cu': True, 'In4.Cu': True}
    assert sha(source) == manifest['sha256']
    print(json.dumps(result, indent=2, sort_keys=True))


assert sha(source) == read(layout / 'layout-c1612-r1503.json')['sha256']
if __name__ == '__main__':
    {'prepare': prepare, 'verify': verify, 'combine-south': lambda: prepare_case('south-usb')}[sys.argv[1]]()
