"""Screen bounded UART surface launches on the adopted checkpoint without saving copper."""
import collections
import hashlib
import itertools
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
from route_open_join import Grid, NAMES, build, find_item, island_cells, p

RUN = ROOT / "migration-rk3562/experiments/phy-power-parallel/runs/c1612-r1503"
BOARD = RUN / "phy-joint.kicad_pcb"
WINDOWS = {
    "U1": ((47.8, 22.2, 51, 25.2), ["U1.Y26", "U1.Y25"]),
    "J3": ((67.7, .5, 70.5, 5.4), ["J3.25", "J3.26"]),
}
GRID = .025
LAYERS = [NAMES[name] for name in ("F", "In2", "In3", "B")]
SURFACE = LAYERS[0]


def surface_launches(board, window, endpoint, width, guard):
    grid = Grid(board, window, GRID)
    pad = find_item(board, endpoint)
    track, via, _ = build(board, grid, pad.GetNetname(), width, .2, LAYERS, .2, guard)
    x0, y0, x1, y1 = window
    edge = np.minimum.reduce([grid.X-x0, grid.Y-y0, x1-grid.X, y1-grid.Y])
    blocked = track[SURFACE] | (edge < width / 2)
    # Reserve 0.225 mm land plus 0.20 mm projection around the via.
    inside = ~via & (edge >= .425)
    external = grid.Y >= 23.275 if endpoint.startswith("U1.") else grid.X >= 68.775
    sites = inside & external
    seeds = [(i, j) for _, i, j in island_cells(grid, [pad], {SURFACE: blocked}, [SURFACE], width / 2)]
    if not seeds:
        return {"surface_cells": 0, "external_sites": []}
    seen = set(seeds)
    queue = collections.deque(seeds)
    while queue:
        i, j = queue.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            a, b = i+di, j+dj
            if (a, b) in seen or not (0 <= a < grid.nx and 0 <= b < grid.ny):
                continue
            if blocked[a, b] or (di and dj and (blocked[a, j] or blocked[i, b])):
                continue
            seen.add((a, b))
            queue.append((a, b))
    return {
        "surface_cells": len(seen),
        "window_geometric_sites": int(inside.sum()),
        "reachable_sites_any_heading": sum(bool(inside[i, j]) for i, j in seen),
        "external_sites": [
            {"xy": grid.world(i, j),
             "exit_layers": [board.GetLayerName(layer) for layer in LAYERS[1:] if not track[layer][i, j]]}
            for i, j in sorted(seen) if sites[i, j]
        ],
    }


def main():
    sha = hashlib.sha256(BOARD.read_bytes()).hexdigest()
    assert sha == "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
    board = p.LoadBoard(str(BOARD))
    results = []
    for width, guard in ((.2, .7), (.10, .7), (.10, 0), (.0762, 0)):
        row = {"track_width_mm": width, "return_guard_mm": guard, "windows": {}}
        for ref, (window, endpoints) in WINDOWS.items():
            tx, rx = [surface_launches(board, window, pad, width, guard) for pad in endpoints]
            pairs = [
                [a["xy"], b["xy"]]
                for a, b in itertools.product(tx["external_sites"], rx["external_sites"])
                if a["exit_layers"] and b["exit_layers"]
                and sum((u-v)**2 for u, v in zip(a["xy"], b["xy"])) >= .65**2
            ]
            row["windows"][ref] = {"xy": window, endpoints[0]: tx, endpoints[1]: rx,
                                    "separated_via_pairs_before_path_conflicts": pairs}
        results.append(row)
    print(json.dumps({"sha256": sha, "grid_mm": GRID, "cases": results}, indent=2))


if __name__ == "__main__":
    main()
