"""Measure necessary shared capacity and reference on sampled sections."""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pcbnew as p

from bundle import (BOX, CHECKPOINT, GUARD, LAYERS, REFERENCE, SPACING, grid_masks,
                    launch_records, r, section, uid, xy)

COPPER_NAMES = {p.F_Cu:"F.Cu", p.In2_Cu:"In2.Cu", p.In3_Cu:"In3.Cu"}

def polysets(board, layer):
    return [zone.GetFilledPolysList(layer) for zone in board.Zones()
            if zone.GetNetname()=="GND" and zone.HasFilledPolysForLayer(layer)]

def ref_at(planes, pt):
    vector = p.VECTOR2I(*(p.FromMM(float(v)) for v in pt))
    return any(zone.Contains(vector) for zone in planes)

def pack(points, pitch):
    picked = []
    for value in points:
        if not picked or value-picked[-1] >= pitch-1e-8:
            picked.append(value)
    return picked

def runs(points, grid):
    groups = []
    for at in points:
        if not groups or at-groups[-1][-1] > grid.g*1.001:
            groups.append([])
        groups[-1].append(at)
    return [[round(at[0],4),round(at[-1],4)] for at in groups]

def compare_cut(board, fixed, grid, records, width, clearance):
    masks = grid_masks(board, fixed, grid, records, width, clearance)
    track = np.logical_and.reduce([item[0] for item in masks.values()])
    section_data = {}
    ground = {l:polysets(board,l) for l in REFERENCE.values()}
    for face in ("west","south","east","north"):
        number = 1 if face in ("west","east") else 0
        layers = {}
        for li in (1,2):
            candidates = [(i,j) for l,i,j in section(grid,face) if l==li and not track[l,i,j]]
            free = [grid.world(i,j)[number] for i,j in candidates]
            covered = [grid.world(i,j)[number] for i,j in candidates
                       if ref_at(ground[REFERENCE[LAYERS[li]]],grid.world(i,j))]
            layers[COPPER_NAMES[LAYERS[li]]] = {
                "free_intervals_mm": runs(free,grid),
                "free_center_count": len(free),
                "width_plus_clearance_mm": width+clearance,
                "discrete_capacity":len(pack(free,width+clearance)),
                "baseline_reference_center_count": len(covered),
                "with_baseline_reference_discrete_capacity":len(pack(covered,width+clearance)),
            }
        section_data[face] = layers
    return section_data

def paths_audit(board, raw):
    planes = {l:polysets(board,l) for l in REFERENCE.values()}
    routes = {}
    for net,path in raw["routes"].items():
        spans = []
        total_length, missing, outside_via = 0., 0., 0.
        via, = [a[1:] for a,b in zip(path,path[1:]) if a[0]!=b[0]]
        for first, last in zip(path,path[1:]):
            layer = first[0]
            if layer != last[0]:
                continue
            start, end = first[1:],last[1:]
            length = math.dist(start,end)
            if not length:
                continue
            count = math.ceil(length/.025)
            total_length += length
            holes = 0
            for index in range(count):
                fraction = (index+.5)/count
                pt = [a+(b-a)*fraction for a,b in zip(start,end)]
                if not ref_at(planes[REFERENCE[layer]],pt):
                    holes += 1
                    if math.dist(pt,via)>GUARD:
                        outside_via += length/count
            if holes:
                missing += holes*length/count
                spans.append({"from": start,"to":end,"layer":COPPER_NAMES[layer],
                              "gap_mm":round(holes*length/count,6)})
        routes[net] = {"total_mm":round(total_length,6),"ref_missing_mm":round(missing,6),
                       "ref_missing_outside_own_via_guard_mm":round(outside_via,6),
                       "ref_missing_spans":spans}
    return routes

def main():
    directory = Path(sys.argv[1])
    board = p.LoadBoard(str(CHECKPOINT))
    records, removed = launch_records(board)
    fixed = [item for item in board.GetTracks() if uid(item) not in removed]
    grid = r.Grid(board,BOX,.025)
    results = {"grid_mm":grid.g,"sections":{},"best_route_baseline_references":{}}
    for size,spacing in ((.20,.20),(.15,.125),(.0762,.0762)):
        results["sections"][str((size,spacing))] = compare_cut(board,fixed,grid,records,size,spacing)
    for scratch in sys.argv[2:]:
        data = json.loads(Path(scratch).read_text())
        results["best_route_baseline_references"][Path(scratch).stem] = paths_audit(board,data)
    directory.write_text(json.dumps(results,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
