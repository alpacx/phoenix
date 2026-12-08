"""Replay the private MEM-U2-D8-IN2-FEED coupons with KiCad Python 10.0.7."""
import argparse
from collections import Counter
import hashlib
import json
from math import hypot
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import NAMESPACE_URL, uuid5

import pcbnew as pcb

PARENT_SHA = '8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255'
REAR = 'e4d84052-e7be-4619-b501-c8a9ac492e17'
LAYERS = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu)
CASES = {
    'diretta': ((30.79, 4.13), None),
    'deviazione-nominale': ((30.79, 4.13), 30.25),
    'deviazione-ripresa': ((30.79, 4.13), 30.27),
    'foro-traslato': ((30.86, 4.14), 30.27),
    'foro-verso-pad': ((30.95, 4.10), 30.27),
    'sola-deviazione': (None, 30.27),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def point(x, y):
    return pcb.VECTOR2I(round(x * 1e6), round(y * 1e6))


def assign_id(item, key):
    item.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL, 'phoenix/MEM-U2-D8-IN2-FEED/' + key))))


def uid(item):
    return item.m_Uuid.AsString()


def segment(board, net, layer, width, start, end, key):
    track = pcb.PCB_TRACK(board)
    track.SetLayer(layer)
    track.SetWidth(pcb.FromMM(width))
    track.SetStart(point(*start))
    track.SetEnd(point(*end))
    track.SetNet(net)
    assign_id(track, key)
    board.Add(track)


def pose(board, site, west):
    if site:
        rail = board.FindNet('+1V1_LPDDR4')
        segment(board, rail, pcb.F_Cu, .20, (31.2, 4.125), site, 'front')
        segment(board, rail, pcb.In2_Cu, .20, site, (30.3, site[1]), 'inner')
        via = pcb.PCB_VIA(board)
        via.SetViaType(pcb.VIATYPE_THROUGH)
        via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
        via.SetPosition(point(*site))
        via.SetWidth(pcb.FromMM(.45))
        via.SetDrill(pcb.FromMM(.20))
        via.SetNet(rail)
        assign_id(via, 'via')
        board.Add(via)
    if west:
        old = next(track for track in board.GetTracks() if uid(track) == REAR)
        assert tuple(old.GetStart()) == (30480000, 5000000)
        assert tuple(old.GetEnd()) == (30480000, 3500000)
        old.SetEnd(point(30.48, 4.85))
        points = [(30.48, 4.85), (west, 4.45), (west, 3.98),
                  (30.48, 3.70), (30.48, 3.50)]
        for index, (start, end) in enumerate(zip(points, points[1:])):
            segment(board, old.GetNet(), pcb.B_Cu, .50, start, end, f'back-{index}')
    board.BuildConnectivity()
    pcb.ZONE_FILLER(board).Fill(board.Zones())


def poly(item, layer):
    shape = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, layer, 0, 500, pcb.ERROR_INSIDE)
    return shape


def local_copper(board):
    box = pcb.BOX2I(point(29.3, 2.95), point(2.7, 2.65))
    items = [(f'{fp.GetReference()}.{pad.GetNumber()}', pad)
             for fp in board.GetFootprints() for pad in fp.Pads()]
    items += [(uid(track), track) for track in board.GetTracks()]
    return [(board.GetLayerName(layer), label, item.GetNetname(), poly(item, layer))
            for label, item in items if box.Intersects(item.GetBoundingBox())
            for layer in LAYERS if item.IsOnLayer(layer)]


def screen(board):
    # Optimistic bound. Permit the annulus to overlap D8, require only the drill
    # to clear the land, and ignore the sole mobile B.Cu segment and all fills.
    # A 0.225 mm annulus plus 0.20 mm antipad clearance bounds the center.
    obstacles = []
    for layer, label, net, shape in local_copper(board):
        if not shape.OutlineCount() or label == REAR:
            continue
        if net == '+1V1_LPDDR4' and label != 'U2.D8':
            continue
        if label == 'U2.D8':
            exclusion = 100000
        elif net.startswith('LPDDR4_'):
            exclusion = 301200
        elif label.startswith('U2.'):
            exclusion = 325000
        else:
            exclusion = 425000
        obstacles.append((layer, label, shape, exclusion))
    ranked = []
    for x in range(30225, 31056, 5):
        for y in range(3875, 4676, 5):
            center = point(x / 1000, y / 1000)
            score, layer, label = min((shape.Distance(center) - radius, layer, label)
                                      for layer, label, shape, radius in obstacles)
            ranked.append((score, x, y, layer, label))
    best = max(ranked)
    return {
        'step_um': 5,
        'sites': len(ranked),
        'nonnegative': sum(entry[0] >= 0 for entry in ranked),
        'best_margin_nm_xy_um_layer_object': best,
        'continuous_upper_bound_nm': round(best[0] + hypot(2500, 2500) + 1),
    }


def connected(board, first, second):
    def pad(key):
        ref, pin = key.split('.')
        return board.FindFootprintByReference(ref).FindPadByNumber(pin)

    return uid(pad(second)) in {uid(item) for item in
                                board.GetConnectivity().GetConnectedItems(pad(first))}


def signatures(report):
    return Counter((entry['type'], entry['severity'], tuple(sorted(
        (item['uuid'], item['pos']['x'], item['pos']['y']) for item in entry['items'])))
                   for entry in report['violations'])


def drc(cli, board):
    report = board.with_name('drc.json')
    subprocess.run([cli, 'pcb', 'drc', '--format', 'json', '-o', str(report), str(board)],
                   check=True)
    return json.loads(report.read_text())


def plane_changes(before, after):
    changes = {}
    ground = {uid(zone): zone for zone in before.Zones() if zone.GetNetname() == 'GND'}
    for zone in after.Zones():
        if uid(zone) not in ground:
            continue
        for layer in (pcb.In1_Cu, pcb.In4_Cu):
            if zone.HasFilledPolysForLayer(layer):
                prior = ground[uid(zone)].GetFilledPolysList(layer)
                current = zone.GetFilledPolysList(layer)
                diff = pcb.SHAPE_POLY_SET()
                diff.BooleanXor(prior, current)
                changes[before.GetLayerName(layer)] = {
                    'xor_mm2': diff.Area() / 1e12,
                    'outlines_before_after': [prior.OutlineCount(), current.OutlineCount()],
                }
    return changes


def clearances(board, site):
    if not site:
        return {}
    center = point(*site)
    copper = local_copper(board)
    result = {}
    for layer in LAYERS:
        name = board.GetLayerName(layer)
        entries = [(shape.Distance(center), label, net)
                   for lay, label, net, shape in copper
                   if lay == name and net != '+1V1_LPDDR4' and shape.OutlineCount()]
        if entries:
            distance, label, net = min(entries)
            result[name] = [distance - 225000, distance - 100000, label, net]
        else:
            result[name] = None
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('experiments', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--cli', default='kicad-cli')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    layout = args.experiments / 'phy-power-parallel'
    selector = args.experiments / 'usb-current-selector'
    sys.path.insert(0, str(selector))
    from verify_layout_delta import check_connectivity, records, write_combined_layout
    from check_changed_via_returns import compare

    manifest = json.loads((layout / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = layout / manifest['board']
    assert digest(source) == manifest['sha256'] == PARENT_SHA
    source_board = pcb.LoadBoard(str(source))
    source_records = records(source.read_text())
    original = json.loads((layout / 'layout-pmic-image-c468.json').read_text())
    selector_manifest = json.loads((selector / 'verification.json').read_text())
    assert digest(layout / original['board']) == original['sha256'] == selector_manifest['parent']
    assert digest(selector / 'phy-joint.kicad_pcb') == selector_manifest['pcb_sha256']
    baseline_usb = json.loads((layout / manifest['usb']).read_text())

    def stage(name):
        directory = args.output / name
        directory.mkdir(exist_ok=True)
        for suffix in ('kicad_pro', 'kicad_dru'):
            shutil.copyfile(source.with_suffix('.' + suffix), directory / f'phy-joint.{suffix}')
        libraries = source.with_name('fp-lib-table').read_text()
        (directory / 'fp-lib-table').write_text(libraries.replace('${KIPRJMOD}', str(source.parent)))
        return directory / source.name

    baseline_path = stage('padre')
    shutil.copyfile(source, baseline_path)
    baseline = drc(args.cli, baseline_path)
    base_sig = signatures(baseline)
    published = json.loads((layout / manifest['drc']).read_text())
    assert base_sig == signatures(published)
    assert sum(base_sig.values()) == 121
    assert len(baseline['unconnected_items']) == 289
    result = {'parent_git': '3ac8008721cec0ce97996572baec3be3c37cfa69',
              'parent_pcb_sha256': PARENT_SHA, 'kicad': pcb.Version(),
              'screen': screen(source_board), 'trials': {}}
    for name, (site, west) in CASES.items():
        path = stage(name)
        shutil.copyfile(source, path)
        board = pcb.LoadBoard(str(path))
        pose(board, site, west)
        pcb.SaveBoard(str(path), board)
        saved = pcb.LoadBoard(str(path))
        saved.BuildConnectivity()
        report = drc(args.cli, path)
        current_sig = signatures(report)
        current_records = records(path.read_text())
        edited = sorted(key for key in source_records if current_records.get(key) != source_records[key])
        assert edited == ([REAR] if west else [])
        combined = path.with_name('usb.kicad_pcb')
        shutil.copyfile(path.with_suffix('.kicad_pro'), combined.with_suffix('.kicad_pro'))
        shutil.copyfile(path.with_suffix('.kicad_dru'), combined.with_suffix('.kicad_dru'))
        moved = write_combined_layout(layout / original['board'], path,
                                     selector / 'phy-joint.kicad_pcb', combined)
        assert moved == baseline_usb['changed_footprint_poses']
        usb = pcb.LoadBoard(str(combined))
        check_connectivity(usb, manifest['verified_pairs'])
        result['trials'][name] = {
            'via_center_mm': site, 'rear_offset_x_mm': west, 'pcb_sha256': digest(path),
            'edited_records': edited, 'added_records': sorted(current_records.keys() - source_records.keys()),
            'opening_count': len(report['unconnected_items']),
            'drc_preserved_uuid_xy': sum((base_sig & current_sig).values()),
            'drc_new': [{key: entry[key] for key in ('type', 'description', 'items')}
                        for entry in report['violations'] if signatures({'violations': [entry]}) - base_sig],
            'D8_L403_2': connected(saved, 'U2.D8', 'L403.2'),
            'F8_L403_2': connected(saved, 'U2.F8', 'L403.2'),
            'C2306_1_C2307_1': connected(saved, 'C2306.1', 'C2307.1'),
            'rail_pad_groups_disjoint': not connected(saved, 'U2.D8', 'C2307.1'),
            'nearest_fixed_copper_margin_nm_annulus_drill_object_net': clearances(saved, site),
            'ground_plane_changes': plane_changes(source_board, saved),
            'local_ground_reference_samples': compare(source_board, saved) if site else {},
            'previous_layout_pairs_with_usb': len(manifest['verified_pairs']),
            'usb_pairs': 4,
        }
    (args.output / 'evidence.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
