"""Look for a zero-barrel pullup in the narrow pocket between U25 and the PHY."""
from pathlib import Path
from collections import Counter
import hashlib
import sys
import json

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
sys.path.insert(0, str(REVIEW.parent / "storage-radio-io-rxd2"))
from launch_screen import Grid, build, island_cells, pad, reachable
from route_open_join import pad_poly

LAYER = pcb.B_Cu
PULLS = {"R2013": "U25.15", "R2014": "U25.16", "R2010": "U25.18", "R2011": "U25.19"}
BOUNDS = (61.8, 26.55, 64.57, 27.73)
STEP = .025


def contains(box, outer):
    lo, top, hi, bottom = (pcb.FromMM(value) for value in outer)
    return (lo <= box.GetLeft() and box.GetRight() <= hi
            and top <= box.GetTop() and box.GetBottom() <= bottom)


def grid(board, endpoint, net):
    local = Grid(board, (60.0, 24.7, 67.2, 28.1), STEP)
    masks, vias, own = build(board, local, net, .2, .2, [LAYER], .0762, .5)
    masks[LAYER] |= local.Y >= 27.98  # projected U5 courtyard boundary
    seeds = {(i, j) for _, i, j in island_cells(local, [endpoint], masks, [LAYER], 0)}
    reached = reachable(local, masks[LAYER], seeds)
    return local, masks[LAYER], reached


def nearby_geometry(board):
    box = pcb.BOX2I(pcb.VECTOR2I(60500000, 25600000), pcb.VECTOR2I(5200000, 3600000))
    obstacles = []
    for item in [*board.GetTracks(), *(q for f in board.GetFootprints() for q in f.Pads())]:
        if not item.IsOnLayer(LAYER) or not item.GetBoundingBox().Intersects(box):
            continue
        ref = (item.GetParentFootprint().GetReference() + "." + item.GetNumber()
               if isinstance(item, pcb.PAD) else item.m_Uuid.AsString())
        obstacles.append((item.GetNetname(), item.GetEffectiveShape(LAYER), ref))
    return obstacles


def compute(board, ref, pin, geometry, courts):
    module_pad = pad(board, pin)
    pullup = board.FindFootprintByReference(ref)
    if pullup.GetLayer() != LAYER:
        pullup.Flip(pullup.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
    one, two = (pullup.FindPadByNumber(str(number)) for number in (1, 2))
    g_signal, no_signal, reach_signal = grid(board, module_pad, one.GetNetname())
    g_rail, no_rail, reach_rail = grid(board, pad(board, "R2012.2"), two.GetNetname())
    result = {"courtyard_clear": 0, "lands_clear": 0, "signal_contact": 0, "both_contacts": 0,
              "signal_examples_nm": [], "both_examples_nm": []}
    blockers = Counter()
    for angle in (0, 5, 10, 170, 175, 180, 185, 190, 350, 355):
        pullup.SetOrientationDegrees(angle)
        for x in range(62800000, 63750001, 25000):
            for y in range(27000000, 27350001, 25000):
                pullup.SetPosition(pcb.VECTOR2I(x, y))
                bbox = pullup.GetCourtyard(LAYER).BBox()
                if not contains(bbox, BOUNDS) or any(bbox.Intersects(other) for other in courts):
                    continue
                result["courtyard_clear"] += 1
                against = {(net, ref) for q in (one, two) for net, shape, ref in geometry
                           if q.GetNetname() != net and q.GetEffectiveShape(LAYER).Collide(shape, 201000)}
                if against:
                    blockers.update(against)
                    continue
                result["lands_clear"] += 1
                mask = no_signal.copy()
                g_signal.poly_mask(mask, pad_poly(two, LAYER), .301)
                contacts = island_cells(g_signal, [one], {LAYER: mask}, [LAYER], 0)
                if not any((i, j) in reach_signal for _, i, j in contacts):
                    continue
                result["signal_contact"] += 1
                if len(result["signal_examples_nm"]) < 10:
                    result["signal_examples_nm"].append([x, y, angle])
                mask = no_rail.copy()
                g_rail.poly_mask(mask, pad_poly(one, LAYER), .301)
                rail_contacts = island_cells(g_rail, [two], {LAYER: mask}, [LAYER], 0)
                if not any((i, j) in reach_rail for _, i, j in rail_contacts):
                    continue
                result["both_contacts"] += 1
                if len(result["both_examples_nm"]) < 10:
                    result["both_examples_nm"].append([x, y, angle])
    result["blockers"] = [{"net": net, "item": ref, "poses": count}
                          for (net, ref), count in blockers.most_common()]
    return result


def main():
    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0"
    report = {}
    for ref, pin in PULLS.items():
        board = pcb.LoadBoard(str(source))
        geometry = nearby_geometry(board)
        courts = [part.GetCourtyard(LAYER).BBox() for part in board.GetFootprints()
                  if part.GetReference() != ref and part.GetLayer() == LAYER]
        report[ref] = compute(board, ref, pin, geometry, courts)
    output.write_text(json.dumps({"source_sha256": sha, "bounds_mm": BOUNDS, "step_mm": STEP, "results": report},
                                indent=2) + "\n")


if __name__ == "__main__":
    main()
