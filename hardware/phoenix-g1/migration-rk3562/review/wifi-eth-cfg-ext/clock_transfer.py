"""Measure whether both oscillator terminals can transfer within the Wi-Fi footprint projection."""
from pathlib import Path
import hashlib
import itertools
import json
import math
import sys
import tempfile

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
sys.path.insert(0, str(REVIEW.parent / "storage-radio-io-rxd2"))
from launch_screen import Grid, build, island_cells, lift_vbat_tail, name, pad, reachable, without

SHA = "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0"
PAIR_SPACING_MM = .65


def sites(board, terminal, guard, area):
    layer = pcb.B_Cu
    g = Grid(board, (62.0, 19.0, 72.0, 28.0), .025)
    q = pad(board, terminal)
    masks, vias, own = build(board, g, q.GetNetname(), .2, .2, [layer], .0762, guard)
    reached = reachable(g, masks[layer], {(i, j) for _, i, j in island_cells(g, [q], masks, [layer], 0)})
    all_sites = [g.world(i, j) for i, j in reached if not vias[i, j]]
    projected = [(x, y) for x, y in all_sites
                 if area.Contains(pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y)))]
    return sorted(all_sites), sorted(projected)


def report(board, area):
    runs = []
    for guard in (.35, .50):
        all_i, local_i = sites(board, "U25.10", guard, area)
        all_o, local_o = sites(board, "U25.11", guard, area)
        distances = [math.dist(a, b) for a, b in itertools.product(local_i, local_o)]
        runs.append({"guard_mm": guard, "xin_all_sites": len(all_i), "xout_all_sites": len(all_o),
                     "xin_in_wifi_projection": local_i, "xout_in_wifi_projection": local_o,
                     "largest_local_center_separation_mm": max(distances, default=None),
                     "local_copper_clearance_pair_count": sum(d >= PAIR_SPACING_MM for d in distances)})
    return runs


def main():
    source = Path(sys.argv[1])
    out = Path(sys.argv[2])
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SHA
    board = pcb.LoadBoard(str(source))
    board.BuildConnectivity()
    area = board.FindFootprintByReference("U25").GetCourtyard(pcb.B_Cu).BBox()
    cap = board.FindFootprintByReference("C2002")
    branches = {name(t) for q in cap.Pads() for t in board.GetConnectivity().GetConnectedTracks(q)
                if t.GetClass() != "PCB_VIA" and t.GetNetname() in ("WIFI_VBAT", "GND")}
    remove = lift_vbat_tail(board) | branches | {name(cap)}
    with tempfile.TemporaryDirectory() as path:
        alternate = Path(path) / source.name
        alternate.write_text(without(source, remove))
        trial = pcb.LoadBoard(str(alternate))
        data = {"source_sha256": SHA, "local_window_mm": [62, 19, 72, 28],
                "wifi_projection_mm": [pcb.ToMM(v) for v in (area.GetLeft(), area.GetTop(),
                                                            area.GetRight(), area.GetBottom())],
                "minimum_pair_center_spacing_mm": PAIR_SPACING_MM, "grid_mm": .025,
                "checkpoint": report(board, area),
                "virtual_vbat_branch_release": sorted(remove),
                "after_release": report(trial, area)}
    out.write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
