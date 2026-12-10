"""Collect portable CAD evidence from a finished replay into a new directory."""
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
import shutil
import sys

(work, dest) = map(Path, sys.argv[1:])
dest.mkdir(exist_ok=True)
assert not any(dest.iterdir()), 'Use an empty output directory'
root = Path(__file__).resolve().parents[1]
variants = ['moved', 'robust-pads', 'fixed', 'tangent', 'dogleg', 'k3', 'k3-combined', 'k3-cam', 'k3-lands', 'k3-shift', 'k3-combined-shift', 'k3-cam-shift', 'k3-registered', 'k3-combined-registered', 'k3-cam-registered']
boards = {'dogleg': 'f3-only', 'k3-registered': 'k3-only', 'k3-combined-registered': 'f3-k3', 'k3-cam-registered': 'cam-plus-k3'}
cuts = ('g3', 'g3-j3', 'east', 'south-ca1', 'return-west-both-ca1')
evidence = dest / 'evidence'
evidence.mkdir()
(dest / 'boards').mkdir()

def read(path):
    return json.loads(path.read_text())

def save(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + '\n')

def drc_key(row):
    return (row['type'],row['severity'],tuple(sorted((i['uuid'],i['pos']['x'],i['pos']['y']) for i in row['items'])))

def signature_hash(rows):
    return hashlib.sha256(json.dumps(sorted(rows), separators=(',', ':')).encode()).hexdigest()

def inventory(path):
    data = read(path)
    return {group:Counter((r['net'], tuple(sorted(tuple(e['physical_pads']) for e in r['endpoints'])))
                          for r in rows) for group,rows in data['groups'].items()}

inv = work / 'inventory.json'
assert inventory(inv) == inventory(root / 'section-memory/inventory.json')
shutil.copyfile(inv, evidence / 'parent-inventory.json')
shutil.copyfile(work / 'parent-audit.json', evidence / 'parent-audit.json')
for name in ['precision','barrel-budget','east','ca1','front','front-combined','launches']:
    shutil.copyfile(work / (name + '.json'), evidence / (name + '.json'))
for name in cuts:
    shutil.copyfile(work / (name + '-before.json'), evidence / (name + '-before.json'))
for name in ['g3','g3-j3']:
    data = read(work / (name + '-cut.json'))
    for screen in data['screen']:
        for row in screen['pads']:
            path = row.pop('path_to_L403_2')
            row['path_nodes'] = len(path)
            row['layer_transitions'] = [[a, b] for (a, b) in zip(path, path[1:]) if a[2] != b[2]]
    save(evidence / (name + '-cut.json'), data)
shutil.copyfile(work / 'ca1-repair/alternate-ca1.json', evidence / 'ca1-sites.json')
shutil.copyfile(work / 'ca1-repair/plan.json', evidence / 'ca1-restore-delta.json')

baseline = [drc_key(row) for row in read(work / 'baseline-fresh.json')['violations']]
assert len(baseline) == 121
save(evidence / 'parent-signatures.json', sorted(baseline))
outcomes = read(work / 'outcomes.json')
assert len(outcomes) == 24
for name,outcome in outcomes.items():
    directory = work / name
    native = read(directory / 'drc.json')
    pcb = directory / 'phy-joint.kicad_pcb'
    assert hashlib.sha256(pcb.read_bytes()).hexdigest() == outcome['sha256']
    sigs = [drc_key(row) for row in native['violations']]
    assert len(sigs) == outcome['drc_kept'] + len(outcome['added_drc'])
    outcome['signature_sha256'] = signature_hash(sigs)
    assert read(directory / 'phy-joint.kicad_pro')['board'] == read(work / 'phy-joint.kicad_pro')['board']
    assert (directory / 'phy-joint.kicad_dru').read_bytes() == (work / 'phy-joint.kicad_dru').read_bytes()
    if (directory/'returns.json').exists():
        shutil.copyfile(directory / 'returns.json', evidence / (name + '-returns.json'))
    if (directory/'cut.json').exists():
        shutil.copyfile(directory / 'cut.json', evidence / (name + '-cut.json'))
    if name not in variants:
        if name != 'ca1-repair':
            for stage in ('plan', 'stages'):
                shutil.copyfile(directory / (stage + '.json'), evidence / (name + '-' + stage + '.json'))
        continue
    measurement = read(directory / 'measure.json')
    assert measurement['board_sha256'] == outcome['sha256']
    save(evidence / (name + '-verification.json'), measurement)
    if (directory/'delta.json').exists():
        shutil.copyfile(directory / 'delta.json', evidence / (name + '-delta.json'))
    if (directory/'land-delta.json').exists():
        shutil.copyfile(directory/'land-delta.json', evidence/(name+'-land-delta.json'))
    if name=='k3':
        shutil.copyfile(directory/'plan.json',evidence/'k3-delta.json')
        shutil.copyfile(directory/'stages.json',evidence/'k3-stages.json')
    if name not in boards:
        continue
    assert sigs and sorted(sigs) == sorted(baseline)
    assert outcome['split_parent_groups'] == [] and outcome['original_pairs_failed'] == []
    fn = boards[name]
    shutil.copyfile(pcb, dest / 'boards' / (fn + '.kicad_pcb'))
    for ext in ('.kicad_pro', '.kicad_dru'):
        shutil.copyfile(directory/('phy-joint'+ext),dest/'boards'/(fn+ext))
    if (directory/'plan.json').exists():
        shutil.copyfile(directory / 'plan.json', evidence / (name + '-delta.json'))
        shutil.copyfile(directory / 'stages.json', evidence / (name + '-stages.json'))
save(evidence / 'outcomes.json', outcomes)
library_table = (work/'fp-lib-table').read_text()
portable = re.sub(r'(\(uri ")[^"]*/hardware/phoenix-g1/migration-rk3562/', r'\1${KIPRJMOD}/../../../', library_table)
assert '/work/' not in portable and '${KIPRJMOD}/../../../kicad/' in portable
(dest/'boards/fp-lib-table').write_text(portable)
