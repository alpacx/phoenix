"""Read-only inventory of the re-opened pair, before considering removal."""
import json
import math

import pcbnew as pcb

from replay import geometry, load, read, root, select, sha, signatures, source, uid, xy

candidate_obstacles = {
    '7aa3cff4-dac5-4612-a6f0-a547e9eb32a9',
    '84b1f29e-bcea-4b60-9b77-8e69903c2176',
    'afb4c3cc-707d-4119-9432-7198349c7167',
}

board = load(source)
pads = [pad for fp in board.GetFootprints() for pad in fp.Pads()]
tracks = list(board.GetTracks())
refs = ('R8002', 'R8004')
endpoints = {'U1.M25', 'U1.M26', 'U8001.M5', 'U8001.M6', 'U1.L26', 'U8001.H5'}
probe_centres = {
    '7aa3cff4-dac5-4612-a6f0-a547e9eb32a9': ('U8001.A3', (35.500, 12.750)),
    '84b1f29e-bcea-4b60-9b77-8e69903c2176': ('U8001.M6', (37.425, 7.200)),
}


def land_geometry(pad):
    result = geometry(board, pad)
    result['layer'] = board.GetLayerName(pad.GetParentFootprint().GetLayer())
    result['connected_tracks'] = sorted(uid(item) for item in
                                        board.GetConnectivity().GetConnectedTracks(pad))
    return result


def obstacle_geometry(item):
    result = geometry(board, item)
    result['connected_pads'] = sorted(
        geometry(board, pad)['pad']
        for pad in board.GetConnectivity().GetConnectedItems(item)
        if isinstance(pad, pcb.PAD)
    )
    if uid(item) in probe_centres:
        pad, centre = probe_centres[uid(item)]
        start, end = result['start'], result['end']
        direction = [b - a for a, b in zip(start, end)]
        offset = [b - a for a, b in zip(start, centre)]
        fraction = sum(a * b for a, b in zip(direction, offset)) / sum(d * d for d in direction)
        nearest = [a + min(1, max(0, fraction)) * d for a, d in zip(start, direction)]
        distance = math.dist(centre, nearest)
        result['probe'] = {
            'source_pad': pad, 'centre_mm': centre,
            'axis_distance_mm': round(distance, 6),
            'copper_to_copper_mm': round(distance - result['width'] / 2 - 0.225, 6),
            'hole_to_copper_mm': round(distance - result['width'] / 2 - 0.100, 6),
        }
    return result


passives = {}
for ref in refs:
    fp = board.FindFootprintByReference(ref)
    passives[ref] = {
        'uuid': uid(fp), 'xy_mm': xy(fp.GetPosition()),
        'layer': board.GetLayerName(fp.GetLayer()),
        'angle_deg': fp.GetOrientationDegrees(),
        'pads': sorted((land_geometry(p) for p in fp.Pads()), key=lambda p: p['pad']),
    }
lands = [land_geometry(p) for p in pads]
nets = {'EMMC_CMD', 'SOC_EMMC_CLK', 'EMMC_CLK'}
dedicated = sorted((geometry(board, item) for item in tracks if item.GetNetname() in nets),
                   key=lambda row: row['uuid'])
attached = {key for fp in passives.values() for pad in fp['pads']
            for key in pad['connected_tracks']}
fresh = read(root / 'fresh.json')
print(json.dumps({
    'parent_sha256': sha(source),
    'passives': passives,
    'endpoints': sorted((p for p in lands if p['pad'] in endpoints), key=lambda p: p['pad']),
    'dedicated_copper': dedicated,
    'passive_attached_copper': sorted((geometry(board, item) for item in tracks
                                      if uid(item) in attached), key=lambda row: row['uuid']),
    'open_groups': [row for row in fresh['unconnected_items'] if select(row)],
    'candidate_obstacles': sorted((obstacle_geometry(item) for item in tracks
                               if uid(item) in candidate_obstacles), key=lambda row: row['uuid']),
    'pull_up_group': sorted(geometry(board, p)['pad'] for p in
                            board.GetConnectivity().GetConnectedItems(
                                board.FindFootprintByReference('R8002').FindPadByNumber('1'))
                            if isinstance(p, pcb.PAD)),
    'global_open': len(fresh['unconnected_items']),
    'drc_signatures': sum(signatures(fresh).values()),
}, indent=2, sort_keys=True))
