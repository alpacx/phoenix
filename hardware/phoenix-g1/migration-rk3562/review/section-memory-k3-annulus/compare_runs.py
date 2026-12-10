"""Confirm the independent private runs agree on boards, cuts, restoration and evidence."""
from hashlib import sha256
import json
from pathlib import Path
import sys

a,b=map(Path,sys.argv[1:])
assert a.resolve()!=b.resolve()
def digest(path):
    return sha256(path.read_bytes()).hexdigest()
files=lambda root:{p.name:digest(p) for p in (root/'delivery').iterdir() if p.is_file()}
evidence=files(a)
assert evidence==files(b), {k for k in evidence if files(b).get(k)!=evidence[k]}
boards=json.loads((a/'delivery/board-hashes.json').read_text())
for name,h in boards.items():
    assert digest(a/name/'phy-joint.kicad_pcb')==digest(b/name/'phy-joint.kicad_pcb')==h,name
assert boards['.']==boards['f8-ground-restore']==boards['f8-rail-restore']==boards['trunk-restore']==boards['trunk-rev-restore']
assert boards['k3-registered']==boards['control']
print(json.dumps(dict(kicad='10.0.7',boards_byte_identical=boards,
    deterministic_evidence_sha256=evidence,restores_exact_to_adopted=4),indent=2,sort_keys=True))
