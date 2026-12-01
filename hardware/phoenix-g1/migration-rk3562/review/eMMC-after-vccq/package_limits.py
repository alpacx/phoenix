"""Measure the package-only limits of the isolated eMMC BGA lands."""
from pathlib import Path
import math
import json
import sys

import pcbnew as pcb

DIAMETER = .25
PITCH = .50
WIDTH = .20
CLEARANCE = .20
VIA_DIAMETER = .45
OFF_PAD_MARGIN = .05


def point(item):
    return tuple(pcb.ToMM(v) for v in item.GetPosition())


def four_neighbours(part, source):
    x, y = point(source)
    offsets = [(PITCH, 0), (0, PITCH), (-PITCH, 0), (0, -PITCH)]
    result = []
    for dx, dy in offsets:
        pad = next((p for p in part.Pads() if math.dist(point(p), (x + dx, y + dy)) < .000001), None)
        if pad is None:
            result.append({"pad": None, "net": None, "position_mm": (x + dx, y + dy)})
            continue
        assert pad.GetShape() == pcb.PAD_SHAPE_CIRCLE
        assert pcb.ToMM(pad.GetSize().x) == pcb.ToMM(pad.GetSize().y) == DIAMETER
        result.append({"pad": pad.GetNumber(), "net": pad.GetNetname(), "position_mm": point(pad)})
    return result


def main():
    source = Path(sys.argv[1])
    board = pcb.LoadBoard(str(source))
    part = board.FindFootprintByReference("U8001")
    targets = ("C2", "C6", "C4", "N2", "N5")
    rows = []
    incomplete_rings = []
    track_radius = DIAMETER / 2 + WIDTH / 2 + CLEARANCE
    cover = (PITCH - math.sqrt(2 * track_radius**2 - PITCH**2)) / math.sqrt(2)
    via_inner = VIA_DIAMETER / 2 + DIAMETER / 2 + OFF_PAD_MARGIN
    for target in targets:
        pad = part.FindPadByNumber(target)
        assert pad.GetShape() == pcb.PAD_SHAPE_CIRCLE
        assert pcb.ToMM(pad.GetSize().x) == pcb.ToMM(pad.GetSize().y) == DIAMETER
        neighbors = four_neighbours(part, pad)
        assert all(pad.GetNetname() != item["net"] for item in neighbors), target
        table = rows if all(item["pad"] is not None for item in neighbors) else incomplete_rings
        table.append({"pin": target, "net": pad.GetNetname(), "position_mm": point(pad),
                      "adjacent_physical_lands": neighbors})
    u1 = board.FindFootprintByReference("U1").GetCourtyard(pcb.F_Cu).BBox()
    clk = board.FindFootprintByReference("R8004").FindPadByNumber("2")
    result = {"pitch_mm": PITCH, "land_diameter_mm": DIAMETER,
              "track_width_mm": WIDTH, "clearance_mm": CLEARANCE,
              "max_diagonal_track_width_mm": PITCH*math.sqrt(2)-DIAMETER-2*CLEARANCE,
              "max_radial_centerline_excursion_mm": cover,
              "minimum_off_pad_via_center_distance_mm": via_inner,
              "enclosed_lands": rows, "incomplete_rings": incomplete_rings,
              "R8004.2_in_projected_U1_courtyard": u1.Contains(clk.GetPosition()),
              "R8004.2_position_mm": point(clk)}
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
