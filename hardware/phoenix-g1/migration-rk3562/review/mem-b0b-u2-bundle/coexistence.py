"""Attribute a failed last DQ/DM escape to the competing launch geometries."""
from itertools import combinations
import json
from pathlib import Path
import sys

import pcbnew as p

from bundle import (BOX, CHECKPOINT, LAYERS, N, P, compact, grid_masks, launch_records,
                    r, solve_one, uid)
from coupled import PAIR_WIDTH, SINGLE_CLEARANCE, SINGLE_WIDTH, step_off


def perturb(board, source):
    data = json.loads(source.read_text())
    records, removed = launch_records(board)
    fixed = [item for item in board.GetTracks() if uid(item) not in removed]
    grid = r.Grid(board,BOX,.05)
    locked = {net:[(LAYERS.index(l),*grid.cell(x,y)) for l,x,y in path]
              for net,path in data["routes"].items()}
    assert set(locked) >= {N,P}
    axis = 2 if data["face"]=="west" else 1
    sequence = {board.GetLayerName(layer):[net for _,net in sorted(
        (path[-1][axis],net) for net,path in locked.items() if path[-1][0]==li)]
        for li,layer in enumerate(LAYERS) if li}
    # The masks built around each compact segment are the same as those built
    # from its lattice steps. The native source remains unchanged.
    goals = step_off(grid,locked,data["face"])
    missing = {net:records[net] for net in data["best_missing"]}
    masks = grid_masks(board,fixed,grid,missing,SINGLE_WIDTH,SINGLE_CLEARANCE)
    probes = {}
    for net in missing:
        row = {}
        def try_without(omitted):
            allowed = {strand:path for strand,path in locked.items() if strand not in omitted}
            path = solve_one(grid,records[net],masks[net],allowed,goals,data["face"],
                             SINGLE_WIDTH,SINGLE_CLEARANCE,1.35,
                             {N:PAIR_WIDTH,P:PAIR_WIDTH})
            row["+ ".join(omitted) if omitted else "all_kept"] = None if not path else {
                "end": [board.GetLayerName(LAYERS[path[-1][0]]),*grid.world(*path[-1][1:])],
                "path": [[board.GetLayerName(LAYERS[l]),*grid.world(i,j)]
                         for l,i,j in compact(path)],
            }
            return path is not None

        try_without(())
        singles = sorted(locked.keys()-{N,P})
        for size in (1,2):
            unlocked = [try_without(omitted) for omitted in combinations(singles,size)]
            if any(unlocked):
                break
        try_without((N,P))
        try_without(tuple(sorted(locked)))
        probes[net] = row
    ends = {}
    for net,path in locked.items():
        node = path[-1]
        ends[net] = [board.GetLayerName(LAYERS[node[0]]),*grid.world(*node[1:])]
    return {"source":source.name,"exit_sequence":sequence,"exits":ends,"missing_probes":probes}

def main():
    board = p.LoadBoard(str(CHECKPOINT))
    output,*sources = map(Path,sys.argv[1:])
    result = [perturb(board,path) for path in sources]
    output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
