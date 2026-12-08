"""Reproduce the six coupons and the checks in a private archived fixture."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from audit import PARENT_SHA, sha

def apply_delta(source, delta, destination):
    """Apply the exact context of each unified-diff hunk to the hashed parent."""
    lines = source.read_text().splitlines(keepends=True)
    output = []
    cursor = 0
    hunks = re.split(r'^@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@[^\n]*\n',
                     delta.read_text(), flags=re.M)
    for start, hunk in zip(hunks[1::2], hunks[2::2]):
        start = int(start) - 1
        assert start >= cursor
        old, new = [], []
        for line in hunk.splitlines(keepends=True):
            assert line[0] in ' +-'
            if line[0] in ' -':
                old.append(line[1:])
            if line[0] in ' +':
                new.append(line[1:])
        assert lines[start:start + len(old)] == old
        output.extend(lines[cursor:start])
        output.extend(new)
        cursor = start + len(old)
    assert cursor > 0
    destination.write_text(''.join(output + lines[cursor:]))


here = Path(__file__).resolve().parent
tree = Path(sys.argv[1]).resolve()
experiments = tree / 'hardware/phoenix-g1/migration-rk3562/experiments'
layout = experiments / 'phy-power-parallel'
selector = experiments / 'usb-current-selector'
baseline = layout / 'runs/eth-cfg-ext-lcsc'
parent = baseline / 'phy-joint.kicad_pcb'
assert sha(parent) == PARENT_SHA
coupons = layout / 'runs/mem-r1503'
coupons.mkdir()
cli = os.environ.get('KICAD_CLI', 'kicad-cli')
shutil.copyfile(baseline / 'fp-lib-table', coupons / 'fp-lib-table')
for name in ('vertical', 'offset', 'west', 'west2', 'west3', 'diagonal'):
    board = coupons / (name + '.kicad_pcb')
    for ext in ('kicad_pro', 'kicad_dru'):
        shutil.copyfile(baseline / ('phy-joint.' + ext), coupons / (name + '.' + ext))
    apply_delta(parent, here / (name + '.patch'), board)
    subprocess.run([cli, 'pcb', 'drc', '--format', 'json', '-o',
                    str(coupons / (name + '.json')), str(board)], check=True)

manifest = layout / 'layout-eth-cfg-ext-lcsc.json'
with (coupons / 'verification.json').open('w') as output:
    subprocess.run([sys.executable, str(here / 'audit.py'), str(parent), str(manifest), str(coupons)],
                   stdout=output, check=True)

candidate = json.loads(manifest.read_text())
candidate.update(
    board='runs/mem-r1503/diagonal.kicad_pcb',
    sha256=sha(coupons / 'diagonal.kicad_pcb'),
    remaining_minimum_joins=288,
    verified_pairs=[*candidate['verified_pairs'], ['R1503.2', 'L403.2']],
)
assert candidate['sha256'] == '82505f4579e38383a50bb3c9c818170434ff49ceb6dbcf2e18f1bc4d5768a890'
checkpoint = layout / 'layout-mem-r1503.json'
checkpoint.write_text(json.dumps(candidate))
dedicated_drc = coupons / 'drc.json'
shutil.copyfile(coupons / 'diagonal.json', dedicated_drc)

# The historic selector stores an absolute library prefix from its original host.
table = selector / 'fp-lib-table'
table.write_text(re.sub(r'/Users/[^/]+/Documents/Phoenix/hardware/',
                        str(tree / 'hardware') + '/', table.read_text()))
subprocess.run([sys.executable, str(selector / 'verify_layout_delta.py'), str(checkpoint),
                '--output', str(coupons / 'usb.json')], check=True)
