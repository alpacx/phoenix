"""Screen one-transition VDD_CPU paths on a private KiCad 10 snapshot."""
import heapq
import json
import math
from pathlib import Path
import sys
import time

import pcbnew as pcb

LIMITS = 43800000, 28200000, 56850000, 33400000
LAYERS = (pcb.B_Cu, pcb.In3_Cu)
ALL_LAYERS = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu)
SOURCE = 'decd2621-ad18-4a23-aa33-46a4ade955a5'
CLEARANCE = 200000
DRILL = 200000
DIAMETER = 450000
OFFSETS = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1) if x or y]

def objects(board):
    return [*board.GetTracks(), *(q for f in board.GetFootprints() for q in f.Pads())]

def rasters(board, layers, radius, step):
    x0, y0, x1, y1 = LIMITS
    blocked = set()
    for obj in objects(board):
        if obj.GetNetname() == 'VDD_CPU':
            continue
        for layer in layers:
            if not obj.IsOnLayer(layer):
                continue
            shape = obj.GetEffectiveShape(layer)
            bounds = shape.BBox()
            for x in range(max(x0, math.ceil((bounds.GetLeft()-radius)/step)*step),
                           min(x1, bounds.GetRight()+radius)+1, step):
                for y in range(max(y0, math.ceil((bounds.GetTop()-radius)/step)*step),
                               min(y1, bounds.GetBottom()+radius)+1, step):
                    if (x,y) not in blocked and shape.Collide(pcb.VECTOR2I(x,y), radius):
                        blocked.add((x,y))
    return blocked

def flood(start, blocked, step, inset):
    x0,y0,x1,y1 = LIMITS
    distance = {start: 0.0}
    previous = {}
    queue = [(0.0,start)]
    while queue:
        cost, here = heapq.heappop(queue)
        if cost != distance[here]:
            continue
        for dx,dy in OFFSETS:
            x,y = nxt = (here[0]+dx*step, here[1]+dy*step)
            if nxt in blocked or not (x0+inset <= x <= x1-inset and y0+inset <= y <= y1-inset):
                continue
            new = cost + step*math.hypot(dx,dy)
            if new < distance.get(nxt, math.inf):
                distance[nxt] = new
                previous[nxt] = here
                heapq.heappush(queue, (new,nxt))
    return distance, previous

def trace(start, end, parents):
    path = [end]
    while path[-1] != start:
        path.append(parents[path[-1]])
    compressed = [path[0]]
    last_direction = None
    for a,b in zip(path,path[1:]):
        direction = b[0]-a[0], b[1]-a[1]
        if last_direction is not None and direction != last_direction:
            compressed.append(a)
        last_direction = direction
    if len(path)>1:
        compressed.append(start)
    return compressed

def barriers(board, layer, reachable, step, clearance):
    from collections import Counter
    boundary = {(x+dx*step,y+dy*step) for x,y in reachable for dx,dy in OFFSETS} - reachable.keys()
    x0,y0,x1,y1 = LIMITS
    boundary = [pcb.VECTOR2I(x,y) for x,y in boundary if x0 <= x <= x1 and y0 <= y <= y1]
    result = Counter()
    for obj in objects(board):
        if obj.GetNetname() == 'VDD_CPU' or not obj.IsOnLayer(layer):
            continue
        shape = obj.GetEffectiveShape(layer)
        hits = sum(shape.Collide(point,clearance) for point in boundary)
        if hits:
            result[obj.GetNetname(),obj.m_Uuid.AsString()] += hits
    return [dict(net=net, uuid=uid, boundary_nodes=hits) for (net,uid),hits in result.most_common()]

def main():
    before = time.monotonic()
    step, width = map(int,sys.argv[1:3])
    clearance = int(sys.argv[3]) if len(sys.argv)>3 else CLEARANCE
    board_path = Path(sys.argv[4]) if len(sys.argv)>4 else Path('phy-joint.kicad_pcb')
    board = pcb.LoadBoard(str(board_path.resolve()))
    cap = board.FindFootprintByReference('C1607').FindPadByNumber('1')
    via = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == SOURCE)
    start, end = tuple(cap.GetPosition()),tuple(via.GetPosition())
    assert cap.IsOnLayer(pcb.B_Cu) and all(via.IsOnLayer(l) for l in LAYERS)
    # Guard by half the longest grid edge so each complete edge clears copper.
    guard = math.ceil(step/math.sqrt(2))+1000
    blocked = {layer: rasters(board, [layer], width//2+clearance+guard, step) for layer in LAYERS}
    via_blocked = rasters(board, ALL_LAYERS, DIAMETER//2+CLEARANCE+1000, step)
    holes = [t for t in board.GetTracks() if isinstance(t,pcb.PCB_VIA)]
    holes += [q for f in board.GetFootprints() for q in f.Pads() if q.HasHole()]
    pads = [q for f in board.GetFootprints() for q in f.Pads() if q.GetNetname()=='VDD_CPU']
    rows = []
    for order in (LAYERS,):
        left, lp = flood(start, blocked[order[0]], step, width//2)
        back, bp = flood(end, blocked[order[1]], step, width//2)
        sites = left.keys() & back.keys() - via_blocked
        local_holes = [obj for obj in holes if LIMITS[0]-1000000 <= obj.GetPosition().x <= LIMITS[2]+1000000
                       and LIMITS[1]-1000000 <= obj.GetPosition().y <= LIMITS[3]+1000000]
        local_pads = [q for q in pads if LIMITS[0]-1000000 <= q.GetPosition().x <= LIMITS[2]+1000000
                      and LIMITS[1]-1000000 <= q.GetPosition().y <= LIMITS[3]+1000000]
        good = []
        for x,y in sites:
            if not (LIMITS[0]+DIAMETER//2 <= x <= LIMITS[2]-DIAMETER//2 and LIMITS[1]+DIAMETER//2 <= y <= LIMITS[3]-DIAMETER//2):
                continue
            if any(math.dist((x,y),tuple(h.GetPosition())) < DRILL//2+250000+
                   (h.GetDrillValue()//2 if isinstance(h,pcb.PCB_VIA) else max(h.GetDrillSize())//2) for h in local_holes):
                continue
            if any(q.GetEffectiveShape(pcb.B_Cu).Collide(pcb.VECTOR2I(x,y),DIAMETER//2)
                   for q in local_pads if q.IsOnLayer(pcb.B_Cu)):
                continue
            good.append((x,y))
        good.sort(key=lambda pos: (left[pos]+back[pos],pos))
        direct = end in left
        source_back, _ = flood(end, blocked[pcb.B_Cu], step, width//2)
        closest_back = min(source_back, key=lambda point: (math.dist(point,start),point))
        cap_to_island, cap_edge, source_edge = min((math.dist(a,b),a,b) for a in left for b in back)
        rows.append(dict(start=start, source=end, reached=[len(left),len(back)],
                         source_reachable_bounds_nm=[min(x for x,y in back), min(y for x,y in back),
                                                     max(x for x,y in back), max(y for x,y in back)],
                         closest_gap_nm=round(cap_to_island), closest_points_nm=[cap_edge, source_edge],
                         source_bcu_nearest_cap_nm=closest_back,
                         source_bcu_reached=len(source_back),
                         cap_reachable_bounds_nm=[min(x for x,y in left), min(y for x,y in left),
                                                  max(x for x,y in left), max(y for x,y in left)],
                         source_barriers=barriers(board, order[1], back, step, width//2+clearance+guard),
                         cap_barriers=barriers(board, order[0], left, step, width//2+clearance+guard),
                         common_before_holes_and_off_pad=len(sites), pth_sites=len(good),
                         direct_B_Cu=list(reversed(trace(start,end,lp))) if direct else None,
                         paths=[dict(via=pos, length_mm=(left[pos]+back[pos])/1e6,
                                     B_Cu=list(reversed(trace(start,pos,lp))), In3_Cu=trace(end,pos,bp))
                                for pos in good[:100]]))
    print(json.dumps(dict(step_nm=step,width_nm=width,screening_clearance_nm=clearance,seconds=round(time.monotonic()-before,3),results=rows),indent=2))

if __name__ == '__main__':
    main()
