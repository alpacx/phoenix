"""Re-run the east search only after screening the filled GND and launch feed."""
import argparse
import hashlib
import json
import math
import random
from pathlib import Path

import numpy as np
import pcbnew as p

from bundle import (BOX, CHECKPOINT, DIGEST, GUARD, LAYERS, N, P, REFERENCE, compact,
                    grid_masks, launch_records, r, section, solve_one, uid, xy)
from coupled import PAIR_CLEARANCE, PAIR_WIDTH, SINGLE_CLEARANCE, SINGLE_WIDTH
from sections import polysets, ref_at

EXIT_X = 28.70
STEP = .05
CHECK_STEP = .0125
PAIR = {N, P}
LAYER_NAME = {p.In2_Cu: "In2.Cu", p.In3_Cu: "In3.Cu", p.F_Cu: "F.Cu"}


def reference_geometry(board):
    sets = {layer:polysets(board,layer) for layer in REFERENCE.values()}
    return [sets[REFERENCE[layer]] for layer in LAYERS]


def samples(a,b,width):
    length = math.dist(a,b)
    if not length:
        return
    nx,ny = ((a[1]-b[1])/length,(b[0]-a[0])/length)
    count = math.ceil(length/CHECK_STEP)
    for k in range(count):
        fraction = (k+.5)/count
        center = [start+(stop-start)*fraction for start,stop in zip(a,b)]
        edge = [[center[0]+nx*delta,center[1]+ny*delta] for delta in (-width/2,width/2)]
        yield center,[center,*edge],length/count


def return_path(grid, path, refs, net, records):
    points = [[layer,*grid.world(i,j)] for layer,i,j in compact(path)]
    points[0][1:] = records[net]["pad_xy"]
    own_via, = [a[1:] for a,b in zip(points,points[1:]) if a[0]!=b[0]]
    out = {"via_xy_mm":own_via,"missing_in_own_guard_mm":0.,
           "missing_outside_own_guard_mm":0.,"longest_gap_outside_own_guard_mm":0.}
    running = 0.
    for a,b in zip(points,points[1:]):
        if a[0]!=b[0]:
            continue
        width = .10 if a[0]==0 else PAIR_WIDTH
        for center,projections,distance in samples(a[1:],b[1:],width):
            uncovered = [pt for pt in projections if not ref_at(refs[a[0]],pt)]
            outside = any(math.dist(pt,own_via)>GUARD+1e-8 for pt in uncovered)
            if outside:
                running += distance
                out["missing_outside_own_guard_mm"] += distance
                out["longest_gap_outside_own_guard_mm"] = max(out["longest_gap_outside_own_guard_mm"],running)
            else:
                running = 0.
                if uncovered:
                    out["missing_in_own_guard_mm"] += distance
    return {key:round(value,6) if isinstance(value,float) else value for key,value in out.items()}


def possible_sections(grid,masks,refs,min_length):
    pitch_steps = round((PAIR_WIDTH+PAIR_CLEARANCE)/grid.g)
    i = grid.cell(EXIT_X,BOX[1])[0]
    endpoints = set(section(grid,"east"))
    geometry = []
    sections = []
    for layer,_,j in sorted(endpoints):
        if (layer,i,j+pitch_steps) not in endpoints:
            continue
        y1 = grid.world(i,j)[1]
        y2 = grid.world(i,j+pitch_steps)[1]
        free_length = 0.
        reference_length = 0.
        first_ref_gap = None
        for a in range(i,-1,-1):
            if any(masks[net][0][layer,a,row] for net in PAIR for row in (j,j+pitch_steps)):
                break
            free_length = (i-a)*grid.g
        # The projected corridor is tested over the whole .20 mm strip in
        # 12.5 um steps. End slices are included and tested over the same width.
        for k in range(round(free_length/CHECK_STEP)+1):
            x = EXIT_X-k*CHECK_STEP
            failed = [[round(x,4),round(y+dy,4)] for y in (y1,y2) for dy in (-.10,0.,.10)
                      if not ref_at(refs[layer],(x,y+dy))]
            if failed:
                first_ref_gap = failed
                break
            reference_length = k*CHECK_STEP
        if free_length>=min_length-1e-8:
            geometry.append({"layer":LAYER_NAME[LAYERS[layer]],"y_mm":[y1,y2],
                             "clear_copper_mm":round(free_length,4),
                             "continuous_filled_ground_mm":round(reference_length,4),
                             "first_reference_miss_xy_mm":first_ref_gap})
        spans = {round(min_length/grid.g)}
        longest = math.floor((reference_length+1e-9)/grid.g)
        spans.update(round(length/grid.g) for length in (.8,1.0,1.2,1.4) if length<=reference_length)
        if longest>=round(min_length/grid.g):
            spans.add(longest)
        for span in sorted(spans,reverse=True):
            if span*grid.g > reference_length+1e-8:
                continue
            sections.append(([(layer,k,j) for k in range(i-span,i+1)],
                             [(layer,k,j+pitch_steps) for k in range(i-span,i+1)]))
    return geometry,sections


def reference_masks(grid, refs):
    blocked = np.zeros((3,*grid.X.shape),bool)
    for layer in range(3):
        for i,j in np.ndindex(grid.X.shape):
            blocked[layer,i,j] = not ref_at(refs[layer],grid.world(i,j))
    return blocked


def fixed_via_options(grid, info, track, via, layer, objective):
    old = grid.cell(*info["via_xy"])
    sites = [(int(i),int(j)) for i,j in zip(*np.nonzero(~via & ~track[0] & ~track[layer]))]
    sites.sort(key=lambda pos: math.dist(grid.world(*pos),info["pad_xy"]) +
               math.dist(grid.world(*pos),grid.world(*objective[1:])))
    return [old]+[pos for pos in sites if pos!=old]


def solve_feed(grid, info, masks, blocked_ref, refs, taken, branch, net, records, via_limit):
    raw_track,raw_via = masks
    layer = branch[0][0]
    fixed = raw_track.copy()
    fixed[3-layer] = True
    for point in branch[1:]:
        fixed[point] = True
    attempts = []
    for i,j in fixed_via_options(grid,info,fixed,raw_via,layer,branch[0])[:via_limit]:
        disk = np.hypot(grid.X-grid.world(i,j)[0],grid.Y-grid.world(i,j)[1]) <= GUARD+1e-8
        mask = fixed | (blocked_ref & ~disk)
        via = np.ones_like(raw_via)
        via[i,j] = raw_via[i,j]
        keep_old = (i,j)==grid.cell(*info["via_xy"])
        route = solve_one(grid,info,(mask,via),taken,[branch[0]],"east",
                          PAIR_WIDTH,PAIR_CLEARANCE,1.1,original=keep_old)
        if not route:
            continue
        route += branch[1:]
        check = return_path(grid,route,refs,net,records)
        attempts.append(check)
        if not check["missing_outside_own_guard_mm"]:
            return route,attempts
    return None,attempts


def singles(grid, records, masks, placed, orders, rng):
    ends = [placed[n][-1] for n in (N,P)]
    l,i,j = ends[0]
    bottom,top = sorted((j,ends[1][2]))
    goals = [point for point in section(grid,"east")
             if point[0]!=l or not bottom<point[2]<top]
    for _ in range(orders):
        order = sorted(masks)
        rng.shuffle(order)
        routes = dict(placed)
        for net in order:
            path = solve_one(grid,records[net],masks[net],routes,goals,"east",SINGLE_WIDTH,
                             SINGLE_CLEARANCE,1.35,{N:PAIR_WIDTH,P:PAIR_WIDTH})
            if path:
                routes[net] = path
        yield routes,order


def export_routes(grid, raw_routes):
    return {net:[[LAYERS[l],*grid.world(i,j)] for l,i,j in compact(path)]
            for net,path in raw_routes.items()}


def save_witness(output,index,digest,records,paths):
    overrides = {net:{str(i):PAIR_WIDTH for i,(a,b) in enumerate(zip(path,path[1:]))
                      if a[0]==b[0] and a[0]!=p.F_Cu}
                 for net,path in paths.items() if net in PAIR}
    witness = {"sha256":digest,"face":"east","box_mm":BOX,"launches":records,
               "width_mm":SINGLE_WIDTH,"clearance_mm":SINGLE_CLEARANCE,
               "routes":paths,"width_overrides":overrides}
    output.with_name(f"{output.stem}-witness-{index}.json").write_text(
        json.dumps(witness,indent=2,sort_keys=True)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--min-length",type=float,default=.6)
    parser.add_argument("--sites",type=int,default=60)
    parser.add_argument("--vias",type=int,default=8)
    parser.add_argument("--orders",type=int,default=4)
    parser.add_argument("--reference-board",type=Path)
    parser.add_argument("--halt",action="store_true")
    parser.add_argument("--layer",choices=("In2.Cu","In3.Cu"))
    args = parser.parse_args()
    digest = hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest()
    assert digest==DIGEST
    board = p.LoadBoard(str(CHECKPOINT))
    records,removed = launch_records(board)
    fixed = [item for item in board.GetTracks() if uid(item) not in removed]
    grid = r.Grid(board,BOX,STEP)
    reference = p.LoadBoard(str(args.reference_board)) if args.reference_board else board
    refs = reference_geometry(reference)
    blocked = reference_masks(grid,refs)
    pair_masks = grid_masks(board,fixed,grid,{k:records[k] for k in PAIR},PAIR_WIDTH,PAIR_CLEARANCE)
    single_masks = grid_masks(board,fixed,grid,{k:v for k,v in records.items() if k not in PAIR},
                             SINGLE_WIDTH,SINGLE_CLEARANCE)
    raw_sections,sites = possible_sections(grid,pair_masks,refs,args.min_length)
    rng = random.Random(3562)
    site_families = {l:[item for item in sites if item[0][0][0]==l] for l in (1,2)}
    for rows in site_families.values():
        rows.sort(key=lambda route: (-len(route[0]),abs(grid.world(*route[0][0][1:])[1]-13.3)))
    results = []
    best = {}
    counts = {LAYER_NAME[LAYERS[l]]:{"sections_ground_pass":len(rows),"sections_tested":0,
                                     "dqs_pairs_pass":0,"dq_orders":0,"best_count":0}
              for l,rows in site_families.items()}
    for layer,rows in site_families.items():
        name = LAYER_NAME[LAYERS[layer]]
        if args.layer and name!=args.layer:
            continue
        for paths in rows[:args.sites]:
            counts[name]["sections_tested"] += 1
            for order in ((N,P),(P,N)):
                branches = dict(zip(order,paths))
                row = {"layer":name,"parallel_mm":round((len(paths[0])-1)*grid.g,6),
                       "exit_y_mm":[grid.world(*path[-1][1:])[1] for path in paths],
                       "polarity_order":order,"feed_attempts":{},"best_route_count":0}
                place = {"reserved_pair_branch":branches[order[1]]}
                for net in order:
                    path,probes = solve_feed(grid,records[net],pair_masks[net],blocked,refs,
                                             place,branches[net],net,records,args.vias)
                    row["feed_attempts"][net] = probes
                    if not path:
                        break
                    place[net] = path
                    place.pop("reserved_pair_branch",None)
                if set(place)==PAIR:
                    counts[name]["dqs_pairs_pass"] += 1
                    for routes,seq in singles(grid,records,single_masks,place,args.orders,rng):
                        counts[name]["dq_orders"] += 1
                        if len(routes)>row["best_route_count"]:
                            row["best_route_count"] = len(routes)
                            row["best_dq_order"] = seq
                            row["missing"] = sorted(records.keys()-routes.keys())
                        if len(routes)>counts[name]["best_count"]:
                            counts[name]["best_count"] = len(routes)
                            best[name] = routes
                            print(name,len(routes),row["parallel_mm"],row["missing"],flush=True)
                        if len(routes)==11:
                            row["geometry_11"] = export_routes(grid,routes)
                            save_witness(args.output,len(results),digest,records,row["geometry_11"])
                            break
                results.append(row)
                if args.halt and "geometry_11" in row:
                    break
            if args.halt and row.get("geometry_11"):
                break
    data = {"sha256":digest,"face":"east","box_mm":BOX,"launches":records,
            "reference_board":str(args.reference_board.name) if args.reference_board else "baseline",
            "raster_step_mm":STEP,"reference_sample_step_mm":CHECK_STEP,
            "width_mm":SINGLE_WIDTH,"clearance_mm":SINGLE_CLEARANCE,
            "native_plane_screen_sections":raw_sections,"counts":counts,"runs":results,
            "best_by_layer":{name:export_routes(grid,paths) for name,paths in best.items()}}
    args.output.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
