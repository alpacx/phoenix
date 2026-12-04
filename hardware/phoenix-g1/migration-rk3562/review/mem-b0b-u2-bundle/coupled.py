"""Route DQS first as an explicit .20/.20 same-layer parallel trunk."""
import argparse
import hashlib
import json
from pathlib import Path
import random

import pcbnew as p

from bundle import (BOX, CHECKPOINT, DIGEST, LAYERS, N, P, compact, grid_masks,
                    launch_records, r, section, solve_one, uid)

PAIR_WIDTH = .20
PAIR_CLEARANCE = .20
SINGLE_WIDTH = .10
SINGLE_CLEARANCE = .10

def pair_sites(grid, face, length, masks):
    endpoints = set(section(grid,face))
    width_steps = round((PAIR_WIDTH+PAIR_CLEARANCE)/grid.g)
    length_steps = round(length/grid.g)
    for lower in sorted(endpoints):
        layer,i,j = lower
        di,dj = (1,0) if face=="west" else (0,-1)
        upper = (layer,i+abs(dj)*width_steps,j+abs(di)*width_steps)
        if upper not in endpoints:
            continue
        first = [(layer,i+di*k,j+dj*k) for k in range(length_steps,-1,-1)]
        _,a,b = upper
        second = [(layer,a+di*k,b+dj*k) for k in range(length_steps,-1,-1)]
        if all(not masks[net][0][point] for net,route in ((N,first),(P,second)) for point in route):
            yield first,second

def route_pair(grid, face, masks, records, branches, order):
    pairs = dict(zip(order,branches))
    taken = {"reserved_partner":pairs[order[1]]}
    for net in order:
        branch = pairs[net]
        start = branch[0]
        boundary = masks[net][0].copy()
        for point in branch[1:]:
            boundary[point] = True
        path = solve_one(grid,records[net],(boundary,masks[net][1]),taken,[start],face,
                         PAIR_WIDTH,PAIR_CLEARANCE,1.1)
        if path is None:
            return {}
        taken[net] = path+branch[1:]
        taken.pop("reserved_partner",None)
    return taken

def step_off(grid, routes, face):
    index = 2 if face=="west" else 1
    a,b = (routes[k][-1] for k in (N,P))
    low,high = sorted((a[index],b[index]))
    return [point for point in section(grid,face)
            if point[0]!=a[0] or not low<point[index]<high]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("face",choices=("west","south"))
    parser.add_argument("output",type=Path)
    parser.add_argument("--length",type=float,default=1.)
    parser.add_argument("--sites",type=int,default=30)
    parser.add_argument("--orders",type=int,default=12)
    parser.add_argument("--prioritize", default="")
    args = parser.parse_args()
    digest = hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest()
    assert digest == DIGEST
    board = p.LoadBoard(str(CHECKPOINT))
    records, removed = launch_records(board)
    fixed = [item for item in board.GetTracks() if uid(item) not in removed]
    grid = r.Grid(board,BOX,.05)
    pair_masks = grid_masks(board,fixed,grid,{k:records[k] for k in (N,P)},PAIR_WIDTH,PAIR_CLEARANCE)
    single_masks = grid_masks(board,fixed,grid,{k:v for k,v in records.items() if k not in (N,P)},
                              SINGLE_WIDTH,SINGLE_CLEARANCE)
    sites = list(pair_sites(grid,args.face,args.length,pair_masks))
    seed = random.Random(3562)
    seed.shuffle(sites)
    best = {}
    attempted = 0
    pair_fits = 0
    best_missing = []
    order_best = []
    best_site = None
    profiles = []
    for site in sites[:args.sites]:
        for order in ((N,P),(P,N)):
            attempted += 1
            pair = route_pair(grid,args.face,pair_masks,records,site,order)
            if not pair:
                continue
            pair_fits += 1
            goals = step_off(grid,pair,args.face)
            for _ in range(args.orders):
                order9 = sorted(single_masks)
                seed.shuffle(order9)
                if args.prioritize:
                    first = "LPDDR4_" + args.prioritize + "_B"
                    order9.remove(first)
                    order9.insert(0,first)
                paths = dict(pair)
                for net in order9:
                    found = solve_one(grid,records[net],single_masks[net],paths,goals,args.face,
                                      SINGLE_WIDTH,SINGLE_CLEARANCE,1.35,
                                      {N:PAIR_WIDTH,P:PAIR_WIDTH})
                    if found:
                        paths[net] = found
                if len(paths)>len(best):
                    best = paths
                    best_missing = sorted(records.keys()-paths.keys())
                    order_best = list(order9)
                    best_site = [list(branch[0]) for branch in site]
                    print(args.face,args.length,len(best),best_missing,flush=True)
                profiles.append({"routing_order":order9,"missing":sorted(records.keys()-paths.keys()),
                                 "count":len(paths),"pair_order":order,
                                 "pair_section_mm":[[LAYERS[l],*grid.world(i,j)]
                                                    for l,i,j in (pair[N][-1],pair[P][-1])]})
                if len(best)==11:
                    break
            if len(best)==11:
                break
        if len(best)==11:
            break
    routes = {net:[[LAYERS[l],*grid.world(i,j)] for l,i,j in compact(path)]
              for net,path in best.items()}
    width_overrides = {net:{str(i):PAIR_WIDTH for i,(a,b) in enumerate(zip(path,path[1:]))
                           if a[0]==b[0] and a[0]!=p.F_Cu}
                       for net,path in routes.items() if net in (N,P)}
    result = {"sha256":digest,"face":args.face,"box_mm":BOX,"launches":records,
              "width_mm":SINGLE_WIDTH,"clearance_mm":SINGLE_CLEARANCE,
              "pair_width_mm":PAIR_WIDTH,"pair_clearance_mm":PAIR_CLEARANCE,
              "width_overrides":width_overrides,"fixed_parallel_length_mm":args.length,
              "sampled_clear_pair_sections":len(sites),"pair_order_trials":attempted,
              "connected_pair_solutions_before_dq":pair_fits,"best_missing":best_missing,
              "best_dq_order":order_best,"best_site":best_site,"coexistence_results":profiles,
              "routes":routes}
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
