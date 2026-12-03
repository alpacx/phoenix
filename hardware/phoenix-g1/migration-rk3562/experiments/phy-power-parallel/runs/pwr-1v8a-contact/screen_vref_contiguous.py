"""Measure C413 placement beside U4 with all neighboring footprints fixed."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import pcbnew as pcb

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "tools"))
from screen_batch13_pmic_toes import screen

source = Path(sys.argv[1])
board = pcb.LoadBoard(str(source))
part = board.FindFootprintByReference("C413")
via_layer = pcb.F_Cu
window = pcb.BOX2I(pcb.VECTOR2I(63000000, 5550000), pcb.VECTOR2I(5600000, 5100000))
courtyards = [(f.GetReference(), f.GetCourtyard(via_layer)) for f in board.GetFootprints()
              if f != part and f.GetLayer() == via_layer
              and f.GetCourtyard(via_layer).BBox().Intersects(window)]
obstacles = [(item.GetNetCode(), item.GetEffectiveShape(via_layer))
             for item in (*board.GetTracks(), *(q for f in board.GetFootprints() if f != part for q in f.Pads()))
             if item.IsOnLayer(via_layer) and item.GetBoundingBox().Intersects(window)]
results = {}
for angle in (90, 270):
    part.SetOrientationDegrees(angle)
    mechanical, clear, blockers = 0, [], Counter()
    for x in range(64500000, 67400001, 25000):
        for y in range(6450000, 8875001, 25000):
            part.SetPosition(pcb.VECTOR2I(x, y))
            courtyard = part.GetCourtyard(via_layer)
            collisions = [name for name, other in courtyards if courtyard.Collide(other)]
            if collisions:
                blockers.update(collisions)
                continue
            mechanical += 1
            if any(pad.GetEffectiveShape(via_layer).Collide(shape, 199999)
                   for pad in part.Pads() for net, shape in obstacles if net != pad.GetNetCode()):
                continue
            clear.append([x, y])
    results[angle] = {"tested": 117 * 98, "courtyard_clear": mechanical,
                      "courtyard_blockers": blockers, "pad_clear_positions_nm": clear}

f = board.FindFootprintByReference
upper = f("C415").GetCourtyard(via_layer).BBox()
low_cap = f("C414").GetCourtyard(via_layer).BBox()
lower = f("L403").GetCourtyard(via_layer).BBox()
left = f("U4").GetCourtyard(via_layer).BBox()
right = f("C424").GetCourtyard(via_layer).BBox()
c = part.GetCourtyard(via_layer).BBox()
print(json.dumps({
    "board_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "results_by_angle": results,
    "local_vcca_1v8_route": {
        "from": "U4.3", "to": "R1504.2",
        "toe_screen_200um_track": screen(
            board, f("U4").FindPadByNumber("3"),
            [*board.GetTracks(), *(q for fp in board.GetFootprints() for q in fp.Pads())], 200000),
    },
    "c413_courtyard_size_nm": list(c.GetSize()),
    "opposing_courtyard_edges_nm": {"U4_right": left.GetRight(), "L403_left": lower.GetX(),
                                     "C415_bottom": upper.GetBottom(), "L403_top": lower.GetY(), "C414_top": low_cap.GetY(),
                                     "C415_right": upper.GetRight(), "C424_left": right.GetX()},
}, indent=2))
