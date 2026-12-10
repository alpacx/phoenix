"""Measure access to a transverse bus corridor and to the first U10 via."""
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as pcb

sys.path.insert(0, str(Path("hardware/phoenix-g1/tools").resolve()))
from route_open_join import Grid, NAMES, build, find_item, island, island_cells, route

board = pcb.LoadBoard(sys.argv[1])
board.BuildConnectivity()
front = NAMES["F"]
layers = [NAMES[name] for name in ("F", "In2", "In3", "B")]
report = {}
for launch, passive in (("U10.B1", "R417.2"), ("U10.A3", "R416.2")):
    report[passive] = {}
    for endpoint, box in ((launch, (59.15, 22.15, 66.8, 23.5)),
                          (passive, (69.8, 22.15, 79.8, 34.8))):
        pad = find_item(board, endpoint)
        grid = Grid(board, box, .025)
        track, via, own = build(board, grid, pad.GetNetname(), .2, .2, layers, .2, .7)
        edge = ((grid.X < box[0] + .1) | (grid.X > box[2] - .1)
                | (grid.Y < box[1] + .1) | (grid.Y > box[3] - .1))
        for mask in track.values():
            mask |= edge
        via |= ((grid.X < box[0] + .425) | (grid.X > box[2] - .425)
                | (grid.Y < box[1] + .425) | (grid.Y > box[3] - .425))
        starts = island_cells(grid, island(board, pad), track, layers, .1)
        targets = {"prima-PTH": (front, ~via & ~track[front], [front])} if endpoint == launch else {
            name: (NAMES[name], (abs(grid.X - 70) < .013) & ~track[NAMES[name]], [front, NAMES[name]])
            for name in ("In2", "In3", "B")
        }
        for name, (layer, mask, allowed) in targets.items():
            cells = [(layer, int(i), int(j)) for i, j in zip(*np.nonzero(mask))]
            path, cost = route(track, via, own, grid, starts, cells, 1.5, allowed) if cells and starts else (None, None)
            report[passive][name] = {
                "sites": len(cells), "reachable": bool(path),
                "endpoint_xy": grid.world(*path[-1][1:]) if path else None,
                "via_xy": [grid.world(*b[1:]) for a, b in zip(path, path[1:]) if a[0] != b[0]] if path else [],
                "cost": round(cost, 3) if path else None,
            }
print(json.dumps(report, indent=2))
