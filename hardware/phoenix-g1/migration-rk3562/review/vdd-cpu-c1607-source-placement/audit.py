"""Audit the immutable parent, its private refill and the USB combination."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb

ROOT = Path(__file__).resolve().parent
SELECTOR = ROOT / 'hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector'
sys.path.insert(0, str(SELECTOR))
from verify_layout_delta import check_connectivity, write_combined_layout

PARENT = ROOT / 'phy-joint.kicad_pcb'
USB = ROOT / 'usb/phy-joint.kicad_pcb'
REFILL = ROOT / 'refill/phy-joint.kicad_pcb'
RAILS = ('+5V_MAIN', '+3V3_PHY', '+3V58_WIFI', 'GND')
SOURCE = 'decd2621-ad18-4a23-aa33-46a4ade955a5'

def read(name):
    return json.loads((ROOT / name).read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def signatures(report, group):
    return Counter((v['type'], v['severity'], tuple(sorted(
        (i['uuid'], i['pos']['x'], i['pos']['y']) for i in v['items'])))
        for v in report[group])

def open_nets(report):
    return Counter(v['items'][0]['description'].split('[', 1)[1].split(']', 1)[0]
                   for v in report['unconnected_items'])


def pad(board, reference):
    part, number = reference.split('.')
    return board.FindFootprintByReference(part).FindPadByNumber(number)

def continuity(board, pairs):
    groups = {}
    for first, second in pairs:
        if first not in groups:
            groups[first] = {q.m_Uuid.AsString() for q in
                             board.GetConnectivity().GetConnectedItems(pad(board, first))}
        assert pad(board, second).m_Uuid.AsString() in groups[first], (first, second)

def plane_hash(board, layer):
    def ring(chain):
        return [tuple(chain.CPoint(i)) for i in range(chain.PointCount())]

    polygons = []
    for zone in board.Zones():
        if zone.GetNetname() != 'GND' or not zone.HasFilledPolysForLayer(layer):
            continue
        poly = zone.GetFilledPolysList(layer)
        polygons.extend((ring(poly.COutline(i)), [ring(poly.CHole(i, j))
                         for j in range(poly.HoleCount(i))]) for i in range(poly.OutlineCount()))
    assert polygons
    return hashlib.sha256(json.dumps(polygons).encode()).hexdigest()

def rail_partitions(board):
    partitions = {}
    for net in RAILS:
        pads = {q.m_Uuid.AsString(): q for f in board.GetFootprints() for q in f.Pads()
                if q.GetNetname() == net}
        pending = set(pads)
        groups = []
        while pending:
            first = min(pending)
            connected = {q.m_Uuid.AsString() for q in
                         board.GetConnectivity().GetConnectedItems(pads[first])}
            group = sorted((connected | {first}) & pending)
            groups.append(group)
            pending.difference_update(group)
        partitions[net] = groups
    return partitions

def main():
    manifest = read('manifest.json')
    adopted = read('adopted-verification.json')
    pairs = manifest['verified_pairs']
    assert len(pairs) == 921 and pairs[-4:] == adopted['new_pad_pair_checks']
    assert digest(PARENT) == manifest['sha256']
    if sys.argv[1:] == ['--combine']:
        assert digest(ROOT/'usb-common.kicad_pcb') == '02a1533baeddff4eacdbcbc8b6e6ea209aa1dd280f7ff08d73bccf7d0e228c8d'
        assert digest(ROOT/'usb-selector.kicad_pcb') == '3b39cf42dd30dd5c18a20fcce554d182d98656b10774aeb05a910601d339f05f'
        write_combined_layout(ROOT/'usb-common.kicad_pcb', PARENT, ROOT/'usb-selector.kicad_pcb', USB)
        return
    baseline = read('adopted-drc.json')
    result = {}
    parent_rails = None
    parent_report = read('parent-drc.json')
    parent_opens = signatures(parent_report, 'unconnected_items')
    assert len(open_nets(parent_report)) == 189
    for name, path, report_name in (
            ('parent', PARENT, 'parent-drc.json'),
            ('parent_refill', REFILL, 'refill/drc.json'),
            ('parent_usb', USB, 'usb/drc.json')):
        board = pcb.LoadBoard(str(path))
        board.BuildConnectivity()
        report = read(report_name)
        assert len(report['unconnected_items']) == 287
        drc = signatures(report, 'violations')
        assert drc == signatures(baseline, 'violations') and drc.total() == 121
        openings = signatures(report, 'unconnected_items')
        if name == 'parent_refill':
            assert digest(path) == digest(PARENT)
            assert open_nets(report) == open_nets(parent_report)
        if name == 'parent_usb':
            check_connectivity(board, pairs)
        else:
            continuity(board, pairs)
        rails = rail_partitions(board)
        if name == 'parent':
            parent_rails = rails
        elif name == 'parent_refill':
            assert rails == parent_rails
        ground = pad(board,'C1607.2')
        connected = {q.m_Uuid.AsString() for q in board.GetConnectivity().GetConnectedItems(ground)}
        assert any(isinstance(v, pcb.PCB_VIA) and v.GetNetname() == 'GND' and
                   v.m_Uuid.AsString() in connected for v in board.GetTracks())
        supply = pad(board,'C1607.1')
        source = pad(board,'L1001.2')
        supply_group = {q.m_Uuid.AsString() for q in board.GetConnectivity().GetConnectedItems(supply)}
        assert source.m_Uuid.AsString() not in supply_group
        source_group = {q.m_Uuid.AsString() for q in board.GetConnectivity().GetConnectedItems(source)}
        assert SOURCE in source_group
        result[name] = dict(sha256=digest(path), open=287, drc_uuid_xy=121,
                            pairs=917, adopted_pairs=4, usb_pairs=4 if name=='parent_usb' else 0,
                            open_nets=len(open_nets(report)),
                            open_net_counts_equal_to_parent=open_nets(report) == open_nets(parent_report),
                            open_uuid_xy_removed=(parent_opens - openings).total(),
                            open_uuid_xy_added=(openings - parent_opens).total(),
                            c1607_ground_has_via=True, c1607_to_l1001=False,
                            source_via_to_l1001=True,
                            rail_pad_groups={net: len(groups) for net, groups in rails.items()},
                            rail_partitions_equal_to_parent=rails == parent_rails,
                            ground_planes={board.GetLayerName(layer): plane_hash(board,layer)
                                           for layer in (pcb.In1_Cu,pcb.In4_Cu)})
    assert result['parent']['ground_planes'] == result['parent_refill']['ground_planes']
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
