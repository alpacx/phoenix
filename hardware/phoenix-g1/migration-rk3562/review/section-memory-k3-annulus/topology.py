"""Verify the sole physical pad merger, all surviving copper islands and all named pairs."""
from collections import Counter
import hashlib
from pathlib import Path
import re
import sys
import pcbnew as p
from coupons import ROOT, BASE, save
from verify import island, load, open_nets, pads, read, signatures, uid

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def members(board):
    items = {uid(t):t for t in [*board.GetTracks(),*board.GetPads()]}
    pending = set(items)
    while pending:
        first = min(pending)
        ids = island(board,items[first]) & items.keys()
        pending -= ids
        yield ids

def pad_groups(board,groups):
    ids = {uid(o) for o in board.GetPads()}
    return {frozenset(g & ids) for g in groups if g & ids}

def structure(path):
    # KiCad 10 serializes both filled zones at the same nesting depth.
    raw = path.read_text()
    raw,n = re.subn(r'^\t\t\(filled_polygon\n.*?^\t\t\)\n','',raw,flags=re.M|re.S)
    assert n==2
    raw,n = re.subn(r'(\(via\n\s*\(at 27\.412 8\.35\)\n\s*\(size )0\.\d+(\))',r'\g<1>PAD\2',raw)
    assert n==1
    return raw

base, control = load(BASE), ROOT/'control/phy-joint.kicad_pcb'
original = list(members(base))
baseparts = pad_groups(base,original)
assert len(baseparts)==899
old_items = {uid(t) for t in base.GetTracks()}
base_report = read(ROOT/'baseline-fresh.json')
sig = signatures(base_report)
manifest = read(ROOT/'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/layout-c1612-r1503.json')
pairs = manifest['verified_pairs']
adjacent = read(ROOT/'F3/audit.json')['adjacent_pairs']
assert len(pairs)==921 and len(adjacent)==8
for name in sys.argv[2:]:
    path = ROOT/name/'phy-joint.kicad_pcb'
    assert structure(control) == structure(path)
    board = load(path)
    part = pads(board)
    groups = list(members(board))
    items = {v:index for index,ids in enumerate(groups) for v in ids}
    removed = sorted(old_items-items.keys())
    assert len(removed)==17
    for g in original:
        assert len({items[i] for i in g if i in items})==1
    expected = set(baseparts)
    old_groups = [next(g for g in expected if uid(part[n]) in g) for n in ('U2.K3','L403.2')]
    expected.difference_update(old_groups)
    expected.add(old_groups[0]|old_groups[1])
    assert expected==pad_groups(board,groups) and len(expected)==898
    ground = [[f'U2.{n}','U4.69'] for n in ('G3','J3','K4')]
    for a,z in [*pairs,*adjacent,*ground,['U2.K3','L403.2']]:
        assert items[uid(part[a])] == items[uid(part[z])], (a,z)
    for pin in ('U2.F3','U2.U3'):
        assert items[uid(part[pin])] != items[uid(part['L403.2'])]
    drc = read(ROOT/name/'drc.json')
    usb = read(ROOT/(name+'-usb')/'drc.json')
    assert signatures(drc)==sig==signatures(usb)
    assert sum(sig.values())==121 and open_nets(usb)==open_nets(drc)
    diff = open_nets(base_report)
    diff.subtract(open_nets(drc))
    assert {net:n for net,n in diff.items() if n}=={'+1V1_LPDDR4':1}
    save(ROOT/name/'topology.json',dict(parent_sha256=sha(BASE),control_sha256=sha(control),
        candidate_sha256=sha(path),same_design_except_via_diameter_and_fills=True,
        surviving_parent_partitions_verified=len(original),parent_pad_groups=len(baseparts),
        candidate_pad_groups=len(expected),merged_pad_groups=[sorted(g) for g in old_groups],
        removed_in_historical_GND_reroute=removed,removed_this_resize=[],adjacent_pairs=adjacent,
        return_pairs=ground,open_pads=['U2.F3','U2.U3'],verified_pairs=len(pairs),
        closed_to_L403_2=['U2.K3'],usb_selector_pairs=4,identical_drc_signatures=sum(sig.values()),
        signatures_sha256=hashlib.sha256(repr(sorted(sig.items())).encode()).hexdigest(),
        open_joins=len(drc['unconnected_items']),open_nets=len(open_nets(drc))))
