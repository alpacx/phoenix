"""Reproduce one PHY escape ablation from screen-eth-phy-batch13.json.

Run with KiCad 10 Python. One case per invocation keeps the CAD runtime
isolated. A site is a feasible grid center for an ordinary through via in
the routing model. No copper is written.
"""
from collections import deque
import math

import numpy as np
import pcbnew as pcb

import route_open_join as router


def front_reach(board, pad, window, step, guard):
    center = tuple(map(pcb.ToMM, pad.GetPosition()))
    bounds = list(window)
    for index in (0, 1):
        extent = (center[index] - bounds[index]) / step
        bounds[index] = center[index] - step * math.ceil(extent - 1e-9)
    grid = router.Grid(board, bounds, step)
    masks, via_blocked, _ = router.build(
        board, grid, pad.GetNetname(), .2, .2, [pcb.F_Cu], .2, guard,
    )
    blocked = masks[pcb.F_Cu]
    sources = router.island_cells(grid, [pad], masks, [pcb.F_Cu], .1)
    visited = np.zeros_like(blocked)
    queue = deque()
    for _, i, j in sources:
        visited[i, j] = True
        queue.append((i, j))
    neighbors = ((0, 1), (0, -1), (1, 0), (-1, 0),
                 (1, 1), (-1, 1), (1, -1), (-1, -1))
    while queue:
        i, j = queue.popleft()
        for di, dj in neighbors:
            x, y = i + di, j + dj
            if (not (0 <= x < grid.nx and 0 <= y < grid.ny)
                    or visited[x, y] or blocked[x, y]):
                continue
            if di and dj and (blocked[x, j] or blocked[i, y]):
                continue
            visited[x, y] = True
            queue.append((x, y))
    sites = [grid.world(*ij) for ij in np.argwhere(visited & ~via_blocked)]
    sites.sort(key=lambda point: math.dist(point, center))
    return {
        "net": pad.GetNetname(),
        "center": center,
        "front_cells": int(visited.sum()),
        "via_cells": len(sites),
        "nearest_sites": sites,
        "via_box_mm": ([[round(criterion(point[i] for point in sites), 3) for i in (0, 1)]
                        for criterion in (min, max)] if sites else None),
    }
