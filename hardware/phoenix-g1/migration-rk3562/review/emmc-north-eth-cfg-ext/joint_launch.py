"""Check both orders of the shared package escape after opening the remote pull-up window."""
from pathlib import Path
import hashlib
import itertools
import json
import math
import sys
import tempfile

import pcbnew as pcb

from north import GRID, SHA, WINDOW, branch_releases, footprint_releases
from launch_screen import Grid, build, island_cells, pad, reachable, without
from route_open_join import route

LAYER = pcb.B_Cu
BARREL_PAIR_SPACING = .65
TRACK_BARREL = .525
TRACK_TRACK = .40


def build_launch(board, ref, bounds, guard):
    g = Grid(board, bounds, GRID)
    land = pad(board, ref)
    track, barrels, own = build(board, g, land.GetNetname(), .20, .20, [LAYER], .0762, guard)
    seeds = island_cells(g, [land], track, [LAYER], 0)
    cells = reachable(g, track[LAYER], {(i, j) for _, i, j in seeds})
    sites = [(g.world(i, j), (LAYER, i, j)) for i, j in cells if not barrels[i, j]]
    return g, track, barrels, own, seeds, sorted(sites)


def nearest_distance(p, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    norm = dx*dx + dy*dy
    t = min(1.0, max(0.0, ((p[0] - start[0])*dx + (p[1] - start[1])*dy) / norm)) if norm else 0
    return math.dist(p, (start[0] + t*dx, start[1] + t*dy))


def path_between(launch, point, masked=None):
    g, track, barrels, own, seeds, sites = launch
    track = track if masked is None else {**track, LAYER: masked}
    start = [seed for seed in seeds if not track[LAYER][seed[1], seed[2]]]
    if track[LAYER][point[1], point[2]] or not start:
        return None
    cells, _ = route(track, barrels, own, g, start, [point], 10, [LAYER])
    if not cells:
        return None
    return [g.world(i, j) for _, i, j in cells]


def pair_after_first(second, first_site, second_site, first_trace):
    a, _ = first_site
    b, next_cell = second_site
    if math.dist(a, b) < BARREL_PAIR_SPACING:
        return None
    edges = list(zip(first_trace, first_trace[1:]))
    if any(nearest_distance(b, start, end) < TRACK_BARREL for start, end in edges):
        return None
    g, track, *_ = second
    taken = track[LAYER].copy()
    g.seg_mask(taken, a, a, TRACK_BARREL)
    for start, end in edges:
        g.seg_mask(taken, start, end, TRACK_TRACK)
    return path_between(second, next_cell, taken)


def checks(board, guard):
    launches = {ref: build_launch(board, ref, WINDOW, guard) for ref in ("U8001.M5", "U8001.K5")}
    checked = []
    for order in itertools.permutations(launches):
        first, second = [launches[ref] for ref in order]
        successful = []
        separated = first_blocked = second_blocked = 0
        for a, b in itertools.product(first[-1], second[-1]):
            if math.dist(a[0], b[0]) < BARREL_PAIR_SPACING:
                continue
            separated += 1
            g, track, *_ = first
            reserve = track[LAYER].copy()
            g.seg_mask(reserve, b[0], b[0], TRACK_BARREL)
            initial = path_between(first, a[1], reserve)
            if initial is None:
                first_blocked += 1
                continue
            path = pair_after_first(second, a, b, initial)
            if path is None:
                second_blocked += 1
                continue
            successful.append({"first_barrel_mm": a[0], "second_barrel_mm": b[0],
                               "first_trace_mm": initial, "second_trace_mm": path})
        checked.append({"first": order[0], "second": order[1],
                        "separated_pairs": separated,
                        "first_trace_blocked_after_reserving_second_barrel": first_blocked,
                        "second_trace_blocked_after_first_trace": second_blocked,
                        "both_paths": successful})
    return {"guard_mm": guard, "sites_by_pin": {key: len(v[-1]) for key, v in launches.items()},
            "order_results": checked}


def main():
    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SHA
    board = pcb.LoadBoard(str(source))
    board.BuildConnectivity()
    parts, leads = footprint_releases(board)
    release = parts | leads | branch_releases(board)
    with tempfile.TemporaryDirectory() as temp:
        variant = Path(temp) / source.name
        variant.write_text(without(source, release))
        optimistic = pcb.LoadBoard(str(variant))
        report = {"source_sha256": SHA, "released_records": sorted(release), "results": [checks(optimistic, guard) for guard in (.35, .50)]}
    output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
