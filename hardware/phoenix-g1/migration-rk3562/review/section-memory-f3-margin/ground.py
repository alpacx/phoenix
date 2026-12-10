"""Route GND on F.Cu to a grounded object or a local off-land through via."""
from collections import defaultdict, deque
from functools import lru_cache
import pcbnew as p
from screen import ALL_COPPER, DIRS, RESERVES, inside, uid
from verify import island, pads

WIN = (25300000, 4900000, 28900000, 8750000)

def connections(board, pad, width, step, guard, prefer_via=False, quadrant=None, supply="U4.69"):
    origin = pad.GetPosition()
    start_shape = pad.GetEffectiveShape(p.F_Cu)
    netname = pad.GetNetname()
    targets = island(board, pads(board)[supply])
    index = defaultdict(list)
    tile = 500000
    windows = p.BOX2I(p.VECTOR2I(*WIN[:2]), p.VECTOR2I(WIN[2] - WIN[0], WIN[3] - WIN[1]))
    for o in [*board.GetPads(),*board.GetTracks()]:
        box = o.GetBoundingBox()
        box.Inflate(650000)
        if not box.Intersects(windows):
            continue
        pad = isinstance(o, p.PAD)
        via = isinstance(o, p.PCB_VIA)
        net = o.GetNetname()
        shapes = {l: o.GetEffectiveShape(l) for l in ALL_COPPER if o.IsOnLayer(l)}
        hole = o.GetEffectiveHoleShape() if via or (pad and o.HasHole()) else None
        gap=76200 if net.startswith('LPDDR4_') else 100000 if pad and o.GetParentFootprint().GetReference()=='U2' else 200000
        row = (net == netname, uid(o) in targets, pad, shapes, hole, gap)
        for i in range(box.GetLeft()//tile,box.GetRight()//tile+1):
            for j in range(box.GetTop() // tile, box.GetBottom() // tile + 1):
                index[i, j].append(row)
    zones = [*board.Zones(), *(z for fp in board.GetFootprints() for z in fp.Zones())]
    prohibited={k:[z.Outline() for z in zones if z.GetIsRuleArea() and
                   (z.GetDoNotAllowVias() if k=='via' else z.IsOnLayer(p.F_Cu) and z.GetDoNotAllowTracks())] for k in ('via','track')}

    @lru_cache(None)
    def cell(x,y):
        pt = p.VECTOR2I(x, y)
        half = width // 2
        if not inside((x, y), WIN, half) or any((inside((x, y), bb, -half) for bb in RESERVES.values())):
            return (False, False, False)
        if any((s.Collide(pt, half) for s in prohibited['track'])):
            return (False, False, False)
        site = inside((x, y), WIN, 425000) and (not any((inside((x, y), bb, -425000) for bb in RESERVES.values())))
        touch = False
        for own,target,pad,sh,hole,gap in index[x//tile,y//tile]:
            f = sh.get(p.F_Cu)
            if not own and ((f and f.Collide(pt,half+gap)) or hole and hole.Collide(pt,half+250000)):
                return (False, False, False)
            if target and f and f.Collide(pt,0):
                touch = True
            if site and (hole and hole.Collide(pt,350000) or any((pad and s.Collide(pt,225000)) or
                        (not own and s.Collide(pt,max(350000+(guard if pad else 0),225000+gap))) for s in sh.values())):site=False
        if site and any((s.Collide(pt, 225000) for s in prohibited['via'])):
            site = False
        return (True, touch, site)
    start = tuple(origin)
    # A track may enter any point inside the BGA land, including an off-centre
    # endpoint. Keep a 20 um overlap and choose the closest legal source first.
    seeds = []
    for dx in range(-150000,150001,step):
        for dy in range(-150000,150001,step):
            (x, y) = (start[0] + dx, start[1] + dy)
            if dx*dx+dy*dy <= 130000**2 and start_shape.Collide(p.VECTOR2I(x,y),0) and cell(x,y)[0]:
                seeds.append((x, y))
    seeds.sort(key=lambda q: ((q[0] - start[0]) ** 2 + (q[1] - start[1]) ** 2, q))
    prev = dict.fromkeys(seeds)
    pending = deque(seeds)
    touch = None
    site = None
    sites = 0
    quadrants = defaultdict(list)
    while pending:
        pos = pending.popleft()
        (x, y) = pos
        (valid, t, s) = cell(x, y)
        if not valid:
            continue
        if t and touch is None:
            touch = pos
        if s:
            sites += 1
            direction = ('W' if x < start[0] else 'E') + ('N' if y < start[1] else 'S')
            quadrants[direction].append(pos)
            if site is None and (not quadrant or direction.startswith(quadrant)):
                site = pos
        for i,j in DIRS:
            (nx, ny) = (x + i * step, y + j * step)
            if (nx, ny) in prev or not cell(nx, ny)[0]:
                continue
            if i and j and (not (cell(nx, y)[0] and cell(x, ny)[0])):
                continue
            pending.append((nx, ny))
            prev[nx, ny] = pos
    end = site if quadrant else site or touch if prefer_via else touch or site
    use_via = end is not None and end == site and (end != touch)
    path = []
    while end is not None:
        path.append([end[0] / 1000000.0, end[1] / 1000000.0, 'F.Cu'])
        end = prev[end]
    if path and use_via:
        path.insert(0, [*path[0][:2], 'In1.Cu'])
    return dict(cells=len(prev),sites=sites,site_counts={k:len(v) for k,v in quadrants.items()},
                closest_sites={k:v[0] for k,v in quadrants.items()},contact=touch,path=path[::-1])
