"""Combine reproducible measurements and compare the DRC of the delivery."""
from collections import Counter

import delta as d
import replay as cad

baseline=cad.read(d.path('A').with_name('drc.json'))
delivered=cad.read(cad.root/'package-drc.json')
assert cad.signatures(delivered)==cad.signatures(baseline)
assert Counter(map(cad.net,delivered['unconnected_items']))==Counter(map(cad.net,baseline['unconnected_items']))
report=dict(checks=cad.read(cad.root/'checks.json'),cam=cad.read(cad.root/'cam.json'),
            package_reload_matches=True,
            deltas={case:cad.read(d.path(case).with_name('before.json')) for case in ('cut','B','inverse')})
cad.write(cad.root/'batch.json',report)
