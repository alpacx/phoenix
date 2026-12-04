"""Read-only KiCad inventory for the proposed U1 coexistence windows."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parents[1]
LAYOUT = MIGRATION / 'experiments/phy-power-parallel'
WINDOW = (24, 1, 67, 35)
LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu')
MEM = {'LPDDR4_DM0_B', 'LPDDR4_DQS0N_B', 'LPDDR4_DQS0P_B'}
MEM.update(f'LPDDR4_DQ{index}_B' for index in range(8))

# Rectangular review envelopes in board coordinates. Through-hole interactions
# cross these 2D layer views even when an inner-layer land is unflashed.
REGIONS = {
    'U1-ETH': ((35.5, 20.25, 39.25, 25.5), ('F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu')),
    'ETH-watch-between-U1-U5': ((39.25, 19.75, 58.0, 35.0), LAYERS),
    'U5-ETH': ((58.0, 25.5, 67.0, 35.0), LAYERS),
    'U2-MEM': ((24.675, 1.175, 35.325, 16.825), LAYERS),
    'MEM-launches': ((26.35, 9.42, 48.45, 16.55), LAYERS),
    'MEM-B-rear-trunk': ((34.0, 10.95, 40.0, 15.95), ('In4.Cu', 'B.Cu')),
    'FLASH-pad-field': ((34.625, 5.625, 41.375, 12.375), LAYERS),
    'FLASH-north-pullups': ((34.0, 1.0, 47.15, 4.65), ('In4.Cu', 'B.Cu')),
    'FLASH-M5-K5': ((36.4, 6.425, 38.775, 8.05), LAYERS),
    'U1-FLASH': ((46.0, 16.5, 50.275, 19.75), LAYERS),
    'MEM-FLASH-In2': ((33.0, 12.2, 48.25, 15.5), ('In1.Cu', 'In2.Cu')),
    'MEM-FLASH-A13-A14': ((40.25, 11.75, 41.75, 13.1), LAYERS),
    'ETH-WIFI-pocket': ((61.8, 26.55, 64.57, 27.73), ('In4.Cu', 'B.Cu')),
}
FLASH_REFS = {'R8002', 'R8003', 'R8006', 'C8003'}
FLASH_WITNESSES = {'U8001.A13', 'U8001.A14', 'U8001.E7', 'U8001.M6'}

def git_json(revision, file):
    path = (MIGRATION / 'review' / file).relative_to(MIGRATION.parents[2])
    return json.loads(subprocess.check_output(
        ['git', 'show', f'{revision}:{path}'], cwd=MIGRATION,
    ))

def uid(item):
    return item.m_Uuid.AsString()

def xy(point):
    return [pcb.ToMM(point.x), pcb.ToMM(point.y)]

def bounds(item):
    if isinstance(item, pcb.FOOTPRINT):
        box = item.GetBoundingBox(False, False)
    else:
        box = item.GetBoundingBox()
    return tuple(pcb.ToMM(n) for n in
                 (box.GetX(), box.GetY(), box.GetRight(), box.GetBottom()))

def intersects(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]

def polygon(box):
    x0, y0, x1, y1 = box
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]

def signatures(drc):
    return Counter((item['type'], item['severity'], tuple(sorted(
        (obj['uuid'], obj['pos']['x'], obj['pos']['y']) for obj in item['items']
    ))) for item in drc['violations'])

def describe(item, layer_ids):
    row = {'uuid': uid(item), 'kind': type(item).__name__, 'net': item.GetNetname(),
           'bounds_mm': bounds(item)}
    if isinstance(item, pcb.PAD):
        row['pad'] = f'{item.GetParentFootprint().GetReference()}.{item.GetNumber()}'
        row['xy_mm'] = xy(item.GetPosition())
        row['layers'] = [name for name, layer in layer_ids.items()
                         if item.IsOnLayer(layer) and item.FlashLayer(layer)]
    elif isinstance(item, pcb.PCB_VIA):
        row['xy_mm'] = xy(item.GetPosition())
        row['drill_mm'] = pcb.ToMM(item.GetDrillValue())
        row['layers'] = [name for name, layer in layer_ids.items() if item.IsOnLayer(layer)]
        row['flashed_layers'] = [name for name, layer in layer_ids.items()
                                 if item.IsOnLayer(layer) and item.FlashLayer(layer)]
    elif isinstance(item, pcb.PCB_TRACK):
        row.update(layers=[item.GetLayerName()], start_mm=xy(item.GetStart()),
                   end_mm=xy(item.GetEnd()), width_mm=pcb.ToMM(item.GetWidth()))
    else:
        row.update(layers=[name for name, layer in layer_ids.items() if item.IsOnLayer(layer)])
    return row

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native_drc', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    path = LAYOUT / checkpoint['board']
    sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    assert sha256 == checkpoint['sha256']
    drc = json.loads(args.native_drc.read_text())
    archived = json.loads((LAYOUT / checkpoint['drc']).read_text())
    assert signatures(drc) == signatures(archived)
    open_nets = Counter(re.search(r'\[(.*?)\]', entry['items'][0]['description']).group(1)
                        for entry in drc['unconnected_items'])
    assert len(open_nets) == checkpoint['open_nets']
    assert sum(open_nets.values()) == checkpoint['remaining_minimum_joins']
    dangling = {obj['uuid'] for entry in drc['violations'] if entry['type'] == 'via_dangling'
                for obj in entry['items']}
    report = git_json('07d2c2a4', 'mem-byte-lane-review/geometry.json')
    flash_report = git_json('13232d7f', 'emmc-north-eth-cfg-ext/joint-launch.json')
    assert report['board_sha256'] == flash_report['source_sha256'] == checkpoint['parent_sha256']
    board = pcb.LoadBoard(str(path))
    layer_ids = {name: board.GetLayerID(name) for name in LAYERS}
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    body = {ref: {'uuid': uid(footprints[ref]), 'layer': footprints[ref].GetLayerName(),
                  'bounds_mm': bounds(footprints[ref])} for ref in ('U1', 'U2', 'U5', 'U8001')}
    board.BuildConnectivity()

    rows = {}
    eth, mem, flash = set(), set(), set()
    flash_released = set(flash_report['released_records'])
    pads = [pad for fp in footprints.values() for pad in fp.Pads()]
    for item in [*board.GetTracks(), *pads]:
        if not intersects(bounds(item), WINDOW):
            continue
        row = describe(item, layer_ids)
        key, net, terminal = row['uuid'], row['net'], row.get('pad', '')
        if net.startswith(('ETH_', 'PHY_')) or net == '+1V0_PHY':
            eth.add(key)
        if net in MEM:
            mem.add(key)
        if net.startswith('EMMC_') or terminal in FLASH_WITNESSES or key in flash_released:
            flash.add(key)
        if terminal.split('.')[0] in FLASH_REFS:
            flash.add(key)
        rows[key] = row
    for ref in sorted(FLASH_REFS):
        footprint = footprints[ref]
        key = uid(footprint)
        flash.add(key)
        rows[key] = {'uuid': key, 'kind': type(footprint).__name__, 'net': '',
                     'ref': ref, 'bounds_mm': bounds(footprint),
                     'layers': [footprint.GetLayerName()]}
    assert flash_released <= flash
    assert not (eth & mem or eth & flash or mem & flash)
    # Include the released EXP segment as a shared dependency even if a given
    # B0B route does not intersect the specific part used by the channel-A study.
    exp_uuid = '58877b57-bd40-4857-90e0-ca1e703fd44f'
    assert rows[exp_uuid]['net'] == 'EXP_GPIO1'
    checks = {}
    terminal_rows = {}
    used_obstacles = {exp_uuid}
    for name, option in report['options'].items():
        checks[name] = {}
        assert set(option['nets']) == MEM
        for net, value in option['nets'].items():
            if net not in terminal_rows:
                endpoints = []
                for item in value['terminals_u2_u1']:
                    ref, pin = item['pad'].split('.')
                    pad = footprints[ref].FindPadByNumber(pin)
                    via = item['via']['uuid']
                    assert via in mem and via in dangling and via in {
                        uid(track) for track in board.GetConnectivity().GetConnectedItems(pad)
                    }, (net, via, via in mem, via in dangling)
                    assert uid(pad) in mem and rows[uid(pad)]['xy_mm'] == item['pad_xy_mm']
                    assert rows[via]['xy_mm'] == item['via']['xy_mm']
                    endpoints.append({'pad': item['pad'], 'pad_uuid': uid(pad), 'via_uuid': via,
                                      'return_via_uuid': item['nearest_common_gnd']['uuid']})
                    used_obstacles.add(item['nearest_common_gnd']['uuid'])
                terminal_rows[net] = endpoints
            hits = {'ETH': [], 'FLASH': [], 'shared': []}
            for key, desc in value['foreign_hits'].items():
                assert rows[key]['net'] == desc['net'], key
                owner = 'ETH' if key in eth else 'FLASH' if key in flash else 'shared'
                if owner == 'shared' and desc['net'] not in {'EXP_GPIO1', '+3V3_IO', '+1V1_LPDDR4'}:
                    continue
                used_obstacles.add(key)
                hits[owner].append({'uuid': key, 'near_mm': desc['sample_xy_mm'],
                                    'copper': desc['copper'], 'hole': desc['hole']})
            checks[name][net] = {'layer': value['layer'], 'reference': value['reference'],
                                 'vertices_mm': value['path_xy_mm'], 'hits': hits}
    for ref, pin in (('U8001', 'A13'), ('U8001', 'A14'), ('U8001', 'M5'), ('U8001', 'K5')):
        assert uid(footprints[ref].FindPadByNumber(pin)) in flash

    objects = {key: rows[key] for key in sorted(eth | mem | flash | used_obstacles)}
    region_rows = {}
    for name, (box, layers) in REGIONS.items():
        assert all(WINDOW[i] <= box[i] if i < 2 else WINDOW[i] >= box[i] for i in range(4))
        region_rows[name] = {'vertices_mm': polygon(box), 'layers': list(layers)}
    occupancy = {}
    for layer in LAYERS:
        occupancy[layer] = {}
        for name, (box, layers) in REGIONS.items():
            if layer in layers:
                occupancy[layer][name] = {
                    owner: sorted(key for key in identifiers if layer in rows[key]['layers']
                                  and intersects(rows[key]['bounds_mm'], box))
                    for owner, identifiers in (('ETH', eth), ('MEM-B0B', mem), ('FLASH', flash))
                }
    zones = [describe(zone, layer_ids) for zone in board.Zones()
             if intersects(bounds(zone), WINDOW) and zone.GetNetname() in {'GND', '+1V1_LPDDR4'}]
    result = {
        'checkpoint_sha256': sha256, 'kicad_version': pcb.Version(),
        'native_drc': {'signatures_equal_to_archive': True,
                       'counts': dict(Counter(entry['type'] for entry in drc['violations'])),
                       'open_joins': sum(open_nets.values()), 'open_nets': len(open_nets),
                       'ETH_and_FLASH_open_by_net': {net: count for net, count in sorted(open_nets.items())
                                                    if net.startswith(('ETH_', 'PHY_', 'EMMC_'))},
                       'MEM_B0B_open_by_net': {net: open_nets[net] for net in sorted(MEM)}},
        'window_vertices_mm': polygon(WINDOW), 'footprints': body,
        'regions': region_rows, 'occupancy_by_layer_and_region': occupancy,
        'objects_by_uuid': objects,
        'domain_uuids': {'ETH': sorted(eth), 'MEM-B0B': sorted(mem), 'FLASH': sorted(flash)},
        'reference_zones': sorted(zones, key=lambda row: row['uuid']),
        'MEM_B0B_terminals': terminal_rows, 'MEM_B0B_studied_path_hits': checks,
        'FLASH_historical_released_uuids_present_on_LCSC': sorted(flash_released),
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')

if __name__ == '__main__':
    main()
