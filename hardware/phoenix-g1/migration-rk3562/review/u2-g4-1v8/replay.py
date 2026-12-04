"""Rebuild G4 candidates and measure full native and USB parity."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as p

from screen import (DRILL, FRONT_PAD, LAYOUT, NET, POWER_PAD, RADIUS, SOURCE_PAD, WINDOW,
                    ddr_projections, point, powered)
from pcb_preservation import verify_preservation
from rebuild_eth_rxd2_local import CLI, digest, identifier, open_counts, verify_pairs
from route_batch13_pmic_1v8d import loss, net_plane
from route_open_join import find_item, island

SELECTOR = LAYOUT.parent / 'usb-current-selector'
sys.path.insert(0, str(SELECTOR))
from verify_layout_delta import records

def signatures(data):
    return Counter((v['type'], v['severity'], tuple(sorted(
        (i['uuid'], i['pos']['x'], i['pos']['y']) for i in v['items']
    ))) for v in data['violations'])

def drc(board, dest):
    subprocess.run([CLI, 'pcb', 'drc', '--format', 'json', '-o', str(dest), str(board)],
                   check=True, capture_output=True)
    return json.loads(dest.read_text())

def project_copy(origin, target):
    for suffix in ('.kicad_pro', '.kicad_dru'):
        shutil.copyfile(origin.with_suffix(suffix), target.with_suffix(suffix))
    table = (origin.parent / 'fp-lib-table').read_text()
    (target.parent / 'fp-lib-table').write_text(table.replace('${KIPRJMOD}', str(origin.parent)))

def inside(xy, margin):
    return all(low + margin - 1e-8 <= coord <= high - margin + 1e-8
               for low, coord, high in zip(WINDOW[:2], xy, WINDOW[2:]))

def apply(source, target, geometry, width):
    board = p.LoadBoard(str(source))
    code = board.GetNetcodeFromNetname(NET)
    ids = set()
    for i, (side, a, b) in enumerate(geometry['segments']):
        assert side in ('F.Cu', 'B.Cu')
        assert inside(a, width / 2) and inside(b, width / 2)
        segment = p.PCB_TRACK(board)
        segment.SetLayer(board.GetLayerID(side))
        segment.SetStart(point(a))
        segment.SetEnd(point(b))
        segment.SetWidth(p.FromMM(width))
        segment.SetNetCode(code)
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix-u2-g4-1v8-segment-{i}-{side}-{a}-{b}-{width}'))
        segment.SetUuid(p.KIID(key))
        ids.add(key)
        board.Add(segment)
    for xy in geometry['vias_mm']:
        assert inside(xy, RADIUS)
        via = p.PCB_VIA(board)
        via.SetPosition(point(xy))
        via.SetViaType(p.VIATYPE_THROUGH)
        via.SetLayerPair(p.F_Cu, p.B_Cu)
        via.SetWidth(p.FromMM(2 * RADIUS))
        via.SetDrill(p.FromMM(DRILL))
        via.SetNetCode(code)
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix-u2-g4-1v8-via-{xy}'))
        via.SetUuid(p.KIID(key))
        ids.add(key)
        board.Add(via)
    filler = p.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    p.SaveBoard(str(target), board)
    return ids

def connected(board):
    board.BuildConnectivity()
    connected_ids = {identifier(t) for t in island(board, find_item(board, POWER_PAD))}
    return {ref: identifier(find_item(board, ref)) in connected_ids
            for ref in (SOURCE_PAD, FRONT_PAD, 'C2304.1', 'C2306.1', 'C2308.1')}

def pad_return_groups(board):
    ground = find_item(board, 'U4.65')
    if ground.GetNetname() != 'GND':
        ground = find_item(board, 'C2301.2')
    board.BuildConnectivity()
    connected_ids = {identifier(t) for t in island(board, ground)}
    return {ref: identifier(find_item(board, ref)) in connected_ids
            for ref in ('C2304.2', 'C2306.2', 'C2308.2')}

def reference_delta(old, new):
    result = {}
    for layer, before, shapes in ddr_projections(old):
        after = net_plane(new, layer)
        lost = p.SHAPE_POLY_SET(before)
        lost.BooleanSubtract(after)
        affected = []
        for obj, side, coverage in shapes:
            if not coverage.BBox().Intersects(lost.BBox()):
                continue
            common = p.SHAPE_POLY_SET(coverage)
            common.BooleanIntersection(lost)
            if common.Area():
                pad = (f'{obj.GetParentFootprint().GetReference()}.{obj.GetNumber()}'
                       if isinstance(obj, p.PAD) else None)
                affected.append({'uuid': identifier(obj), 'net': obj.GetNetname(), 'pad': pad,
                                 'projected_layer': old.GetLayerName(side),
                                 'projected_ground_loss_mm2': common.Area() / 1e12})
        result[old.GetLayerName(layer)] = {'ground_lost_mm2': lost.Area() / 1e12,
                                          'ground_gained_mm2': loss(after, before),
                                          'preexisting_ddr_projection_losses':
                                              sorted(affected, key=lambda row: row['uuid'])}
    return result

def usb_audit(checkpoint, directory, source, native, native_report, pairs):
    combined = directory / 'usb'
    combined.mkdir(exist_ok=True)
    target_usb = combined / source.name
    project_copy(SELECTOR / source.name, target_usb)
    temp_checkpoint = directory / 'checkpoint.json'
    temp_checkpoint.write_text(json.dumps({
        'board': str(native), 'sha256': digest(native), 'verified_pairs': pairs,
    }))
    script = SELECTOR / 'verify_layout_delta.py'
    for mode in ('write', 'check'):
        subprocess.run([sys.executable, '-B', str(script), str(temp_checkpoint),
                        f'--{mode}-temporary-board', str(target_usb)], check=True, capture_output=True)
    report = drc(target_usb, combined / 'drc.json')
    return {'sha256': digest(target_usb),
            'signatures_equal_to_native': signatures(report) == signatures(native_report),
            'open_counts_equal_to_native': open_counts(report) == open_counts(native_report),
            'layout_pairs': len(pairs), 'selector_pairs': 4,
            'closure': connected(p.LoadBoard(str(target_usb)))}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('screen_report', type=Path)
    parser.add_argument('destination', type=lambda path: Path(path).resolve())
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    screen = json.loads(args.screen_report.read_text())
    assert digest(source) == checkpoint['sha256'] == screen['sha256']
    base = json.loads((LAYOUT / checkpoint['drc']).read_text())
    old = p.LoadBoard(str(source))
    before = records(source.read_text())
    fixture = [r for r in screen['trials'] if not r['cap_pads_virtually_relocated_outside_window']]
    standard = fixture[0]
    ranked = sorted((r for r in fixture if r['minimum_projected_ddr_loss_route']),
                    key=lambda row: (row['minimum_projected_ddr_loss_route']['projected_ddr_loss_mm2_sum'],
                                     -row['width_mm'], row['step_mm']))
    probes = {'base': (None, None), 'shortest-020': (.20, standard['shortest_route'])}
    assert probes['shortest-020'][1]
    for width in (.20, .127):
        best = next(row for row in ranked if row['width_mm'] == width)
        probes[f'min-projection-{width}'] = (width, best['minimum_projected_ddr_loss_route']['route'])
    shifted = next(row for row in fixture if row['phase_mm'] and row['width_mm'] == .20)
    probes['shifted-grid-020'] = (.20, shifted['minimum_projected_ddr_loss_route']['route'])
    result = {'source_sha256': digest(source), 'kicad_version': p.Version(), 'replays': {}}
    returns_before = pad_return_groups(old)
    assert all(returns_before.values())
    for name, (width, geometry) in probes.items():
        dest = args.destination / name
        dest.mkdir(exist_ok=True)
        target = dest / source.name
        project_copy(source, target)
        if geometry:
            added = apply(source, target, geometry, width)
        else:
            added = set()
            shutil.copyfile(source, target)
        after = records(target.read_text())
        assert set(after) - set(before) == added
        assert all(after.get(key) == record for key, record in before.items())
        new = p.LoadBoard(str(target))
        preserved = verify_preservation(old, new)
        power = connected(new)
        returns = pad_return_groups(new)
        assert all(returns.values())
        pairs = checkpoint['verified_pairs'] + ([[SOURCE_PAD, POWER_PAD]] if power[SOURCE_PAD] else [])
        verify_pairs(new, pairs)
        report = drc(target, dest / 'drc.json')
        result['replays'][name] = {
            'sha256': digest(target), 'geometry': geometry, 'width_mm': width,
            'length_mm': sum(math.dist(a, b) for _, a, b in geometry['segments']) if geometry else 0,
            'native_signatures_equal_to_parent': signatures(report) == signatures(base),
            'new_signatures': [{'type': kind, 'severity': severity, 'items_uuid_xy': items, 'count': count}
                               for (kind, severity, items), count in
                               (signatures(report) - signatures(base)).items()],
            'drc_counts': dict(Counter(v['type'] for v in report['violations'])),
            'open_joins': len(report['unconnected_items']), 'open_nets': len(open_counts(report)),
            'open_delta': dict(open_counts(base) - open_counts(report)),
            'new_opens': dict(open_counts(report) - open_counts(base)),
            'pad_closure_to_power_witness': power, 'capacitor_gnd_returns': returns,
            'preservation': preserved, 'native_pairs': len(pairs),
            'plane_delta': reference_delta(old, new),
            'usb': usb_audit(checkpoint, dest, source, target, report, pairs),
        }
    (args.destination / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')

if __name__ == '__main__':
    main()
