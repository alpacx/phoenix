"""Screen pairs of front-side XTAL24 load placements with native KiCad shapes."""
import hashlib
import itertools
from collections import Counter
import json
import math
from pathlib import Path
import sys
import time

import pcbnew as p

BASE = Path(__file__).resolve().parent
PARENT = "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
WIDTH = 200_000
CLEARANCE = 210_000
TRACK_C1501 = "c7fee077-664b-4617-8bcb-e5fea296b8ed"
VIA_C1501 = "fa8caf2f-72f0-476b-8c98-40361286edaf"
TRACK_C1502 = "d626ef4b-39c8-4ae0-87c2-ed77cb748d54"
OLD_C1502_RETURN = (
    TRACK_C1502,
    "92731b14-8d83-4f63-9f5c-a90a22983a35",
    "16976301-70ef-4df8-8f4e-0099423d10f7",
    "652b130e-2ee9-491c-ad4c-563d54810952",
)
CAPS = ("C1501", "C1502")


def vec(point):
    return p.VECTOR2I(*point)


def pad(board, ref, number):
    return board.FindFootprintByReference(ref).FindPadByNumber(str(number))


def connected(board, item):
    return {i.m_Uuid.AsString() for i in board.GetConnectivity().GetConnectedItems(item)}


def enclosed(box):
    return (31_000_000 <= box.GetX() and box.GetRight() <= 38_000_000
            and 29_000_000 <= box.GetY() and box.GetBottom() <= 35_000_000)


def parent():
    path = BASE / "phy-joint.kicad_pcb"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PARENT
    return p.LoadBoard(str(path))


def prepare(board):
    items = {t.m_Uuid.AsString(): t for t in list(board.GetTracks())}
    board.Remove(items[TRACK_C1501])
    board.Remove(items[VIA_C1501])
    for key in OLD_C1502_RETURN:
        board.Remove(items[key])
    # Retain KiCad SWIG wrappers for removed board objects until the run ends.
    return items


def fixed_geometry(board):
    parts = [f for f in list(board.GetFootprints()) if f.GetReference() not in CAPS]
    vicinity = p.BOX2I(vec((30_000_000, 28_000_000)), vec((9_000_000, 8_000_000)))
    court = [f.GetCourtyard(p.F_Cu).BBox() for f in parts if f.GetLayer() == p.F_Cu
             and f.GetCourtyard(p.F_Cu).OutlineCount()]
    tracks = [t for t in list(board.GetTracks())
              if t.IsOnLayer(p.F_Cu) and vicinity.Intersects(t.GetBoundingBox())]
    pads = [q for f in parts for q in list(f.Pads())
            if q.IsOnLayer(p.F_Cu) and vicinity.Intersects(q.GetBoundingBox())]
    copper = [(q.GetNetCode(), q.GetEffectiveShape(p.F_Cu)) for q in tracks + pads]
    grounds = connected(board, pad(board, "Y1", 2))
    targets = {tuple(q.GetPosition()) for q in pads
               if q.GetNetname() == "GND" and q.m_Uuid.AsString() in grounds
               and enclosed(p.BOX2I(q.GetPosition(), vec((0, 0))))}
    targets.update(tuple(pt) for q in tracks
                   if q.GetNetname() == "GND" and q.m_Uuid.AsString() in grounds
                   for pt in (q.GetStart(), q.GetEnd())
                   if enclosed(p.BOX2I(pt, vec((0, 0)))))
    return court, copper, targets


def clear(net, shape, copper, gap=CLEARANCE):
    return all(net == other or not shape.Collide(obj, gap) for other, obj in copper)


def segment(a, b):
    return p.SHAPE_SEGMENT(vec(a), vec(b), WIDTH)


def screen(board, ref, pin, fixed, strict_courtyard=False):
    courts, copper, targets = fixed
    part = board.FindFootprintByReference(ref)
    signal, ground = (part.FindPadByNumber(str(n)) for n in (1, 2))
    source = tuple(pad(board, "Y1", pin).GetPosition())
    y1_ground = tuple(pad(board, "Y1", 4 if pin == 1 else 2).GetPosition())
    options = {"pad_Y1": [], "rame_GND": []}
    stages = Counter()
    ordinates = set(range(29_000_000, 35_000_001, 100_000))
    if not strict_courtyard:
        ordinates.update((29_440_000, 29_450_000, 29_475_000, 29_490_000))
    for x, y, angle in itertools.product(range(31_000_000, 38_000_001, 100_000),
                                         sorted(ordinates), (0, 90, 180, 270)):
        if math.dist((x, y), source) > 3_000_000:
            continue
        part.SetPosition(vec((x, y)))
        part.SetOrientationDegrees(angle)
        bbox = part.GetCourtyard(p.F_Cu).BBox()
        bounds = bbox if strict_courtyard else part.GetBoundingBox(False, False)
        if not enclosed(bounds) or any(bbox.Intersects(other) for other in courts):
            continue
        stages["courtyard"] += 1
        a, b = tuple(signal.GetPosition()), tuple(ground.GetPosition())
        if math.dist(a, source) > 3_000_000:
            continue
        sp, gp = (q.GetEffectiveShape(p.F_Cu) for q in (signal, ground))
        link = segment(source, a)
        sig, gnd = signal.GetNetCode(), ground.GetNetCode()
        if all(clear(net, shape, copper) for net, shape in ((sig, sp), (gnd, gp))):
            stages["pads"] += 1
        if not all(clear(net, shape, copper) for net, shape in
                   ((sig, sp), (gnd, gp), (sig, link))):
            continue
        if link.Collide(gp, CLEARANCE):
            continue
        stages["straight_signal"] += 1
        for end in sorted(targets, key=lambda pt: (math.dist(b, pt), pt)):
            distance = math.dist(b, end)
            if not (31_100_000 <= end[0] <= 37_900_000 and 29_100_000 <= end[1] <= 34_900_000):
                continue
            if distance > 2_500_000:
                break
            ret = segment(b, end)
            if (ret.Collide(link, CLEARANCE) or ret.Collide(sp, CLEARANCE)
                    or not clear(gnd, ret, copper)):
                continue
            family = "pad_Y1" if end == y1_ground else "rame_GND"
            options[family].append(dict(ref=ref, xy=(x, y), angle=angle,
                                        signal=(source, a), ground=(b, end),
                                        lengths_mm=[math.dist(source, a) / 1e6, distance / 1e6],
                                        bbox=(bbox.GetX(), bbox.GetY(), bbox.GetRight(), bbox.GetBottom())))
    return options, dict(stages)


def elements(row):
    x, y, right, bottom = row["bbox"]
    return (p.BOX2I(vec((x, y)), vec((right-x, bottom-y))),
            segment(*row["signal"]), segment(*row["ground"]))


def compatible(a, b):
    ac, ass, ag = elements(a)
    bc, bs, bg = elements(b)
    if ac.Intersects(bc):
        return False
    # Reserve the other footprint's entire courtyard against both new routes.
    for court, paths in ((ac, b), (bc, a)):
        court.Inflate(CLEARANCE + WIDTH // 2)
        if any(court.Intersects(vec(start), vec(end)) for start, end in
               (paths["signal"], paths["ground"])):
            return False
    return not any(x.Collide(y, CLEARANCE) for x, y in ((ass, bs), (ass, bg), (ag, bs)))


def materialize(board, rows, output):
    for row in rows:
        part = board.FindFootprintByReference(row["ref"])
        part.SetPosition(vec(row["xy"]))
        part.SetOrientationDegrees(row["angle"])
        for n, key in enumerate(("signal", "ground"), 1):
            t = p.PCB_TRACK(board)
            t.SetStart(vec(row[key][0]))
            t.SetEnd(vec(row[key][1]))
            t.SetLayer(p.F_Cu)
            t.SetNet(part.FindPadByNumber(str(n)).GetNet())
            t.SetWidth(WIDTH)
            board.Add(t)
    board.BuildConnectivity()
    for row, pin in zip(rows, (1, 3)):
        for pin_a, pin_b in ((pad(board, row["ref"], 1), pad(board, "Y1", pin)),
                             (pad(board, row["ref"], 2), pad(board, "Y1", 2))):
            assert pin_b.m_Uuid.AsString() in connected(board, pin_a)
    p.SaveBoard(str(output), board)


def main():
    board = parent()
    old_items = prepare(board)
    board.BuildConnectivity()
    fixed = fixed_geometry(board)
    start = time.monotonic()
    strict_stages = [screen(board, ref, pin, fixed, strict_courtyard=True)[1]
                     for ref, pin in zip(CAPS, (1, 3))]
    scans = [screen(board, ref, pin, fixed) for ref, pin in zip(CAPS, (1, 3))]
    options, stages = zip(*scans)
    counts = [{k: len(v) for k, v in o.items()} for o in options]
    ranked = {}
    for family1, family2 in itertools.product(*[list(o) for o in options]):
        key = f"{family1}+{family2}"
        candidates = []
        for a, b in itertools.product(options[0][family1], options[1][family2]):
            if compatible(a, b):
                score = sum(row["lengths_mm"][0] + 0.5 * row["lengths_mm"][1] for row in (a, b))
                candidates.append((score, a, b))
        ordered = sorted(candidates, key=lambda r: r[0])
        rows = [[a, b] for _, a, b in ordered[:1]]
        if rows:
            first = rows[0][0]
            alternate = next(([a, b] for _, a, b in ordered
                              if a["xy"] != first["xy"]
                              and a["ground"][1] != first["ground"][1]), None)
            if alternate:
                rows.append(alternate)
        ranked[key] = dict(count=len(candidates), rows=rows)
    (BASE / "screen.json").write_text(json.dumps(dict(
        parent=PARENT, track_mm=WIDTH / 1e6, clearance_screen_mm=CLEARANCE / 1e6,
        strict_courtyard_grid_stages=strict_stages,
        stages=stages, options=counts, pairs=ranked), indent=2) + "\n")
    print(f"screen_seconds={time.monotonic()-start:.3f}", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) == 4:
        b = parent()
        old_items = prepare(b)
        materialize(b, json.loads((BASE / "screen.json").read_text())["pairs"][sys.argv[1]]
                    ["rows"][int(sys.argv[2])], BASE / sys.argv[3])
    else:
        main()
