"""Refill selected U2.T4 probes and verify DRC, original groups, USB and DDR reference."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as p

from screen import LAYOUT, NET, REFERENCE_PLANES, RAIL, TARGETS, VIA_DRILL_MM, VIA_RADIUS, WINDOW
from pcb_preservation import verify_preservation
from rebuild_eth_rxd2_local import CLI, digest, identifier, open_counts, verify_pairs
from rebuild_eth_rxd2_strap import polygon
from route_batch13_pmic_1v8d import loss, net_plane
from route_open_join import find_item, island

SELECTOR = LAYOUT.parent / 'usb-current-selector'
sys.path.insert(0, str(SELECTOR))
from verify_layout_delta import records

def vec(xy):
    return p.VECTOR2I(*(p.FromMM(v) for v in xy))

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

def build_probe(source, target, geometry, width):
    board = p.LoadBoard(str(source))
    code = board.GetNetcodeFromNetname(NET)
    ids = set()
    for i, (side, a, b) in enumerate(geometry['segments']):
        assert side in ('F.Cu', 'B.Cu')
        assert inside(a, width / 2) and inside(b, width / 2)
        segment = p.PCB_TRACK(board)
        segment.SetLayer(board.GetLayerID(side))
        segment.SetStart(vec(a))
        segment.SetEnd(vec(b))
        segment.SetWidth(p.FromMM(width))
        segment.SetNetCode(code)
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix-u2-west-1v8-segment-{i}-{side}-{a}-{b}-{width}'))
        segment.SetUuid(p.KIID(key))
        ids.add(key)
        board.Add(segment)
    for xy in geometry['vias_mm']:
        assert inside(xy, VIA_RADIUS)
        via = p.PCB_VIA(board)
        via.SetPosition(vec(xy))
        via.SetViaType(p.VIATYPE_THROUGH)
        via.SetLayerPair(p.F_Cu, p.B_Cu)
        via.SetWidth(p.FromMM(2 * VIA_RADIUS))
        via.SetDrill(p.FromMM(VIA_DRILL_MM))
        via.SetNetCode(code)
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix-u2-west-1v8-via-{xy}'))
        via.SetUuid(p.KIID(key))
        ids.add(key)
        board.Add(via)
    p.ZONE_FILLER(board).Fill(board.Zones())
    p.SaveBoard(str(target), board)
    return ids

def reference_delta(old, new):
    result = {}
    footprints = [*old.GetFootprints()]
    pads = [pad for fp in footprints for pad in fp.Pads()]
    for layer, side in zip(REFERENCE_PLANES, (p.F_Cu, p.B_Cu)):
        before, after = net_plane(old, layer), net_plane(new, layer)
        lost = p.SHAPE_POLY_SET(before)
        lost.BooleanSubtract(after)
        affected = []
        for obj in [*old.GetTracks(), *pads]:
            net = obj.GetNetname()
            if isinstance(obj, p.PCB_VIA) or not obj.IsOnLayer(side):
                continue
            if not (net.startswith('LPDDR4_') or net in {NET, '+1V1_LPDDR4'}):
                continue
            if isinstance(obj, p.PAD) and not obj.FlashLayer(side):
                continue
            if not obj.GetBoundingBox().Intersects(lost.BBox()):
                continue
            projection = polygon(obj, side, p.ERROR_INSIDE)
            projection.BooleanIntersection(lost)
            if projection.Area():
                number = obj.GetNumber() if isinstance(obj, p.PAD) else None
                label = f'{obj.GetParentFootprint().GetReference()}.{number}' if number else None
                affected.append({'uuid': identifier(obj), 'pad': label, 'net': net,
                                 'projected_ground_loss_mm2': projection.Area() / 1e12})
        result[old.GetLayerName(layer)] = {'ground_lost_mm2': lost.Area() / 1e12,
                                          'ground_gained_mm2': loss(after, before),
                                          'preexisting_ddr_and_rail_projection_losses':
                                              sorted(affected, key=lambda row: row['uuid'])}
    return result

def closure(board):
    board.BuildConnectivity()
    connected = {identifier(t) for t in island(board, find_item(board, RAIL))}
    return {ref: identifier(find_item(board, ref)) in connected for ref in TARGETS}

def usb_audit(checkpoint, directory, source, native, native_report):
    combined = directory / 'usb'
    combined.mkdir(exist_ok=True)
    parent_usb = SELECTOR / source.name
    target_usb = combined / source.name
    project_copy(parent_usb, target_usb)
    temp_checkpoint = directory / 'checkpoint.json'
    temp_checkpoint.write_text(json.dumps({
        'board': str(native), 'sha256': digest(native), 'verified_pairs': checkpoint['verified_pairs'],
    }))
    script = SELECTOR / 'verify_layout_delta.py'
    for step in ('write', 'check'):
        subprocess.run([sys.executable, '-B', str(script), str(temp_checkpoint),
                        f'--{step}-temporary-board', str(target_usb)], check=True, capture_output=True)
    report = drc(target_usb, combined / 'drc.json')
    return {'sha256': digest(target_usb),
            'signatures_equal_to_native': signatures(report) == signatures(native_report),
            'open_counts_equal_to_native': open_counts(report) == open_counts(native_report),
            'layout_pairs': len(checkpoint['verified_pairs']), 'selector_pairs': 4,
            'closure': closure(p.LoadBoard(str(target_usb)))}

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
    trials = screen['trials']
    standard = next(row for row in trials if row['step_mm'] == .025 and row['width_mm'] == .25)
    minimum = min((row['targets']['U2.T4']['minimum_projected_overlap_route']
                   for row in trials if row['targets']['U2.T4']['minimum_projected_overlap_route']),
                  key=lambda probe: sum(probe['projected_plane_overlap_mm2']))
    result = {'source_sha256': digest(source), 'kicad_version': p.Version(), 'replays': {}}
    probes = {
        'base': (None, None),
        't4-standard': (.25, standard['targets']['U2.T4']['ordinary_path']),
        't4-minimum-projected': (.127, minimum['path']),
    }
    for name, (width, geometry) in probes.items():
        dest = args.destination / name
        dest.mkdir(exist_ok=True)
        target = dest / source.name
        project_copy(source, target)
        if geometry:
            added = build_probe(source, target, geometry, width)
        else:
            added = set()
            shutil.copyfile(source, target)
        after = records(target.read_text())
        assert set(after) - set(before) == added
        assert all(after.get(key) == record for key, record in before.items())
        new = p.LoadBoard(str(target))
        preserved = verify_preservation(old, new)
        verify_pairs(new, checkpoint['verified_pairs'])
        report = drc(target, dest / 'drc.json')
        result['replays'][name] = {
            'sha256': digest(target), 'geometry': geometry, 'width_mm': width,
            'native_signatures_equal_to_parent': signatures(report) == signatures(base),
            'drc_counts': dict(Counter(v['type'] for v in report['violations'])),
            'open_joins': len(report['unconnected_items']),
            'open_nets': len(open_counts(report)),
            'open_delta': dict(open_counts(base) - open_counts(report)),
            'new_opens': dict(open_counts(report) - open_counts(base)),
            'pad_closure_to_rail': closure(new), 'preservation': preserved,
            'native_inherited_pairs': len(checkpoint['verified_pairs']),
            'plane_delta': reference_delta(old, new),
            'usb': usb_audit(checkpoint, dest, source, target, report),
        }
    (args.destination / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')

if __name__ == '__main__':
    main()
