"""Write a private manifest for replay of the selector on a named candidate."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
root = Path(sys.argv[1])
name = sys.argv[2]
board = root / name / 'phy-joint.kicad_pcb'
data=json.loads((root/'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/layout-c1612-r1503.json').read_text())
data.update(board=str(board.resolve()),sha256=sha256(board.read_bytes()).hexdigest(),
            remaining_minimum_joins=len(json.loads((board.parent/'drc.json').read_text())['unconnected_items']))
returns = board.parent / 'returns.json'
if returns.exists():
    info = json.loads(returns.read_text())
    for pin,connected in info['rail_closed'].items():
        if connected:
            data['verified_pairs'].append([pin, 'L403.2'])
else:data['verified_pairs'].append(['U2.F3','L403.2'])
dest = root / (name + '-usb')
dest.mkdir(exist_ok=True)
for f in ['phy-joint.kicad_dru','phy-joint.kicad_pro','fp-lib-table']:
    shutil.copyfile(root / 'usb' / f, dest / f)
(board.parent / 'selector-manifest.json').write_text(json.dumps(data))
