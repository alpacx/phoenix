"""Read-only live ownership check. Offline reproduction uses the pinned board."""
import hashlib
import json
from pathlib import Path
import subprocess

def git(*args):
    return subprocess.check_output(['git', *args])

root = Path(git('rev-parse', '--show-toplevel').decode().strip())
common = Path(git('rev-parse', '--path-format=absolute', '--git-common-dir').decode().strip())
register = 'hardware/phoenix-g1/migration-rk3562/BACKLOG.md'
published = git('show', 'origin/hardware:' + register)
assert (common.parent / register).read_bytes() == published
lines = published.decode().splitlines()
sections = {}
for line in lines:
    if line.startswith('| SECTION-'):
        fields = [s.strip() for s in line.split('|')]
        sections[fields[1]] = dict(state=fields[2], owner=fields[4], branch=fields[5])
        if fields[1] == 'SECTION-MEMORY':
            assert 'MEM-F3-MARGIN-ASTRA-A' in fields[7]
            hypothesis = fields[7]
assert len(sections) == 7
for name, section in sections.items():
    assert section['owner'] == 'phoenix-server'
    assert section['state'] == ('In lavorazione' if name == 'SECTION-MEMORY' else 'Sospeso')
assert git('branch', '--show-current').decode().strip() == sections['SECTION-MEMORY']['branch']
parent = '6b7bf5c6a7ca83f98c8bd3e9731925170b4dae65'
locks = {}
for name in ['SECTION-MEMORY', 'zona-sezione-MEMORY']:
    content = (common / 'phoenix-task-locks' / name / 'owner').read_text()
    info = dict((line.split('=', 1) for line in content.splitlines()))
    assert info['parent'] == parent and info['owner'] == 'phoenix-server' and (Path(info['worktree']) == root)
    locks[name] = {k: info[k] for k in ('owner', 'parent')}
queue = common.parent.parent
assert (queue / 'status').read_text().strip().endswith(' ESECUTORE SECTION-MEMORY feature/section-memory')
layout = 'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/'
manifest_file = layout + 'layout-c1612-r1503.json'
manifest = git('show', parent + ':' + manifest_file)
assert manifest == git('show', 'origin/hardware:' + manifest_file) == (root / manifest_file).read_bytes()
data = json.loads(manifest)
pcb = layout + data['board']
sha = lambda b: hashlib.sha256(b).hexdigest()
assert sha(git('show', parent + ':' + pcb)) == sha(git('show', 'origin/hardware:' + pcb)) == data['sha256']
review = root / register.rsplit('/', 1)[0] / 'review'
protected = {name:sha((review/name).read_bytes()) for name in ['section-memory/combined.kicad_pcb','section-memory-f3/f3-only.kicad_pcb']}
verdict = (queue / 'independent/2a64f5d291b0d96c17daa38a6e275af55668e9b9/verdict.json').read_bytes()
assert json.loads(verdict)['verdict'] == 'CAM'
assert not any(review.rglob('*.kicad_pcb.lck'))
print(json.dumps(dict(parent=parent,board_sha256=data['sha256'],manifest_sha256=sha(manifest),branch_head=git('rev-parse','HEAD').decode().strip(),
    registry_revision=git('rev-parse','origin/hardware').decode().strip(),register_sha256=sha(published),
    assigned=hypothesis,sections=sections,locks=locks,protected=protected,independent_cam_sha256=sha(verdict),
    execution='queue MEMORY only; fresh private scratch per run; no other section active'), indent=2))
