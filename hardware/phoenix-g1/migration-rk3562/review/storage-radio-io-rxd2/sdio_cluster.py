"""Co-place R2012 and R2013 while preserving the D2 and +3V3_IO branches."""
from pathlib import Path
import hashlib
import json
import sys
import tempfile

import pcbnew as pcb

from clock_cluster import LAYER, endpoints, local_geometry, make_track, obstacle, pad, paths
from launch_screen import name, without
from route_open_join import Grid, build, island_cells, pad_poly, route

RAIL_ANCHOR = pcb.VECTOR2I(65800000, 27600000)


def detours(trial, terminal, net):
    grid = Grid(trial, (62.05, 24.5, 66.85, 29.95), .025)
    masks, via, own = build(trial, grid, net, .20, .20, [LAYER], .0762, .50)

    def find(signal, supply):
        masks[LAYER] = base.copy()
        grid.poly_mask(masks[LAYER], pad_poly(supply, LAYER), .301)
        starts = island_cells(grid, [terminal], masks, [LAYER], .0)
        ends = island_cells(grid, [signal], masks, [LAYER], .0)
        if not starts or not ends:
            return []
        nodes, cost = route(masks, via, own, grid, starts, ends, 10, [LAYER])
        if nodes is None or cost > 3.5:
            return []
        steps = [(i, j) for _, i, j in nodes]
        if len(steps) < 2:
            return []
        corners = [steps[0]]
        for a, mid, b in zip(steps, steps[1:], steps[2:]):
            if (mid[0]-a[0], mid[1]-a[1]) != (b[0]-mid[0], b[1]-mid[1]):
                corners.append(mid)
        corners.append(steps[-1])
        vertices = [pcb.VECTOR2I(*(pcb.FromMM(value) for value in grid.world(*cell)))
                    for cell in corners]
        return [make_track(trial, a, b, net) for a, b in zip(vertices, vertices[1:])]

    base = masks[LAYER].copy()
    return find


def poses(trial, part, terminal, courtyards, clear, bounds):
    signal = pad(part, 1)
    supply = pad(part, 2)
    starts = list(endpoints(terminal))
    result = []
    report = {"clear_court": 0, "clear_lands": 0, "signal_pose": 0, "both_legs_pose": 0,
              "extra_grid_signal_pose": 0}
    detour = detours(trial, terminal, signal.GetNetname())
    for angle in range(0, 360, 15):
        part.SetOrientationDegrees(angle)
        for x in range(bounds[0], bounds[1], 50000):
            for y in range(bounds[2], bounds[3], 50000):
                part.SetPosition(pcb.VECTOR2I(x, y))
                body = part.GetCourtyard(LAYER).BBox()
                if any(body.Intersects(other) for other in courtyards):
                    continue
                report["clear_court"] += 1
                if not clear(signal) or not clear(supply):
                    continue
                report["clear_lands"] += 1
                signal_paths = []
                for start in starts:
                    options = paths(trial, start, signal.GetPosition(), signal.GetNetname(), 3500000)
                    signal_paths.extend(way for way in options
                                        if all(clear(t, [obstacle(supply)]) for t in way))
                if not signal_paths:
                    alternative = detour(signal, supply)
                    if alternative and all(clear(t, [obstacle(supply)]) for t in alternative):
                        signal_paths = [alternative]
                        report["extra_grid_signal_pose"] += 1
                if not signal_paths:
                    continue
                report["signal_pose"] += 1
                supply_options = list(paths(trial, supply.GetPosition(), RAIL_ANCHOR, supply.GetNetname(), 3500000))
                for chain in signal_paths:
                    restrictions = [obstacle(item) for item in [signal, *chain]]
                    opts = [way for way in supply_options if all(clear(t, restrictions) for t in way)]
                    if not opts:
                        continue
                    report["both_legs_pose"] += 1
                    rail = min(opts, key=length)
                    result.append((length(chain) + length(rail), angle, x, y, chain, rail))
                    break
    return report, sorted(result, key=lambda row: row[:4])


def length(path):
    return sum(t.GetLength() for t in path)


def placed(part, pose):
    _, angle, x, y, signal, supply = pose
    part.SetOrientationDegrees(angle)
    part.SetPosition(pcb.VECTOR2I(x, y))
    return [*part.Pads(), *signal, *supply]


def description(option):
    def path(items):
        return [{"width_nm": t.GetWidth(), "net": t.GetNetname(),
                 "start_nm": tuple(t.GetStart()), "end_nm": tuple(t.GetEnd())} for t in items]

    return {"center_nm": option[2:4], "angle_deg": option[1], "signal": path(option[4]), "rail": path(option[5])}


def main():
    src = Path(sys.argv[1]).resolve()
    source_sha = hashlib.sha256(src.read_bytes()).hexdigest()
    assert source_sha == "0e53e2d6db129e6a80131e5e06d34a22ea74e3e25eb4090569c2e4f655907cd1"
    baseline = pcb.LoadBoard(str(src))
    baseline.BuildConnectivity()
    parts = [baseline.FindFootprintByReference(ref) for ref in ("R2012", "R2013")]
    pads = [pad(part, terminal) for part in parts for terminal in (1, 2)]
    tracks = {name(t) for q in pads for t in baseline.GetConnectivity().GetConnectedTracks(q)
              if t.GetClass() != "PCB_VIA"}
    removed = tracks | {name(part) for part in parts}
    with tempfile.TemporaryDirectory() as d:
        file = Path(d) / src.name
        file.write_text(without(src, removed))
        trial = pcb.LoadBoard(str(file))
        module = trial.FindFootprintByReference("U25")
        for part in parts:
            if part.GetLayer() != LAYER:
                part.Flip(part.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
        courts, clear = local_geometry(trial)
        box = (63500000, 66150001, 26937500, 29337501)
        d2, d3 = parts
        a_report, a_results = poses(trial, d2, pad(module, 14), courts, clear, box)
        b_report, b_results = poses(trial, d3, pad(module, 15), courts, clear, box)
        matches = []
        for a in a_results[:200]:
            left = placed(d2, a)
            lhs = [obstacle(item) for item in left]
            for b in b_results[:200]:
                right = placed(d3, b)
                if d2.GetCourtyard(LAYER).BBox().Intersects(d3.GetCourtyard(LAYER).BBox()):
                    continue
                if not all(clear(item, lhs) for item in right):
                    continue
                rhs = [obstacle(item) for item in right]
                if not all(clear(item, rhs) for item in left):
                    continue
                matches.append((a[0] + b[0], description(a), description(b)))
    matches.sort(key=lambda row: row[0])
    report = {"source_sha256": source_sha, "R2012": a_report, "R2013": b_report, "removed_tracks": sorted(tracks),
              "match_count": len(matches), "bounds_nm": box, "grid_nm": 50000, "top": matches[:10]}
    Path(sys.argv[2]).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
