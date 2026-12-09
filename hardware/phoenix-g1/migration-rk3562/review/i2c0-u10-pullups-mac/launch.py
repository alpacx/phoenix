"""Measure U10 launch access using the repository's existing copper masks."""
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as p

sys.path.insert(0, str(Path("hardware/phoenix-g1/tools").resolve()))
from route_open_join import Grid, NAMES, build, find_item, island_cells, route

board = p.LoadBoard(sys.argv[1])
layers = [NAMES[name] for name in ("F", "In2", "In3", "B")]
for name in ("U10.B1", "U10.A3"):
    pad = find_item(board, name)
    g = Grid(board, (59, 22, 66.4, 24), .025)
    track, via, own = build(board, g, pad.GetNetname(), .2, .2, layers, .2, float(sys.argv[2]))
    track_border = (g.X < 59.1) | (g.Y < 22.1) | (g.Y >= 23.9)
    via_border = (g.X < 59.5) | (g.Y < 22.5) | (g.Y >= 23.5)
    for mask in track.values():
        mask |= track_border
    via |= via_border
    starts = island_cells(g, [pad], track, layers, .1)
    transition = [(layers[0], int(i), int(j)) for i, j in zip(*np.nonzero(~via & ~track[layers[0]]))]
    east = [(layers[0], int(i), int(j)) for i, j in zip(*np.nonzero((g.X >= 66.25) & ~track[layers[0]]))]
    results = {}
    for kind, targets in (("through_via", transition), ("east_edge", east)):
        path, _ = route(track, via, own, g, starts, targets, 1.5, [layers[0]]) if targets else (None, None)
        results[kind] = {"sites": len(targets), "reachable": bool(path),
                         "point_mm": g.world(*path[-1][1:]) if path else None}
    print(json.dumps({"pad": name, "grid_mm": g.g, "entry_sites": len(starts), **results}))
