"""Screen a north eMMC pull-up bank with package paths searched jointly."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
import tempfile

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
sys.path.insert(0, str(REVIEW.parent / "storage-radio-io-rxd2"))
from launch_screen import Grid, build, island_cells, name, pad, reachable, without

SHA = "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0"
WINDOW = (33.0, .60, 49.5, 13.55)
NORTH = (34.0, 1.0, 47.15, 4.65)
WIDTH = .20
GRID = .025
LEGS = ("U8001.M5", "U8001.K5")
PULLUPS = ("R8002", "R8003")
RESET_RELEASE = {"84b1f29e", "afb4c3cc", "3bdc57fb", "b3add3e0"}


def rectangle(point, bounds):
    x, y = point
    left, top, right, bottom = bounds
    return left <= x <= right and top <= y <= bottom


def frontier(board, endpoint, guard):
    layer = pcb.B_Cu
    g = Grid(board, WINDOW, GRID)
    terminal = pad(board, endpoint)
    masks, vias, own = build(board, g, terminal.GetNetname(), WIDTH, .20, [layer], .0762, guard)
    reached = reachable(g, masks[layer],
                        {(i, j) for _, i, j in island_cells(g, [terminal], masks, [layer], 0)})
    positions = [g.world(i, j) for i, j in reached]
    north = [v for v in positions if rectangle(v, NORTH)]
    landings = sorted(g.world(i, j) for i, j in reached if not vias[i, j])
    return {"package_terminal": endpoint, "back_layer_cells": len(positions),
            "north_strip_back_layer_cells": len(north), "barrel_sites": landings,
            "north_strip_barrel_sites": [site for site in landings if rectangle(site, NORTH)],
            "bounds_mm": ([min(v[0] for v in positions), min(v[1] for v in positions),
                           max(v[0] for v in positions), max(v[1] for v in positions)]
                          if positions else None)}


def footprint_releases(board):
    footprints = [board.FindFootprintByReference(ref) for ref in PULLUPS]
    copper = {name(item) for footprint in footprints for terminal in footprint.Pads()
              for item in board.GetConnectivity().GetConnectedTracks(terminal)
              if item.GetClass() != "PCB_VIA"}
    return {name(fp) for fp in footprints}, copper


def branch_releases(board):
    reset = {name(t) for t in board.GetTracks() if name(t)[:8] in RESET_RELEASE}
    assert len(reset) == len(RESET_RELEASE)
    return reset


def poses(board, ref):
    """Bound the physical sites before considering a single trace."""
    fp = board.FindFootprintByReference(ref)
    footprint_side = fp.GetLayer()
    others = [part.GetCourtyard(footprint_side).BBox() for part in board.GetFootprints()
              if part.GetReference() not in PULLUPS and part.GetLayer() == footprint_side]
    poses = []
    for angle in (0, 90, 180, 270):
        fp.SetOrientationDegrees(angle)
        for x in range(34500000, 46750001, 125000):
            for y in range(1500000, 4200001, 125000):
                fp.SetPosition(pcb.VECTOR2I(x, y))
                bbox = fp.GetCourtyard(footprint_side).BBox()
                corners = [(pcb.ToMM(bbox.GetLeft()), pcb.ToMM(bbox.GetTop())),
                           (pcb.ToMM(bbox.GetRight()), pcb.ToMM(bbox.GetBottom()))]
                if all(rectangle(corner, NORTH) for corner in corners) and not any(
                        bbox.Intersects(other) for other in others):
                    poses.append((x, y, angle, bbox.GetLeft(), bbox.GetTop(), bbox.GetRight(), bbox.GetBottom()))
    return poses


def main():
    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == SHA
    original = pcb.LoadBoard(str(source))
    original.BuildConnectivity()
    parts, leads = footprint_releases(original)
    reset = branch_releases(original)
    result = {"source_sha256": sha, "window_mm": WINDOW, "north_strip_mm": NORTH,
              "north_pullup_placement_grid_mm": .125, "launch_grid_mm": GRID}
    with tempfile.TemporaryDirectory() as temp:
        reports = {}
        for label, release in (("current", set()), ("north_pullups", parts | leads),
                               ("north_pullups_reset_release", parts | leads | reset)):
            path = Path(temp) / (label + ".kicad_pcb")
            path.write_text(without(source, release))
            board = pcb.LoadBoard(str(path))
            rows = []
            for guard in (.35, .50):
                a, b = [frontier(board, key, guard) for key in LEGS]
                overlaps = [(i, j) for i, j in itertools.product(a["barrel_sites"], b["barrel_sites"])
                            if math.dist(i, j) >= .65]
                rows.append({"guard_mm": guard, "cmd": a, "reset": b,
                             "noncoincident_barrel_pairs_before_path_test": len(overlaps),
                             "example_distinct_sites": overlaps[:12]})
            reports[label] = {"released_records": sorted(release), "results": rows}
        result["launch_results"] = reports
    physical = {ref: poses(pcb.LoadBoard(str(source)), ref) for ref in PULLUPS}
    result["courtyard_clear_north_poses"] = {ref: len(items) for ref, items in physical.items()}
    result["north_pose_examples"] = {ref: [row[:3] for row in items[:8]] for ref, items in physical.items()}
    output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
