"""Apply only the registered coupon records to the refilled selector control."""
from pathlib import Path
import shutil
import sys
import json

import pcbnew as pcb

from coupon import NAME, inventory, sha

root = Path(sys.argv[1])
stage = sys.argv[2] if len(sys.argv)>2 else 'launch'
selector = root/'selector'
delta = root/stage/NAME
out = root/('combined' if stage=='launch' else 'combined-'+stage)
out.mkdir()
sys.path.insert(0,str(root/'hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector'))
from verify_layout_delta import write_combined_layout

for file in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
    shutil.copyfile(selector/file,out/file)
(out/'before.json').write_text(json.dumps(dict(source_sha256=sha(selector/NAME),
    objects=inventory(pcb.LoadBoard(str(selector/NAME)))),indent=2,sort_keys=True)+'\n')
assert write_combined_layout(root/NAME,delta,selector/NAME,out/NAME)==['C1663']
