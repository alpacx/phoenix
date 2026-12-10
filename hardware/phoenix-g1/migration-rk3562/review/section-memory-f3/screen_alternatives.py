"""Screen alternative rail access without moving existing objects."""
import json
from hashlib import sha256
from pathlib import Path
import sys

from screen import PARENT, RESERVES, WINDOW, screen
from verify import load

path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == PARENT
board = load(path)
hypotheses = []
for step, guard, extra in ((12500, 425000, 25000), (6250, 425000, 25000),
                           (6250, 425000, 50000), (6250, 425000, 15000)):
    rows = screen(board, step, True, guard, True, 2, extra)
    hypotheses.append({'step_nm': step, 'return_guard_nm': guard,
                       'north_extra_foreign_pad_nm': extra,
                       'pads': [row for row in rows if row['pad'] != 'U2.U3']})
print(json.dumps({'parent_sha256': PARENT, 'window_nm': WINDOW,
                  'reserves_nm': RESERVES, 'hypotheses': hypotheses}, indent=2))
