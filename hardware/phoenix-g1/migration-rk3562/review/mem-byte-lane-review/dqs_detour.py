"""Measure paired In3 doglegs on the saved board, with exact local segment clearances."""
import hashlib
import json
import math
from functools import lru_cache

import dqs_launch as base
import pcbnew as p

STEP = .025
width = .20
copper_clearance = .20
hole_clearance = .25
poses = base.positions
nets = base.n, base.s
rail = base.rail
board = base.board
layer = p.In3_Cu
plane_layer = p.In4_Cu
planes = [
    zone.GetFilledPolysList(plane_layer) for zone in board.Zones()
    if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(plane_layer)
]
assert planes

def segments(path):
    return zip(path, path[1:])

def score(paths, obstacles):
    n, s = [paths[net] for net in nets]
    separation = min(base.segment_distance(a,b,c,d)
                     for a,b in segments(n) for c,d in segments(s))
    out = {}
    for net,path in paths.items():
        total = hidden = continuous = max_hidden = 0.
        obstacles_by_id = {}
        for a,b in segments(path):
            length = math.dist(a,b)
            total += length
            for hit in base.hits((net,a,b,width/2,copper_clearance,hole_clearance),obstacles):
                source = hit["uuid"]
                previous = obstacles_by_id.get(source)
                if previous is None:
                    obstacles_by_id[source] = hit
                else:
                    for field in ("copper_gap_mm","hole_gap_mm"):
                        if hit[field] is not None:
                            previous[field] = min(previous[field],hit[field])
            samples = max(1, math.ceil(length / .020))
            measure = length / samples
            for i in range(samples):
                t = (i+.5)/samples
                xy = [(x+t*(y-x))*1000000 for x,y in zip(a,b)]
                pt = p.VECTOR2I(*map(round,xy))
                if any(poly.Contains(pt) for poly in planes):
                    continuous = 0.
                else:
                    hidden += measure
                    continuous += measure
                    max_hidden = max(max_hidden,continuous)
        out[net] = {"polyline_mm":path,"length_mm":round(total,4),
                    "uncovered_mm":round(hidden,4),
                    "longest_uncovered_run_mm":round(max_hidden,4),
                    "foreign_objects":obstacles_by_id}
    return {"minimum_pair_gap_mm":round(separation-width,4),
            "length_difference_mm":round(abs(out[nets[0]]["length_mm"]-out[nets[1]]["length_mm"]),4),
            "nets":out}

def line_fits(a,b,obstacles):
    xmin,xmax = sorted((a[0],b[0]))
    ymin,ymax = sorted((a[1],b[1]))
    for x,y,r,d,ax,ay,bx,by in obstacles:
        if xmax<ax or xmin>bx or ymax<ay or ymin>by:
            continue
        distance = base.segment_distance(a,b,x,y)
        if distance < max(r,d)-1e-8:
            return False
    return True

def reduced(obstacles):
    rows = []
    for _,a,b,r,d in obstacles:
        copper = r + width/2 + copper_clearance if r else 0
        hole = d + width/2 + hole_clearance if d else 0
        m = max(copper,hole)
        rows.append((a,b,copper,hole,
                     min(a[0],b[0])-m,min(a[1],b[1])-m,max(a[0],b[0])+m,max(a[1],b[1])+m))
    return rows

def shorten(path):
    clean = [path[0]]
    for i in range(1,len(path)-1):
        a,b,c = path[i-1:i+2]
        if abs(base.signed_area(a,b,c)) > 1e-9:
            clean.append(b)
    clean.append(path[-1])
    return clean

def find(side, gate, ymin, ymax, obstacles, *, pitch=.90):
    start = poses[side]
    xs = start[nets[0]][0]
    assert xs == start[nets[1]][0]
    span = round(abs(gate[0]-xs)/STEP)
    sign = 1 if gate[0]>xs else -1
    start_y = sum(start[net][1] for net in nets)/2
    gate_y = gate[1]
    polarity = 1 if start[nets[0]][1]>start[nets[1]][1] else -1
    initial_pitch = abs(start[nets[0]][1]-start[nets[1]][1])
    y_first,y_last = (round(value/STEP) for value in (ymin,ymax))
    target = round(gate_y/STEP)
    assert abs(gate_y-target*STEP)<1e-8
    for_search = reduced(obstacles)
    @lru_cache(maxsize=None)
    def xy(x,y,which):
        center = start_y if x == 0 else y*STEP
        opening = initial_pitch if x == 0 else (.8 if x == span else pitch)
        return (round(xs+sign*x*STEP,6),
                round(center + (polarity if which==0 else -polarity)*opening/2,6))
    states = {(0,round(start_y/STEP)):(0.,None)}
    active = {0:{round(start_y/STEP)}}
    def predecessor_sections(key):
        x0,_ = key
        out=[]
        while states[key][1] is not None and (x0-key[0])*STEP < width+copper_clearance:
            predecessor=states[key][1]
            out.append(([xy(*predecessor,i) for i in (0,1)], [xy(*key,i) for i in (0,1)]))
            key=predecessor
        return out

    for x in range(span):
        for y in sorted(active.get(x,())):
            cost,_ = states[x,y]
            back = predecessor_sections((x,y))
            previous = [xy(x,y,i) for i in (0,1)]
            for dx in (1,2,3,4):
                if x+dx>span:
                    continue
                for dy in range(-2*dx,2*dx+1):
                    next_y = y+dy
                    next_x = x+dx
                    if not y_first<=next_y<=y_last or abs(target-next_y)>2*(span-next_x):
                        continue
                    after = [xy(next_x,next_y,i) for i in (0,1)]
                    if base.segment_distance(previous[0],after[0],previous[1],after[1]) < width + copper_clearance - 1e-8:
                        continue
                    if not all(line_fits(a,b,for_search) for a,b in zip(previous,after)):
                        continue
                    if any(base.segment_distance(previous[i], after[i], aa[1-i], bb[1-i])
                           < width+copper_clearance-1e-8
                           for aa,bb in back for i in (0,1)):
                        continue
                    delta = sum(math.dist(a,b) for a,b in zip(previous,after))
                    total = cost+delta
                    last = states.get((next_x,next_y))
                    if last is None or total < last[0]-1e-10:
                        states[next_x,next_y]=(total,(x,y))
                        active.setdefault(next_x,set()).add(next_y)
    end=(span,target)
    if end not in states:
        return None
    sequence=[]
    key=end
    while key is not None:
        sequence.append(key)
        key=states[key][1]
    return {net:shorten([xy(x,y,i) for x,y in reversed(sequence)])
            for i,net in enumerate(nets)}

def examine(side,gate,ymin,ymax, *, pitch=.90):
    x=poses[side][nets[0]][0]
    fixed=base.near_rectangle(
        base.all_obstacles[layer],min(x,gate[0])-1,ymin-1.6,max(x,gate[0])+1,ymax+1.6)
    row={"gate_mm":gate,"midpoint_y_range_mm":[ymin,ymax],"interior_pitch_mm":pitch}
    for strategy,selected in (
        ("all_existing_objects",fixed),
        ("keep_1v1_and_ground",[k for k in fixed if k[0].GetNetname() in (rail,"GND")]),
        ("keep_1v1_only",[k for k in fixed if k[0].GetNetname()==rail]),
    ):
        paths=find(side,gate,ymin,ymax,selected,pitch=pitch)
        reading=score(paths,fixed) if paths else None
        if reading:
            reading["extra_total_length_vs_direct_mm"] = round(sum(
                row["length_mm"]-math.dist(row["polyline_mm"][0],row["polyline_mm"][-1])
                for row in reading["nets"].values()),4)
            reading["strict_pair_gap_met"] = reading["minimum_pair_gap_mm"] >= .2
            target = next(item for item in fixed if base.uid(item[0])=="ac97cda0-7067-4825-95fa-b18d7d7940da") if side=="U2" else None
            if target:
                _,x,y,r,d=target
                for net,path in paths.items():
                    distance=min(base.segment_distance(a,b,x,y) for a,b in segments(path))
                    reading["nets"][net]["gap_to_target_1v1_via_mm"] = {
                        "uuid":base.uid(target[0]),"xy_mm":x,
                        "copper":round(distance-width/2-r,4),
                        "drill":round(distance-width/2-d,4),
                    }
        row[strategy]=reading
    return row

result={
    "board_sha256":base.digest,"step_mm":STEP,"in3_width_mm":width,
    "obstacle_copper_clearance_mm":copper_clearance,"obstacle_drill_clearance_mm":hole_clearance,
    "results":{
        "U2_original_gate":examine("U2",(30.60,9.875),8.8,14.4),
        "U2_extend_gate":examine("U2",(31.60,9.875),8.8,14.4),
        "U2_extend_and_lift_gate":examine("U2",(31.60,10.15),8.8,14.4),
        "U2_extend_lift_expand_pair":examine("U2",(31.60,10.15),8.8,14.4,pitch=1.05),
        "U1_independent_fixed_existing_vias":examine("U1",(44.40,14.25),13.3,17.1),
        "U1_independent_more_runway":examine("U1",(43.60,14.25),13.3,17.1,pitch=1.05),
    }
}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
