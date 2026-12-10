"""Audit the immutable parent and the refilled, reloaded USB-selector copy."""
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
import sys

import pcbnew

root = Path(sys.argv[1])
layout = root / 'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel'
selector = layout.parent / 'usb-current-selector'
sys.path.insert(0, str(selector))
from verify_layout_delta import check_connectivity

def read(path):
    return json.loads(path.read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def signatures(report, group):
    return Counter(
        (row['type'],row['severity'],tuple(sorted(
            (o['uuid'],o['pos']['x'],o['pos']['y']) for o in row['items'])))
        for row in report[group]
    )

manifest = read(layout / 'layout-c1612-r1503.json')
board_path = layout / manifest['board']
assert digest(board_path) == manifest['sha256']
published = read(layout / manifest['drc'])
fresh = read(root / 'baseline-fresh.json')
usb = read(root / 'usb/drc.json')
refilled = read(root / 'refill/drc.json')
drc = signatures(published,'violations')
assert len(drc) == 121 and drc == signatures(fresh,'violations') == signatures(usb,'violations') == signatures(refilled,'violations')
open_delta = signatures(fresh,'unconnected_items') - signatures(published,'unconnected_items')
def open_by_net(report):
    return Counter(re.search(r'\[([^]]+)\]',row['items'][0]['description']).group(1)
                   for row in report['unconnected_items'])

assert len(fresh['unconnected_items']) == len(usb['unconnected_items']) == 287
assert open_by_net(published) == open_by_net(fresh) == open_by_net(usb) == open_by_net(refilled)
assert len(open_by_net(fresh)) == 189

def load(path):
    board = pcbnew.LoadBoard(str(path))
    board.BuildConnectivity()
    return board

parent = load(board_path)
combined = load(root / 'usb/phy-joint.kicad_pcb')
def pad(board, name):
    ref, number = name.split('.')
    return board.FindFootprintByReference(ref).FindPadByNumber(number)

def verify(board, pairs):
    cache = {}
    for first, second in pairs:
        if first not in cache:
            cache[first] = {obj.m_Uuid.AsString() for obj in board.GetConnectivity().GetConnectedItems(pad(board,first))}
        assert pad(board,second).m_Uuid.AsString() in cache[first], (first,second)

added = read(layout / manifest['verification'])['new_pad_pair_checks']
pairs = [pair for pair in manifest['verified_pairs'] if pair not in added]
assert all(pair in manifest['verified_pairs'] for pair in added)
assert len(pairs) == 917 and len(added) == 4
retained = [('U1.1M4','U1.1K3'),('C1638.2','U4.69')]
verify(parent, pairs + added + retained)
verify(load(root / 'refill/phy-joint.kicad_pcb'), pairs + added + retained)
check_connectivity(combined, pairs)
verify(combined, added + retained)
assert digest(board_path) == manifest['sha256']
assert sum(drc.values()) == 121
print(json.dumps({
    'parent_sha256':manifest['sha256'],
    'usb_refilled_copy_sha256':digest(root / 'usb/phy-joint.kicad_pcb'),
    'parent_and_usb_open_joins':287,
    'parent_and_usb_open_nets':189,
    'identical_drc_signatures_by_uuid_xy':121,
    'parent_open_signatures_changed':sum(open_delta.values()),
    'historical_pad_pairs':len(pairs),
    'c1612_r1503_pad_pairs':len(added),
    'usb_selector_checks':4,
    'retained_local_pairs':retained,
},indent=2))
