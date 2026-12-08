"""Replay the private MEM-U2-U8-R8-RET-FCU coupons with KiCad Python 10.0.7."""
import argparse
from collections import Counter
import hashlib
import json
import re
from math import hypot
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import NAMESPACE_URL, uuid5

import pcbnew as pcb

PARENT_SHA = '8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255'
GROUND = 'a94f4d0f-9e8d-4886-b32c-e1a5a05f3eac'
WEST = [(31.2,12.53),(31.14,12.46),(31.0,12.33),(30.75,12.21),(30.75,11.02),(30.85,11.075)]
CASES = {
    'ovest-ritorno-originale': (WEST, None),
    'ovest-ritorno-sud': (WEST, [(30.96,12.24),(30.58,12.31),(29.98,11.90)]),
    'ovest-ritorno-nord': (WEST, [(31.51,11.61),(31.49,10.88),(30.90,10.88),(30.18,11.24)]),
    'ovest-isolamento-diagnostico': (WEST, []),
    'est-ritorno-originale': ([(31.2,12.53),(31.48,12.39),(31.53,11.82),(31.2,11.275)], None),
    'sudovest-via-fissa': ([(31.2,12.53),(30.97,12.40),(30.48,12.34),(29.60,12.22),(29.51,11.82),(29.51,11.01),(29.62,10.81)], None),
    'ripristino': ([], None),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def point(x, y):
    return pcb.VECTOR2I(round(x * 1e6), round(y * 1e6))


def assign_id(item, key):
    item.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL, 'phoenix/MEM-U2-U8-R8-RET-FCU/' + key))))


def uid(item):
    return item.m_Uuid.AsString()


def segment(board, net, layer, width, start, end, key):
    radius = width / 2
    assert all(29.40 + radius - 1e-9 <= x <= 31.95 - radius + 1e-9
               and 10.70 + radius - 1e-9 <= y <= 12.65 - radius + 1e-9
               for x, y in (start, end))
    track = pcb.PCB_TRACK(board)
    track.SetLayer(layer)
    track.SetWidth(pcb.FromMM(width))
    track.SetStart(point(*start))
    track.SetEnd(point(*end))
    track.SetNet(net)
    assign_id(track, key)
    board.Add(track)


def pose(board, rail_points, ground_points):
    def chain(net, width, points, key):
        for index, (start, end) in enumerate(zip(points, points[1:])):
            segment(board, net, pcb.F_Cu, width, start, end, f'{key}-{index}')

    chain(board.FindNet('+1V1_LPDDR4'), .20, rail_points, 'rail')
    if ground_points is not None:
        old = next(track for track in board.GetTracks() if uid(track) == GROUND)
        net = old.GetNet()
        assert tuple(old.GetStart()) == (31095000, 11825000)
        assert tuple(old.GetEnd()) == (29820000, 11450000)
        assert old.GetWidth() == 300000
        board.Remove(old)
        if ground_points:
            chain(net, .30, [(31.095,11.825), *ground_points, (29.82,11.45)], 'ground')
    board.BuildConnectivity()
    pcb.ZONE_FILLER(board).Fill(board.Zones())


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
    def openings(report):
        return dict(sorted(Counter(
            re.search(r'\[([^]]+)\]', entry['items'][0]['description']).group(1)
            for entry in report['unconnected_items']).items()))

    baseline_open = openings(baseline)
    assert len(baseline_open) == 189
    result = {'parent_git': '0edf28ce66ba51f1edb5830e1b743b03b7f81de5',
              'parent_pcb_sha256': PARENT_SHA, 'kicad': pcb.Version(),
              'baseline_openings': 289, 'baseline_open_nets': 189, 'trials': {}}
    for name, (rail_points, ground_points) in CASES.items():
        path = stage(name)
        shutil.copyfile(source, path)
        board = pcb.LoadBoard(str(path))
        pose(board, rail_points, ground_points)
        pcb.SaveBoard(str(path), board)
        saved = pcb.LoadBoard(str(path))
        saved.BuildConnectivity()
        report = drc(args.cli, path)
        current_sig = signatures(report)
        current_records = records(path.read_text())
        edited = sorted(key for key in source_records if current_records.get(key) != source_records[key])
        assert edited == ([GROUND] if ground_points is not None else [])
        combined = path.with_name('usb.kicad_pcb')
        shutil.copyfile(path.with_suffix('.kicad_pro'), combined.with_suffix('.kicad_pro'))
        shutil.copyfile(path.with_suffix('.kicad_dru'), combined.with_suffix('.kicad_dru'))
        moved = write_combined_layout(layout / original['board'], path,
                                     selector / 'phy-joint.kicad_pcb', combined)
        assert moved == baseline_usb['changed_footprint_poses']
        usb = pcb.LoadBoard(str(combined))
        try:
            check_connectivity(usb, manifest['verified_pairs'])
            usb_failure = None
        except AssertionError as error:
            usb_failure = error.args

        rail_length = sum(hypot(a[0] - b[0], a[1] - b[1])
                          for a, b in zip(rail_points, rail_points[1:]))
        open_nets = openings(report)
        opening_delta = {net: open_nets.get(net, 0) - baseline_open.get(net, 0)
                         for net in sorted(open_nets.keys() | baseline_open.keys())
                         if open_nets.get(net, 0) != baseline_open.get(net, 0)}
        result['trials'][name] = {
            'rail_points_mm': rail_points, 'ground_intermediate_points_mm': ground_points, 'pcb_sha256': digest(path),
            'edited_records': edited, 'added_records': sorted(current_records.keys() - source_records.keys()),
            'opening_count': len(report['unconnected_items']),
            'open_nets': len(open_nets),
            'opening_delta_by_net': opening_delta,
            'drc_preserved_uuid_xy': sum((base_sig & current_sig).values()),
            'drc_new': [{key: entry[key] for key in ('type', 'description', 'items')}
                        for entry in report['violations'] if signatures({'violations': [entry]}) - base_sig],
            'U8_L403_2': connected(saved, 'U2.U8', 'L403.2'),
            'R8_L403_2': connected(saved, 'U2.R8', 'L403.2'),
            'T8_U4_69': connected(saved, 'U2.T8', 'U4.69'),
            'ground_plane_changes': plane_changes(source_board, saved),
            'rail_length_mm': rail_length,
            'rail_width_mm': .20 if rail_points else None,
            'rail_section_mm2_at_35um': .20 * .035 if rail_points else None,
            'rail_resistance_mohm_at_35um_20C': 0.01724 * rail_length / (.20 * .035) if rail_points else None,
            'previous_layout_pairs_with_usb': len(manifest['verified_pairs']) if not usb_failure else None,
            'usb_pairs': 4 if not usb_failure else None,
            'usb_or_layout_connectivity_failure': usb_failure,
        }
    restored = result['trials']['ripristino']
    assert restored['R8_L403_2'] and restored['T8_U4_69'] and not restored['U8_L403_2']
    assert restored['opening_count'] == 289 and restored['drc_preserved_uuid_xy'] == 121
    assert not restored['drc_new'] and not restored['usb_or_layout_connectivity_failure']
    assert restored['pcb_sha256'] == PARENT_SHA
    assert not restored['opening_delta_by_net']
    assert not restored['edited_records'] and not restored['added_records']
    assert all(plane['xor_mm2'] == 0 for plane in restored['ground_plane_changes'].values())
    (args.output / 'evidence.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
