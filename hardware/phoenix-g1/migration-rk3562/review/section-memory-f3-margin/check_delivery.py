"""Verify the four renamed project/board pairs using their own native DRC reports."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

work = Path(sys.argv[1])
boards = work / 'hardware/phoenix-g1/migration-rk3562/review/section-memory-f3-margin/boards'

def summary(path):
    report = json.loads(path.read_bytes())
    rows = sorted((r['type'], r['severity'], sorted((i['uuid'], i['pos']['x'], i['pos']['y'])
                  for i in r['items'])) for r in report['violations'])
    nets = Counter(re.search(r'\[([^]]+)\]', r['items'][0]['description'])[1]
                   for r in report['unconnected_items'])
    return rows, nets

parent, _ = summary(work / 'baseline-fresh.json')
assert len(parent) == 121
result = {}
for name, case, count in [('f3-only','dogleg',286),('k3-only','k3-registered',286),
                          ('f3-k3','k3-combined-registered',285),('cam-plus-k3','k3-cam-registered',284)]:
    rows, nets = summary(work / (name + '-packaged.json'))
    assert (rows, nets) == summary(work / case / 'drc.json')
    assert rows == parent and sum(nets.values()) == count and len(nets) == 189
    board = (boards / (name + '.kicad_pcb')).read_bytes()
    assert board == (work / case / 'phy-joint.kicad_pcb').read_bytes()
    result[name] = dict(board_sha256=hashlib.sha256(board).hexdigest(),
                        open=count, nets=len(nets), original_drc_signatures=len(rows))
print(json.dumps(result, indent=2))
