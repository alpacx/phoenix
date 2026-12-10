"""Compare complete replays, allowing KiCad's choice of witness at the south PTH."""
import json
from pathlib import Path
import sys

first, second = map(Path, sys.argv[1:])
for name in ('surface', 'margins', 'combined', 'reset-in2'):
    a, b = [json.loads((root/(name+'.json')).read_text()) for root in (first, second)]
    if name == 'reset-in2':
        for case in ('south','south-wide'):
            for stage in ('DRC_added','DRC_added_at_refill'):
                witnesses = [result['cases'][case].pop(stage) for result in (a,b)]
                for rows in witnesses:
                    assert len(rows) == 4
                # The via at the turn can be reported against either adjoining track.
                # Preserve all other signatures exactly, including their coordinates.
                via = '64968671-2932-4574-8f01-d1a0b562afc1'
                invariant = [[row for row in rows if via not in [i[0] for i in row[2]]] for rows in witnesses]
                assert invariant[0] == invariant[1] and len(invariant[0]) == 3
    assert a == b, name
print('A/B, margini, gruppi e combinato riprodotti.')
