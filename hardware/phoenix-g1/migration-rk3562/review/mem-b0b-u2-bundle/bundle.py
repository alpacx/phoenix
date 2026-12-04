"""Simultaneous bounded KiCad fanout search. The source board is read only."""
import argparse
import hashlib
import heapq
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import pcbnew as p

REV = Path(__file__).resolve().parent
MIG = REV.parents[1]
sys.path.insert(0, str(MIG.parent / "tools"))
import route_open_join as r

CHECKPOINT = MIG / "experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb"
DIGEST = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
BOX = (24.25, 11.75, 28.85, 16.95)
LAYERS = (p.F_Cu, p.In2_Cu, p.In3_Cu)
REFERENCE = {p.F_Cu:p.In1_Cu, p.In2_Cu:p.In1_Cu, p.In3_Cu:p.In4_Cu}
N, P = "LPDDR4_DQS0N_B", "LPDDR4_DQS0P_B"
PAIR = {N, P}
STEPS = [(di, dj, math.hypot(di, dj)) for di in (0,-1,1) for dj in (0,-1,1) if di or dj]
PAD_F = .10
GUARD = .425
SPACING = .20

def uid(item):
    return item.m_Uuid.AsString()

def xy(point):
    return tuple(p.ToMM(x) for x in point)

class BoardSubset:
    def __init__(self, board, tracks):
        self.board = board
        self.tracks = tracks

    def GetTracks(self):
        return self.tracks

    def __getattr__(self, name):
        return getattr(self.board, name)

def launch_records(board):
    history = json.loads((MIG / "review/mem-byte-lane-review/geometry.json").read_text())
    nets = history["options"]["A_all_In3_direct"]["nets"]
    board.BuildConnectivity()
    footprint = board.FindFootprintByReference("U2")
    records, removed = {}, set()
    native = {uid(item): item for item in board.GetTracks()}
    for net, old in sorted(nets.items()):
        term = old["terminals_u2_u1"][0]
        pad = footprint.FindPadByNumber(term["pad"].split(".")[1])
        objects = [native[uid(item)] for item in board.GetConnectivity().GetConnectedItems(pad)
                   if isinstance(item, p.PCB_TRACK)]
        via, = [item for item in objects if isinstance(item, p.PCB_VIA)]
        track, = [item for item in objects if not isinstance(item, p.PCB_VIA)]
        assert uid(via) == term["via"]["uuid"]
        assert track.GetLayer() == p.F_Cu and track.GetNetname() == via.GetNetname() == net
        assert via.TopLayer() == p.F_Cu and via.BottomLayer() == p.B_Cu
        records[net] = {"pad": term["pad"], "pad_xy": xy(pad.GetPosition()),
                        "via_uuid":uid(via), "via_xy": xy(via.GetPosition()),
                        "track_uuid": uid(track)}
        removed.update((uid(track), uid(via)))
    assert len(records) == 11 and len(removed) == 22
    return records, removed

def grid_masks(board, fixed, grid, records, width, clr):
    geom = BoardSubset(board, fixed)
    rear_protected = np.zeros_like(grid.X, dtype=bool)
    for name in ("TP9", "C8001"):
        for pad in board.FindFootprintByReference(name).Pads():
            # Exclude an antipad touching the copper projection on any layer.
            grid.poly_mask(rear_protected, r.pad_poly(pad, pad.GetLayer()), GUARD)
    result = {}
    for net in records:
        neck, vias, _ = r.build(geom, grid, net, PAD_F, clr, LAYERS, clr, guard=GUARD)
        broad, _, _ = r.build(geom, grid, net, width, clr, LAYERS, clr)
        vias |= rear_protected
        # The complete annulus/antipad stays inside the reservation.
        vias |= ((grid.X < BOX[0]+GUARD) | (grid.X > BOX[2]-GUARD) |
                 (grid.Y < BOX[1]+GUARD) | (grid.Y > BOX[3]-GUARD))
        layers = np.array([neck[p.F_Cu], broad[p.In2_Cu], broad[p.In3_Cu]])
        for index, mask in enumerate(layers):
            radius = (PAD_F if index == 0 else width) / 2
            mask |= ((grid.X < BOX[0]+radius) | (grid.X > BOX[2]-radius) |
                     (grid.Y < BOX[1]+radius) | (grid.Y > BOX[3]-radius))
        result[net] = layers, vias
    return result

def compact(points):
    out = [points[0]]
    for i, current in enumerate(points[1:-1], 1):
        a = tuple(y-x for x,y in zip(points[i-1], current))
        b = tuple(y-x for x,y in zip(current, points[i+1]))
        if a != b:
            out.append(current)
    out.append(points[-1])
    return out

def reserve(grid, paths, width, clearance, widths=None):
    tracks = np.zeros((3, *grid.X.shape), bool)
    vias = np.zeros_like(grid.X, bool)
    for net,path in paths.items():
        source_width = (widths or {}).get(net,width)
        for (l1, i, j), (l2, a, b) in zip(path, path[1:]):
            x, y = grid.world(i,j), grid.world(a,b)
            if l1 == l2:
                w = PAD_F if l1 == 0 else source_width
                own_w = PAD_F if l1 == 0 else width
                grid.seg_mask(tracks[l1], x, y, (w+own_w)/2 + clearance)
                grid.seg_mask(vias, x, y, w/2 + GUARD)
            else:
                for layer in range(3):
                    w = PAD_F if layer == 0 else width
                    grid.seg_mask(tracks[layer], x, x, max(.225+clearance,.35)+w/2)
                grid.seg_mask(vias, x, x, max(.45+clearance,.45))
    return tracks, vias

def section(grid, face):
    x = grid.cell(24.40, 16.80)[0]
    y = grid.cell(24.40, 16.80)[1]
    if face == "west":
        return [(l,x,j) for l in (1,2) for j in range(4,y+1)]
    if face == "south":
        return [(l,i,y) for l in (1,2) for i in range(x,grid.nx-4)]
    if face == "east":
        x = grid.cell(28.70,16.80)[0]
        return [(l,x,j) for l in (1,2) for j in range(4,y+1)]
    y = grid.cell(24.40,11.90)[1]
    return [(l,i,y) for l in (1,2) for i in range(x,grid.nx-4)]

def solve_one(grid, data, masks, taken, goals, face, width, clearance, preference, widths=None, original=True):
    track, via = masks
    other_track, other_via = reserve(grid, taken, width, clearance, widths)
    track = track | other_track
    via = via | other_via
    goals = {pos for pos in goals if not track[pos]}
    if not goals:
        return None
    si, sj = grid.cell(*data["pad_xy"])
    vi, vj = grid.cell(*data["via_xy"])
    start = (0,si,sj)
    if track[start]:
        return None
    goal_axis = 1 if face in ("west","east") else 2
    axis = next(iter(goals))[goal_axis]
    start_points = [(start, 0.)]
    previous = {}
    # Insert the original straight launch as a verified alternative; it need
    # not conform to the raster hole margin around pre-existing objects.
    if original and not other_track[0,vi,vj] and not other_via[vi,vj]:
        x,y = grid.world(si,sj), grid.world(vi,vj)
        line = np.zeros_like(via)
        grid.seg_mask(line, x, y, .5 * grid.g + 1e-5)
        if not (other_track[0] & line).any():
            for layer in (1,2):
                at = (layer,vi,vj)
                if not track[at]:
                    previous[at] = (0,vi,vj)
                    previous[(0,vi,vj)] = start
                    start_points.append((at, math.dist(x,y) + preference))
    distances = dict(start_points)
    todo = [(c+abs(s[goal_axis]-axis)*grid.g,c,s) for s,c in start_points]
    heapq.heapify(todo)
    while todo:
        _,cost,pos = heapq.heappop(todo)
        if cost != distances[pos]:
            continue
        if pos in goals:
            path = [pos]
            while path[-1] != start:
                path.append(previous[path[-1]])
            return path[::-1]
        l,i,j = pos
        options = []
        for di,dj,step in STEPS:
            a,b = i+di,j+dj
            if (0 <= a < grid.nx and 0 <= b < grid.ny and not track[l,a,b] and
                    (not (di and dj) or (not track[l,a,j] and not track[l,i,b]))):
                options.append(((l,a,b), step*grid.g))
        if l == 0 and not via[i,j]:
            options += [((b,i,j), 1.7) for b in (1,2) if not track[b,i,j]]
        for destination, length in options:
            score = cost+length
            if score < distances.get(destination, math.inf):
                distances[destination] = score
                previous[destination] = pos
                heapq.heappush(todo, (score+abs(destination[goal_axis]-axis)*grid.g,score,destination))
    return None

def pair_goals(goals, path, face, grid, width):
    l,i,j = path[-1]
    fixed = j if face in ("west","east") else i
    axis = 2 if face in ("west","east") else 1
    return [point for point in goals if point[0] == l and
            width+SPACING-.001 <= abs(point[axis]-fixed)*grid.g <= width+SPACING+.051]

def sequential(grid, records, masks, face, width, spacing, steps, seed):
    goals = section(grid, face)
    randomizer = random.Random(seed)
    peak, exemplar, tries = 0, {}, []
    for trial in range(steps):
        order = sorted(records.keys() - PAIR)
        randomizer.shuffle(order)
        pair_order = [N,P] if trial % 2 == 0 else [P,N]
        insert_at = 0 if trial % 4 < 2 else (3 if trial % 4 == 2 else 6)
        order[insert_at:insert_at] = pair_order
        taken, missed = {}, []
        for net in order:
            target = goals
            if net == pair_order[1]:
                if pair_order[0] not in taken:
                    missed.append(net)
                    continue
                target = pair_goals(goals,taken[pair_order[0]],face,grid,width)
            if net not in PAIR and PAIR <= taken.keys():
                p1,p2 = (taken[k][-1] for k in (N,P))
                axis = 2 if face in ("west","east") else 1
                low,high = sorted((p1[axis],p2[axis]))
                target = [point for point in goals if point[0]!=p1[0] or not low<point[axis]<high]
            path = solve_one(grid,records[net],masks[net],taken,target,face,width,spacing,
                             (1.25,2.4,.15)[(trial//4)%3])
            if path:
                taken[net] = path
            else:
                missed.append(net)
        if not PAIR <= taken.keys():
            for name in PAIR:
                taken.pop(name,None)
        tries.append({"count":len(taken), "missing": sorted(records.keys() - taken.keys())})
        if len(taken)>peak:
            peak, exemplar = len(taken), taken
            print(face, width, "trial",trial,"count",peak, "missing",tries[-1]["missing"], flush=True)
        if peak == 11:
            break
    return {"routes": {net: [[LAYERS[l],*grid.world(i,j)] for l,i,j in compact(path)]
                       for net,path in exemplar.items()}, "trials":tries}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--trials", type=int, default=24)
    parser.add_argument("--face", choices=("west","south","east","north"), default="west")
    parser.add_argument("--step", type=float, default=.05)
    parser.add_argument("--width", type=float, default=.20)
    parser.add_argument("--clearance", type=float, default=.20)
    args = parser.parse_args()
    digest = hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest()
    assert digest == DIGEST
    board = p.LoadBoard(str(CHECKPOINT))
    records, removed = launch_records(board)
    fixed = [item for item in board.GetTracks() if uid(item) not in removed]
    # The north-facing boundary also bisects leads of unrelated nets, which
    # remain obstacles. No branch segment is permitted outside the reservation.
    grid = r.Grid(board,BOX,args.step)
    masks = grid_masks(board,fixed,grid,records,args.width,args.clearance)
    search = sequential(grid,records,masks,args.face,args.width,args.clearance,args.trials,3562)
    result = {"sha256":digest,"box_mm":BOX,"face":args.face,"step_mm":args.step,
              "width_mm":args.width,"clearance_mm":args.clearance,
              "launches":records, **search}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")

if __name__ == "__main__":
    main()
