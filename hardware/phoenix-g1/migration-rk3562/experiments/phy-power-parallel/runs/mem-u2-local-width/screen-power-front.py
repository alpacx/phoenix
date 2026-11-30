"""Screen native U2 for front-layer paths to the already-powered 1.1 V group."""
from pathlib import Path
import json
import sys

import pcbnew as p

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "tools"))
from route_open_join import Grid, build, island, island_cells

# KiCad 10 exposes this as GetIsRuleArea in its Python bindings.
p.ZONE.IsRuleArea = p.ZONE.GetIsRuleArea

WINDOW_MM = (25.2, 1.25, 34.8, 16.25)
STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
NET = "+1V1_LPDDR4"
SIDE = [p.F_Cu]
WIDTH_MM = 0.2


def reachable(grid, obstacles, starts):
    seen = {(x, y) for _, x, y in starts}
    pending = list(seen)
    for x, y in pending:
        for dx, dy in STEPS:
            a, b = x + dx, y + dy
            if (a, b) in seen or not (0 <= a < grid.nx and 0 <= b < grid.ny):
                continue
            if obstacles[a, b] or dx and dy and (obstacles[a, y] or obstacles[x, b]):
                continue
            seen.add((a, b))
            pending.append((a, b))
    return seen


def main(source, destination):
    board = p.LoadBoard(source)
    board.BuildConnectivity()
    footprint = board.FindFootprintByReference("U2")
    power = board.FindFootprintByReference("L403").FindPadByNumber("2")
    tracks = {track.m_Uuid.AsString(): track for track in board.GetTracks()}
    power_island = [
        tracks.get(item.m_Uuid.AsString(), item)
        for item in island(board, power) if not isinstance(item, p.ZONE)
    ]
    powered_ids = {item.m_Uuid.AsString() for item in power_island}
    targets = sorted(
        (pad for pad in footprint.Pads()
         if pad.GetNetname() == NET and pad.m_Uuid.AsString() not in powered_ids),
        key=lambda pad: pad.GetNumber(),
    )
    assert len(targets) == 14, [pad.GetNumber() for pad in targets]
    results = []
    for step in (0.025, 0.0125):
        grid = Grid(board, WINDOW_MM, step)
        obstacles, _, _ = build(board, grid, NET, WIDTH_MM, 0.2, SIDE, 0.2)
        dest = island_cells(grid, power_island, obstacles, SIDE, WIDTH_MM / 2)
        powered_contacts = {(x, y) for _, x, y in dest}
        for pad in targets:
            starts = island_cells(grid, [pad], obstacles, SIDE, WIDTH_MM / 2)
            cells = reachable(grid, obstacles[p.F_Cu], starts)
            results.append(dict(grid_mm=step, pad=pad.GetNumber(), reachable=len(cells),
                                powered_contacts=len(cells & powered_contacts)))
    assert all(row["powered_contacts"] == 0 for row in results)
    Path(destination).write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
