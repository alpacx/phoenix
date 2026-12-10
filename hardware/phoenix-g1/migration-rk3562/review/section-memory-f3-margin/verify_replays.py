"""Compare two complete private replays. Marker endpoints may vary within an island."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

first, second = map(Path, sys.argv[1:])

def read(path):
    return json.loads(path.read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def signatures(report):
    return sorted((r['type'], r['severity'], sorted((i['uuid'], i['pos']['x'], i['pos']['y'])
                   for i in r['items'])) for r in report['violations'])

def opens(report):
    return Counter(re.search(r'\[([^]]+)\]', r['items'][0]['description'])[1]
                   for r in report['unconnected_items'])

def inventory(root):
    data = read(root/'inventory.json')
    return {group:Counter((r['net'], tuple(sorted(tuple(e['physical_pads']) for e in r['endpoints'])))
                          for r in rows) for group,rows in data['groups'].items()}

assert first.resolve()!=second.resolve() and inventory(first)==inventory(second)
a = read(first/'outcomes.json')
b = read(second/'outcomes.json')
assert a==b and len(a)==24
cases = {}
for name in sorted(a):
    x, y = first/name, second/name
    pcb='phy-joint.kicad_pcb'
    h = digest(x/pcb)
    assert h==digest(y/pcb)==a[name]['sha256']==b[name]['sha256'],name
    saved=[]
    for f in ('delta.json','plan.json','land-delta.json','stages.json','returns.json','cut.json'):
        assert (x/f).exists()==(y/f).exists(),(name,f)
        if (x/f).exists():
            assert read(x/f)==read(y/f), (name,f)
            saved.append(f)
    if (x/'measure.json').exists():
        assert read(x/'measure.json')==read(y/'measure.json'),name
    for folder in (name,name+'-usb'):
        drcs=[read(root/folder/'drc.json') for root in (first,second)]
        assert opens(drcs[0])==opens(drcs[1]) and signatures(drcs[0])==signatures(drcs[1]),folder
    for key in ('split_parent_groups','original_pairs_failed','rail_connected','drc_kept','usb_pairs'):
        assert a[name][key]==b[name][key],(name,key)
    cases[name]=dict(board_sha256=h,open=a[name]['open'],drc_kept=a[name]['drc_kept'],
                     equal_prechange_records=saved)
for f in ('precision.json','barrel-budget.json','east.json','ca1.json','launches.json',
          'front.json','front-combined.json','g3-before.json','g3-j3-before.json','east-before.json',
          'south-ca1-before.json','return-west-both-ca1-before.json'):
    assert read(first/f)==read(second/f),f
print(json.dumps(dict(kicad='10.0.7',cases=cases,canonical_parent_inventory_equal=True,
                      candidate_and_usb_drc_uuid_xy_equal=True,open_counts_by_net_equal=True,
                      native_partition_and_continuity_verdicts_equal=True,
                      fabrication_and_return_comparisons_equal=True),indent=2))
