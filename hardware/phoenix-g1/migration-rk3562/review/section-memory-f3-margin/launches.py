"""Optimistic front-layer reach with all foreign tracks omitted, fixed vias and lands.

Candidates need a detailed route, native DRC, refill and interface checks.
"""
from collections import defaultdict, deque
from functools import lru_cache
import json
from pathlib import Path
import sys
import pcbnew as p

from screen import DIRS, PARENT, RAIL, RESERVES, WINDOW, inside, uid
from verify import island, load, pads
from hashlib import sha256

path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == PARENT
b = load(path)
supplied = island(b, pads(b)['L403.2'])
objects = defaultdict(list)
tile = 500000
for t in [*b.GetTracks(),*b.GetPads()]:
    pad = isinstance(t, p.PAD)
    via = isinstance(t, p.PCB_VIA)
    rail = t.GetNetname() == RAIL
    if not ((pad or via or rail) and t.IsOnLayer(p.F_Cu)):
        continue
    box = t.GetBoundingBox()
    box.Inflate(700000)
    if not box.Intersects(p.BOX2I(p.VECTOR2I(*WINDOW[:2]), p.VECTOR2I(9600000, 15000000))):
        continue
    shape = t.GetEffectiveShape(p.F_Cu)
    hole = t.GetEffectiveHoleShape() if via or (pad and t.HasHole()) else None
    gap=76200 if t.GetNetname().startswith('LPDDR4_') else 100000 if pad and t.GetParentFootprint().GetReference()=='U2' else 200000
    item = (rail, uid(t) in supplied, shape, hole, gap, pad)
    for i in range(box.GetLeft()//tile,box.GetRight()//tile+1):
        for j in range(box.GetTop()//tile,box.GetBottom()//tile+1):
            objects[i, j].append(item)

@lru_cache(None)
def cell(x,y):
    legal = inside((x, y), WINDOW, 100000) and (not any((inside((x, y), box, -100000) for box in RESERVES.values())))
    if not legal:
        return (False, False, False)
    pt = p.VECTOR2I(x, y)
    contact = False
    barrel = inside((x, y), WINDOW, 425000) and (not any((inside((x, y), box, -425000) for box in RESERVES.values())))
    for rail,connected,shape,hole,gap,pad in objects[x//tile,y//tile]:
        if not rail and (shape.Collide(pt,100000+gap) or hole and hole.Collide(pt,350000)):
            return (False, False, False)
        if connected and shape.Collide(pt,0):
            contact = True
        if ((pad and shape.Collide(pt,225000)) or (not rail and shape.Collide(pt,max(375000 if pad else 350000,225000+gap))) or (hole and hole.Collide(pt,350000))):
            barrel = False
    return (True, barrel, contact)

step = 10000
report = []
for name,t in sorted(pads(b).items()):
    if not name.startswith('U2.') or t.GetNetname() != RAIL or uid(t) in supplied or (name == 'U2.U3'):
        continue
    start = tuple(t.GetPosition())
    reached = {start} if cell(*start)[0] else set()
    queue = deque(reached)
    sites = []
    contacts = []
    while queue:
        (x, y) = queue.popleft()
        (ok, hole, contact) = cell(x, y)
        if hole:
            sites.append([x, y])
        if contact:
            contacts.append([x, y])
        for i,j in DIRS:
            (nx, ny) = (x + i * step, y + j * step)
            if (nx, ny) in reached or not cell(nx, ny)[0]:
                continue
            if i and j and (not (cell(x, ny)[0] and cell(nx, y)[0])):
                continue
            reached.add((nx, ny))
            queue.append((nx, ny))
    report.append(dict(pad=name,reachable=len(reached),sample_sites_nm=sorted(sites)[:12],
                       sites=len(sites),rail_contacts=len(contacts)))
print(json.dumps(report, indent=2))
