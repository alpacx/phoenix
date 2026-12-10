"""Combine reproducible proofs, checking the inverse and the delivered project's reload."""
import sys
import replay as cad
import trial as t

checks=cad.read(cad.root/'checks.json')
baseline=cad.read(t.path('A').with_name('drc.json'))
def counts(report):
    from collections import Counter
    return Counter(map(cad.net,report['unconnected_items']))
for name in ('refill','drc'):
    inverse=cad.read(t.path('inverse').with_name(name+'.json'))
    assert cad.signatures(inverse)==cad.signatures(baseline) and counts(inverse)==counts(baseline)
assert cad.sha(t.path('inverse'))==t.SHA
package=cad.read(cad.root/'package-drc.json')
reloaded=cad.read(t.path('B').with_name('drc.json'))
assert cad.signatures(package)==cad.signatures(reloaded) and counts(package)==counts(reloaded)
a,b=(cad.read(t.path(case).with_name('before.json')) for case in ('B','inverse'))
old_ids={p['uuid'] for p in a['objects_before']}
assert [p for p in b['objects_before'] if p['uuid'] in old_ids]==a['objects_before']
b['objects_before']=[p for p in b['objects_before'] if p['uuid'] not in old_ids]
assert {p['uuid'] for p in b['objects_before']}==set(t.IDS)
data=dict(checks=checks,cam=cad.read(cad.root/'cam.json'),section_groups=cad.read(cad.root/'section-groups.json'),
          forward=a,inverse_with_parent_inventory_inherited=b,inverse_sha256=cad.sha(t.path('inverse')),
          packaged_drc_matches=True)
cad.write(cad.root/'batch.json',data)
