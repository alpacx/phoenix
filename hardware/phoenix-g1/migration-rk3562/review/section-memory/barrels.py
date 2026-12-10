"""Measure off-pad drilling and retained landing layers on reloaded copper."""
import json
from pathlib import Path
import sys

import pcbnew as p

from screen import ALL_COPPER, uid


def edge_distance(shape, point):
    lower, upper = 0, 1000000
    if not shape.Collide(point, upper):
        return None
    while lower < upper:
        middle = (lower + upper) // 2
        if shape.Collide(point, middle):
            upper = middle
        else:
            lower = middle + 1
    return lower


def main(parent, candidate):
    old = p.LoadBoard(str(parent))
    board = p.LoadBoard(str(candidate))
    board.BuildConnectivity()
    old_ids = {uid(t) for t in old.GetTracks()}
    tracks = list(board.GetTracks())
    pads = [q for fp in board.GetFootprints() for q in fp.Pads()]
    reports = []
    for via in tracks:
        if uid(via) in old_ids or not isinstance(via, p.PCB_VIA):
            continue
        xy = via.GetPosition()
        radius = via.GetDrillValue() // 2
        pad_gaps, hole_gaps = [], []
        for obj in [*pads, *tracks]:
            if uid(obj) == uid(via) or not all(
                    abs(a - b) <= 2000000 for a, b in zip(xy, obj.GetPosition())):
                continue
            if isinstance(obj, p.PAD):
                for layer in ALL_COPPER:
                    if obj.IsOnLayer(layer) and obj.FlashLayer(layer):
                        distance = edge_distance(obj.GetEffectiveShape(layer), xy)
                        if distance is not None:
                            ref = obj.GetParentFootprint().GetReference() + "." + obj.GetNumber()
                            pad_gaps.append((distance - radius, ref, board.GetLayerName(layer),
                                             obj.GetNetCode() != via.GetNetCode()))
            if isinstance(obj, p.PCB_VIA) or isinstance(obj, p.PAD) and obj.HasHole():
                distance = edge_distance(obj.GetEffectiveHoleShape(), xy)
                if distance is not None:
                    hole_gaps.append((distance - radius, uid(obj)))
        # Every adjacent via/pad was examined above. Report the nearest measured gaps.
        land_gap, land, layer, _ = min(pad_gaps)
        foreign_gap, foreign_pad, _, _ = min(row for row in pad_gaps if row[3])
        drill_gap, drill = min(hole_gaps)
        assert land_gap > 0 and min(drill_gap, foreign_gap) >= 250000
        reports.append({"uuid": uid(via), "xy_mm": [p.ToMM(x) for x in xy],
                        "nearest_hole_gap_mm": p.ToMM(drill_gap), "nearest_hole_uuid": drill,
                        "nearest_pad_gap_mm": p.ToMM(land_gap), "nearest_pad": land,
                        "nearest_pad_layer": layer, "nearest_foreign_pad_gap_mm": p.ToMM(foreign_gap),
                        "nearest_foreign_pad": foreign_pad,
                        "flashed_layers": [board.GetLayerName(l) for l in ALL_COPPER if via.FlashLayer(l)]})
    print(json.dumps(sorted(reports, key=lambda row: row["xy_mm"][1]), indent=2))


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
