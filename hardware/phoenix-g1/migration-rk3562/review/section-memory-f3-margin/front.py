"""Find front-side repair hypotheses with actual pad/track shapes and fixed drills."""
import json
from collections import defaultdict, deque
from functools import lru_cache
from pathlib import Path
import sys
import pcbnew as p

from replay import compressed, vector, xy
from screen import RAIL, RESERVES, DIRS, inside, uid
from verify import island, load, pads

b = load(Path(sys.argv[1]))
parts = pads(b)
supplied = island(b, parts['L403.2'])
objects = defaultdict(list)
WIN = (25100000, 4800000, 31800000, 9400000)
step = 12500
tile = 500000
movable = {}
for t in [*b.GetTracks(),*b.GetPads()]:
    if not t.IsOnLayer(p.F_Cu):
        continue
    box = t.GetBoundingBox()
    box.Inflate(500000)
    if not box.Intersects(p.BOX2I(p.VECTOR2I(*WIN[:2]), p.VECTOR2I(WIN[2] - WIN[0], WIN[3] - WIN[1]))):
        continue
    pad = isinstance(t, p.PAD)
    via = isinstance(t, p.PCB_VIA)
    net = t.GetNetname()
    hole = t.GetEffectiveHoleShape() if via or (pad and t.HasHole()) else None
    gap=76200 if net.startswith('LPDDR4_') else 100000 if pad and t.GetParentFootprint().GetReference()=='U2' else 200000
    ident = uid(t)
    allow = not (pad or via) and (net == 'GND' or net.startswith('LPDDR4_'))
    if allow:
        movable[ident] = dict(net=net, start=xy(t.GetStart()), end=xy(t.GetEnd()), width=p.ToMM(t.GetWidth()))
    row = (net == RAIL, ident in supplied, t.GetEffectiveShape(p.F_Cu), hole, gap, ident, allow)
    for i in range(box.GetLeft()//tile,box.GetRight()//tile+1):
        for j in range(box.GetTop()//tile,box.GetBottom()//tile+1):
            objects[i, j].append(row)

@lru_cache(None)
def cell(x,y):
    if not inside((x, y), WIN, 100000) or any((inside((x, y), box, -100000) for box in RESERVES.values())):
        return (None, False)
    pt = p.VECTOR2I(x, y)
    blocks = set()
    contact = False
    for rail,connected,shape,hole,gap,ident,allow in objects[x//tile,y//tile]:
        if not rail and (shape.Collide(pt,100000+gap) or hole and hole.Collide(pt,350000)):
            if not allow:
                return (None, False)
            blocks.add(ident)
        if connected and shape.Collide(pt,0):
            contact = True
    return (frozenset(blocks), contact)

def walk(start,ignored):
    prev = {start: None}
    pending = deque([start])
    blocked = set()
    while pending:
        pos = pending.popleft()
        if cell(*pos)[1]:
            path = []
            while pos is not None:
                path.append([pos[0] / 1000000.0, pos[1] / 1000000.0, 'F.Cu'])
                pos = prev[pos]
            return (compressed(path[::-1]), blocked)
        (x, y) = pos
        for i,j in DIRS:
            (nx, ny) = (x + i * step, y + j * step)
            if (nx, ny) in prev:
                continue
            checks = [cell(nx, ny)[0]]
            if i and j:
                checks.extend((cell(x, ny)[0], cell(nx, y)[0]))
            if None in checks:
                continue
            needs = frozenset.union(*checks) - ignored
            if needs:
                blocked.update(needs)
            else:
                pending.append((nx, ny))
                prev[nx, ny] = pos
    return (None, blocked)

report = {}
for name in sys.argv[2:]:
    start = tuple(parts[name].GetPosition())
    cases = [frozenset()]
    tested = set()
    paths = []
    first_barriers = {}
    for depth in range(4):
        next_cases = set()
        for ids in sorted(cases,key=sorted):
            if ids in tested:
                continue
            tested.add(ids)
            (path, blocked) = walk(start, ids)
            if depth == 0:
                first_barriers = {i: movable[i] for i in sorted(blocked)}
            if path:
                paths.append(dict(obstacles={i: movable[i] for i in sorted(ids)}, path=path))
            else:
                next_cases.update((ids | {i} for i in blocked))
        if paths:
            break
        cases = next_cases
    report[name] = {'tested': len(tested), 'solutions': paths, 'first_barriers': first_barriers}
print(json.dumps(report, indent=2))
