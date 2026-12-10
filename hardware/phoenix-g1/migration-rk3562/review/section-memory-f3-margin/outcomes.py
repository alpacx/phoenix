"""Compare all A/B variants, including electrically rejected negative controls."""
import argparse
import json
from hashlib import sha256
import re
import sys

from coupons import BASE, ROOT, save
from verify import island, load, open_nets, pads, read, signatures, uid

base = read(ROOT / 'baseline-fresh.json')
old = load(BASE)
manifest=read(ROOT/'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/layout-c1612-r1503.json')
oldpads = {uid(o): o for o in old.GetPads()}
names = {i: o.GetParentFootprint().GetReference() + '.' + o.GetNumber() for (i, o) in oldpads.items()}
partitions = []
pending = set(oldpads)
while pending:
    first = min(pending)
    group = island(old, oldpads[first]) & pending
    pending -= group
    partitions.append(group)
# Native serialization of the parent after refill serves as the structural
# control. Ignore routing records and the mutable filled-polygon payload only.
def fixed(path):
    # KiCad top-level nodes have one tab of indentation. Interior rows have two or more.
    blocks = re.split('(?=^\\t\\([^\\s()]+[\\s)])', path.read_text(), flags=re.M)
    return [s.rstrip().removesuffix('\n)').rstrip() for s in blocks[1:] if not s.startswith(('\t(segment','\t(via','\t(arc','\t(zone'))]
control = fixed(ROOT / 'refill/phy-joint.kicad_pcb')
def zone_spec(board):
    return sorted((uid(z),z.GetNetname(),z.GetLayerSet().FmtHex(),z.Outline().Format(),
                   z.GetLocalClearance(),z.GetMinThickness(),z.GetIsRuleArea()) for z in board.Zones())
def drc_rows(report):
    rows = []
    previous = signatures(base).copy()
    for r in report['violations']:
        signature = next(iter(signatures({'violations': [r]})))
        if previous[signature]:
            previous[signature] -= 1
        else:
            rows.append(dict(type=r['type'], description=r['description'], items=r['items']))
    return sorted(rows, key=lambda a: json.dumps(a, sort_keys=True))
def checks(board,pairs,usb=False):
    pp = pads(board)
    cache = {}
    bad = []
    for l,r in pairs:
        if usb:
            (l, r) = ('R1104.1' if k == 'U14.2' else k for k in (l, r))
        if l not in cache:
            cache[l] = island(board, pp[l])
        if uid(pp[r]) not in cache[l]:
            bad.append([l, r])
    return bad
def partition_failures(board):
    pp = {uid(q): q for q in board.GetPads()}
    assert pp.keys() == oldpads.keys()
    split = []
    for group in partitions:
        todo = set(group)
        parts = []
        while todo:
            first = min(todo)
            ids = island(board, pp[first]) & todo
            todo -= ids
            parts.append(sorted((names[i] for i in ids)))
        if len(parts)>1:
            parts.sort(key=lambda arr: (len(arr), arr))
            split.append(dict(smaller=parts[:-1],largest_size=len(parts[-1]),
                              largest_anchor=parts[-1][0],parent_size=len(group)))
    return split
usb4 = [('U14.2', 'R1104.2'), ('U14.2', 'R1105.2'), ('U6.26', 'R1104.1'), ('U14.3', 'R1105.1')]
out = {}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('work')
parser.add_argument('cases', nargs='+')
parser.add_argument('--output', default='outcomes.json')
args = parser.parse_args()
for name in args.cases:
    path = ROOT / name / 'phy-joint.kicad_pcb'
    data = read(ROOT / name / 'drc.json')
    board = load(path)
    assert fixed(path) == control, name
    assert zone_spec(board) == zone_spec(old)
    usb_path = ROOT / (name + '-usb') / 'phy-joint.kicad_pcb'
    usb = load(usb_path)
    usb_drc = read(usb_path.with_name('drc.json'))
    assert open_nets(usb_drc) == open_nets(data)
    assert signatures(usb_drc) == signatures(data)
    bad = checks(board, manifest['verified_pairs'])
    assert checks(usb, manifest['verified_pairs'], True) == bad
    assert not checks(usb, usb4)
    parts = pads(board)
    rail = island(board, parts['L403.2'])
    targets = [n for n in ('U2.F3', 'U2.K3', 'U2.U3') if uid(parts[n]) in rail]
    assert not checks(usb, [(n, 'L403.2') for n in targets])
    lost = sorted((signatures(base) - signatures(data)).elements())
    out[name]=dict(sha256=sha256(path.read_bytes()).hexdigest(),
        open=len(data['unconnected_items']),nets=len(open_nets(data)),
        net_increased=open_nets(data)-open_nets(base),net_reduced=open_nets(base)-open_nets(data),
        rail_connected=targets,drc_kept=sum((signatures(base)&signatures(data)).values()),
        added_drc=drc_rows(data),lost_drc=lost,parent_groups=len(partitions),
        split_parent_groups=partition_failures(board),original_pairs_failed=bad,
        checked_pairs=len(manifest['verified_pairs']),usb_pairs=4,usb_same_drc=True,
        unchanged_mechanics_footprints_design_and_zone_definitions=True)
save(ROOT / args.output, out)
