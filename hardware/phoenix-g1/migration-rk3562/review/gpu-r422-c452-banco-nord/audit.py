"""Compare native DRC, copper edits, planes and reloaded connectivity."""
from collections import Counter
import json
from pathlib import Path
import re
import sys

import pcbnew as p

from packing import screen
from route import BASE, LAYOUT, PARENT_SHA, TRUNK, RECORD, bounds, polygon, records, sha, uid



def signatures(report):
    return Counter((v['type'], v['severity'],
                    tuple(sorted((i['uuid'], i['pos']['x'], i['pos']['y']) for i in v['items'])))
                   for v in report['violations'])


def openings(report):
    return Counter(re.search(r'\[([^]]+)\]', e['items'][0]['description'])[1]
                   for e in report['unconnected_items'])


def pad(board, endpoint):
    ref, number = endpoint.split('.')
    return board.FindFootprintByReference(ref).FindPadByNumber(number)


def island(board, endpoint):
    return {uid(i) for i in board.GetConnectivity().GetConnectedItems(pad(board, endpoint))}


def ground(board, layer):
    shape = p.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == 'GND' and zone.HasFilledPolysForLayer(layer):
            shape.BooleanAdd(zone.GetFilledPolysList(layer))
    return shape


def verify_changes(parent, candidate, delta):
    before, after = [records(path.read_text()) for path in (parent, candidate)]
    moved = {'274175a2-837d-4e8f-b7fb-13e57cbd0863', 'e5aa5272-3585-4f3c-a369-fb9e9a4b4e42'}
    assert before.keys() - after.keys() == delta['removed'].keys()
    assert after.keys() - before.keys() == {i['uuid'] for i in delta['added'].values()}
    assert {k for k in before.keys() & after.keys() if before[k] != after[k]} == moved
    assert before[TRUNK] == after[TRUNK]
    # The only non-object records allowed to change are the zone fills.
    def strip(path):
        text = RECORD.sub('', path.read_text())
        text = re.sub(r'^\t\t\(filled_polygon\b[^\n]*\n.*?^\t\t\)\n', '', text,
                      flags=re.M | re.S)
        return text
    assert strip(parent) == strip(candidate)


def verify_courtyards(parent):
    items = records(parent.read_text())
    actual = {}
    for item in items.values():
        reference = re.search(r'^\t\t\(property "Reference" "(C442|R422|C452)"', item, re.M)
        if reference:
            rect, = [rec for rec in re.findall(r'\(fp_rect\n.*?^\t\t\)', item, re.M | re.S)
                     if '(layer "F.CrtYd")' in rec]
            actual[reference[1]] = tuple(float(value) for tag in ('start', 'end')
                                         for value in re.search(r'\(' + tag + r' ([^)]+)\)', rect)[1].split())
    assert actual == {'R422': (-0.93, -0.47, 0.93, 0.47),
                      'C452': (-0.91, -0.46, 0.91, 0.46),
                      'C442': (-1.70, -0.98, 1.70, 0.98)}
    assert '(at 76 6)' in next(v for v in items.values() if 'property "Reference" "C442"' in v)
    return actual


def audit(layout, name):
    runs = layout / 'runs'
    base, control, coupon = [runs / k for k in (BASE, 'gpu-nord-control', 'gpu-nord-' + name)]
    parent, candidate = [d / 'phy-joint.kicad_pcb' for d in (base, coupon)]
    manifest = json.loads((layout / ('layout-' + BASE + '.json')).read_text())
    assert sha(parent) == sha(control / parent.name) == manifest['sha256'] == PARENT_SHA
    before, regenerated, after = [json.loads((d / 'drc.json').read_text())
                                    for d in (base, control, coupon)]
    a, b = signatures(before), signatures(after)
    assert a == signatures(regenerated) and sum(a.values()) == 121
    assert openings(before) == openings(regenerated)
    assert openings(before) - openings(after) == {'VDD_GPU': 1}
    assert not openings(after) - openings(before)
    assert len(before['unconnected_items']) == 289 and len(after['unconnected_items']) == 288
    delta = json.loads((coupon / 'delta.json').read_text())
    verify_changes(parent, candidate, delta)
    old, board = [p.LoadBoard(str(path)) for path in (parent, candidate)]
    board.BuildConnectivity()
    pairs = manifest['verified_pairs']
    assert len(pairs) == 917
    added_pairs = [['R422.1', 'C442.1'], ['R422.1', 'C432.1']]
    groups = {}
    for first, second in [*pairs, *added_pairs, ['R422.1','C452.1'], ['R422.2','C452.2']]:
        if first not in groups:
            groups[first] = island(board, first)
        assert uid(pad(board, second)) in groups[first], (first, second)
    returns = {}
    old.BuildConnectivity()
    for endpoint in ['C432.2', 'C442.2']:
        old_group, new_group = island(old, endpoint), island(board, endpoint)
        assert old_group == new_group and pad(board, endpoint).GetNetname() == 'GND'
        returns[endpoint] = len(new_group)
    residue = {'VDD_GPU_COM_to_U4.8_open': uid(pad(board, 'U4.8')) not in groups['R422.2'],
               'VDD_GPU_to_L402.2_open': uid(pad(board, 'L402.2')) not in groups['R422.1']}
    assert all(residue.values())
    shorts = [v for v in after['violations'] if v['type'] == 'shorting_items']
    # KiCad's connectivity graph is partitioned by net. Native shorts are the
    # authority for physical isolation between different nets.
    isolated = not shorts
    planes = {}
    added_ids = {t['uuid'] for t in delta['added'].values()}
    added_copper = p.SHAPE_POLY_SET()
    for track in board.GetTracks():
        if uid(track) in added_ids:
            added_copper.BooleanAdd(polygon(track))
    for layer in (p.In1_Cu, p.In4_Cu):
        previous, current = [ground(x, layer) for x in (old, board)]
        gain, loss = p.SHAPE_POLY_SET(current), p.SHAPE_POLY_SET(previous)
        gain.BooleanSubtract(previous)
        loss.BooleanSubtract(current)
        assert loss.Area() < 1e6  # One square micrometre.
        uncovered = p.SHAPE_POLY_SET(added_copper)
        uncovered.BooleanSubtract(current)
        planes[board.GetLayerName(layer)] = {
            'gain_mm2': gain.Area()/1e12, 'loss_mm2': loss.Area()/1e12,
            'new_front_copper_projection_uncovered_mm2': uncovered.Area()/1e12,
        }
    courtyard = {}
    for ref in ('R422', 'C452'):
        fp = board.FindFootprintByReference(ref)
        fp.BuildCourtyardCaches()
        courtyard[ref] = bounds(fp.GetCourtyard(p.F_Cu).BBox())
    j3 = board.FindFootprintByReference('J3')
    j3.BuildCourtyardCaches()
    j3_bounds = bounds(j3.GetCourtyard(p.F_Cu).BBox())
    assert min(box[0] for box in courtyard.values()) > j3_bounds[2]
    assert min(box[1] for box in courtyard.values()) > j3_bounds[3]
    return {'parent_sha256': PARENT_SHA, 'candidate_sha256': sha(candidate),
            'verified_previous_pairs': len(pairs), 'new_connections': added_pairs,
            'restored_compensation_pairs': [['R422.1','C452.1'], ['R422.2','C452.2']],
            'return_groups_preserved': returns, 'residual_opens': residue,
            'physical_isolation': isolated, 'drc_preserved': sum((a & b).values()),
            'new_drc': list((b-a).elements()), 'lost_drc': list((a-b).elements()),
            'open_joins': len(after['unconnected_items']), 'open_nets': len(openings(after)),
            'planes': planes, 'courtyard_bounds_mm': courtyard, 'j3_courtyard_bounds_mm': j3_bounds,
            'nominal_courtyard_local_mm': verify_courtyards(parent), 'packing': screen(),
            'delta': delta}


if __name__ == '__main__':
    layout = Path(sys.argv[1]) / LAYOUT
    report = audit(layout, sys.argv[2])
    print(json.dumps(report, indent=2))
