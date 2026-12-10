"""Read-only KiCad grid screen for the U2 rail on the pinned parent."""
import argparse
from collections import defaultdict, deque
from functools import cache
from hashlib import sha256
import json
from pathlib import Path

import pcbnew as p

PARENT = "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
WINDOW = (25200000, 1250000, 34800000, 16250000)
# Conservative exclusions, projected onto all routing layers.
RESERVES = {
    "B5-D5": (27900000, 2000000, 29700000, 4800000),
    "D8": (29800000, 3450000, 31480000, 5100000),
    "G9": (31750000, 4900000, 34600000, 7100000),
    "T9": (29100000, 9900000, 32750000, 12650000),
    "U8-R8": (29400000, 10700000, 31950000, 12650000),
    "W5-W8": (30500000, 13500000, 31700000, 15700000),
    "N3": (25550000, 8850000, 27450000, 10550000),
}
LAYERS = (p.F_Cu, p.In2_Cu, p.In3_Cu, p.B_Cu)
ALL_COPPER = (*LAYERS, p.In1_Cu, p.In4_Cu)
RAIL = "+1V1_LPDDR4"
DIRS = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


def inside(xy, box, margin=0):
    x, y = xy
    left, top, right, bottom = box
    return left + margin <= x <= right - margin and top + margin <= y <= bottom - margin


def uid(obj):
    return obj.m_Uuid.AsString()


def reference_shadow(board):
    references = {p.F_Cu: p.In1_Cu, p.In2_Cu: p.In1_Cu,
                  p.In3_Cu: p.In4_Cu, p.B_Cu: p.In4_Cu}
    planes = {l: p.SHAPE_POLY_SET() for l in set(references.values())}
    for zone in board.Zones():
        for layer, plane in planes.items():
            if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
                plane.BooleanAdd(zone.GetFilledPolysList(layer))
    shadow = p.SHAPE_POLY_SET()
    bounds = p.BOX2I(p.VECTOR2I(WINDOW[0] - 500000, WINDOW[1] - 500000),
                     p.VECTOR2I(WINDOW[2] - WINDOW[0] + 1000000, WINDOW[3] - WINDOW[1] + 1000000))
    clip = p.SHAPE_POLY_SET()
    clip.NewOutline()
    for x, y in ((bounds.GetLeft(), bounds.GetTop()), (bounds.GetRight(), bounds.GetTop()),
                 (bounds.GetRight(), bounds.GetBottom()), (bounds.GetLeft(), bounds.GetBottom())):
        clip.Append(x, y)
    for plane in planes.values():
        plane.BooleanIntersection(clip)
    for track in board.GetTracks():
        layer = track.GetLayer()
        if (isinstance(track, p.PCB_VIA) or layer not in references
                or not bounds.Intersects(track.GetBoundingBox())):
            continue
        projection = p.SHAPE_POLY_SET()
        track.TransformShapeToPolygon(projection, layer, 0, 500, p.ERROR_OUTSIDE)
        projection.BooleanIntersection(planes[references[layer]])
        shadow.BooleanAdd(projection)
    return shadow


def screen(board, step, multilayer, return_guard, exact=False, avoid_u3=0, north_pad_extra=0):
    net = board.FindNet(RAIL).GetNetCode()
    u2 = board.FindFootprintByReference("U2")
    source = board.FindFootprintByReference("L403").FindPadByNumber("2")
    connected = {uid(source), *(uid(o) for o in board.GetConnectivity().GetConnectedItems(source))}
    targets = sorted((q for q in u2.Pads() if q.GetNetCode() == net and uid(q) not in connected),
                     key=lambda q: q.GetNumber())
    objects = [*board.GetTracks(), *(q for fp in board.GetFootprints() for q in fp.Pads())]
    index = defaultdict(list)
    tile = 500000
    for obj in objects:
        box = obj.GetBoundingBox()
        box.Inflate(750000)
        if not box.Intersects(p.BOX2I(p.VECTOR2I(*WINDOW[:2]), p.VECTOR2I(9600000, 15000000))):
            continue
        pad = isinstance(obj, p.PAD)
        shapes = {layer: obj.GetEffectiveShape(layer) for layer in ALL_COPPER if obj.IsOnLayer(layer)}
        hole = obj.GetEffectiveHoleShape() if isinstance(obj, p.PCB_VIA) or pad and obj.GetDrillSize().x else None
        clearance = 100000 if pad and obj.GetParentFootprint().GetReference() == "U2" else 200000
        if obj.GetNetname().startswith("LPDDR4_"):
            clearance = 76200
        record = (obj.GetNetCode(), shapes, hole, clearance, pad, uid(obj),
                  obj.GetNetname().startswith(("LPDDR4_", "EMMC_", "SOC_EMMC_")))
        for i in range(box.GetLeft() // tile, box.GetRight() // tile + 1):
            for j in range(box.GetTop() // tile, box.GetBottom() // tile + 1):
                index[i, j].append(record)
    zones = [*board.Zones(), *(z for fp in board.GetFootprints() for z in fp.Zones())]
    keep = {l: [z.Outline() for z in zones if z.IsOnLayer(l) and z.GetIsRuleArea()
                and z.GetDoNotAllowTracks()] for l in LAYERS}
    via_keep = [z.Outline() for z in zones if z.GetIsRuleArea() and z.GetDoNotAllowVias()]

    @cache
    def cell(x, y, layer):
        if not inside((x, y), WINDOW, 100000) or any(
                inside((x, y), box, -100000) for box in RESERVES.values()):
            return False, False
        pt = p.VECTOR2I(x, y)
        if any(shape.Collide(pt, 100000) for shape in keep[layer]):
            return False, False
        contact = False
        for code, shapes, hole, clearance, _, ident, _ in index[x // tile, y // tile]:
            shape = shapes.get(layer)
            if code != net:
                if hole and hole.Collide(pt, 350000) or shape and shape.Collide(pt, 100000 + clearance):
                    return False, False
            elif ident in connected and shape and shape.Collide(pt, 0):
                contact = True
        return True, contact

    shadow = reference_shadow(board) if exact else None

    @cache
    def barrel(x, y):
        # 0.45/0.20 mm, pad-free, including a 0.425 mm keepout radius.
        if not inside((x, y), WINDOW, 425000) or any(
                inside((x, y), box, -425000) for box in RESERVES.values()):
            return False
        pt = p.VECTOR2I(x, y)
        if avoid_u3 == 1 and (x - 27600000)**2 + (y - 12225000)**2 < 50000**2:
            return False
        if avoid_u3 == 2 and y >= 11500000 and x > 27550000:
            return False
        if exact and shadow.Collide(pt, return_guard):
            return False
        if any(shape.Collide(pt, 225000) for shape in via_keep):
            return False
        for code, shapes, hole, clearance, pad, _, timing in index[x // tile, y // tile]:
            if return_guard and not exact and timing and any(shape.Collide(pt, return_guard) for shape in shapes.values()):
                return False
            if hole and hole.Collide(pt, 350000):
                return False
            hole_clearance = 350000 + (north_pad_extra if pad and y < 8000000 else 0)
            if any((pad and shape.Collide(pt, 225000)) or
                   (code != net and shape.Collide(pt, max(hole_clearance, 225000 + clearance)))
                   for shape in shapes.values()):
                return False
        return True

    report = []
    for pad in targets:
        pos = pad.GetPosition()
        initial = (pos.x, pos.y, p.F_Cu)
        pending = deque([initial] if cell(*initial)[0] else [])
        prev = {initial: None} if pending else {}
        via_sites = set()
        end = None
        while pending:
            x, y, layer = state = pending.popleft()
            if cell(*state)[1]:
                end = state
                break
            for i, j in DIRS:
                candidate = x + i * step, y + j * step, layer
                if candidate in prev or not cell(*candidate)[0]:
                    continue
                if i and j and not (cell(candidate[0], y, layer)[0] and cell(x, candidate[1], layer)[0]):
                    continue
                prev[candidate] = state
                pending.append(candidate)
            if multilayer and barrel(x, y):
                via_sites.add((x, y))
                for other in LAYERS:
                    candidate = (x, y, other)
                    if candidate not in prev and cell(*candidate)[0]:
                        prev[candidate] = state
                        pending.append(candidate)
        path = []
        while end is not None:
            x, y, layer = end
            path.append([p.ToMM(x), p.ToMM(y), board.GetLayerName(layer)])
            end = prev[end]
        report.append({"pad": "U2." + pad.GetNumber(), "uuid": uid(pad),
                       "xy_mm": [p.ToMM(pos.x), p.ToMM(pos.y)],
                       "reachable_cells": len(prev), "via_sites": len(via_sites),
                       "path_to_L403_2": path[::-1]})
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("--north-pad-extra-nm", type=int, default=0,
                        help="Run the final west hypothesis with extra foreign-pad clearance north of y=8 mm.")
    args = parser.parse_args()
    path = args.board
    assert sha256(path.read_bytes()).hexdigest() == PARENT
    board = p.LoadBoard(str(path))
    board.BuildConnectivity()
    hypotheses = (
        (25000, False, 0, False, 0), (12500, False, 0, False, 0),
        (25000, True, 0, False, 0), (12500, True, 425000, False, 0),
        (12500, True, 350000, False, 0), (12500, True, 425000, True, 0),
        (12500, True, 550000, True, 0), (12500, True, 425000, True, 1),
        (12500, True, 425000, True, 2),
    )
    if args.north_pad_extra_nm:
        hypotheses = hypotheses[-1:]
    rows = [{"step_nm": step, "pth": via, "return_guard_nm": guard,
             "native_plane_shadow": exact, "u3_site_filter": avoid or False,
             "pads": screen(board, step, via, guard, exact, avoid, args.north_pad_extra_nm)}
            for step, via, guard, exact, avoid in hypotheses]
    print(json.dumps({"parent_sha256": PARENT, "window_nm": WINDOW, "reserves_nm": RESERVES,
                      "hypotheses": rows, "north_pad_extra_nm": args.north_pad_extra_nm}, indent=2))
