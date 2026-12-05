#!/usr/bin/env python3
"""Check rear stencil support sites below U1 on the fixed LCSC PCB."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import floor, hypot, sqrt
from itertools import combinations, product
from pathlib import Path
import re

import pcbnew as pcb

BOARD_SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
WINDOW = (35.75, 12.75, 50.25, 27.25)
CENTER = (43., 20.)
STEP = .10
ERROR = .10
GUARD = .002
POLY_ERROR = 1000  # IU, 1 µm
DISTANCE_CAP = 5.
RADIUS = 1.
REQUIRED = .25
QUADRANTS = ("NW", "NE", "SE", "SW")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def xy(point):
    return pcb.ToMM(point.x), pcb.ToMM(point.y)


def shape_box(shape):
    box = shape.BBox()
    return (*xy(box.GetOrigin()), *xy(box.GetEnd()))


def box_distance(point, box):
    x, y = point
    a, b, c, d = box
    return hypot(max(a-x, x-c, 0), max(b-y, y-d, 0))


def segment_distance(point, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = dx*dx + dy*dy
    t = ((point[0]-a[0])*dx + (point[1]-a[1])*dy)/length if length else 0
    t = min(1, max(0, t))
    return hypot(point[0]-a[0]-t*dx, point[1]-a[1]-t*dy)


def overlaps(a, b, halo=0):
    return all(a[i] <= b[i+2]+halo and b[i] <= a[i+2]+halo for i in range(2))


class Obstacles:
    def __init__(self):
        self.items = []

    def add_polygon(self, category, label, poly):
        if poly.OutlineCount():
            self.items.append((category, label, shape_box(poly), poly, None))

    def add_item(self, category, label, item, layer, expansion=0):
        shape = pcb.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(shape, layer, expansion, POLY_ERROR, pcb.ERROR_OUTSIDE)
        self.add_polygon(category, label, shape)

    def add_capsule(self, category, label, a, b, radius):
        box = (min(a[0], b[0])-radius, min(a[1], b[1])-radius,
               max(a[0], b[0])+radius, max(a[1], b[1])+radius)
        self.items.append((category, label, box, None, (a, b, radius)))

    def add_rectangle(self, category, label, box):
        x, y, X, Y = box
        ring = pcb.SHAPE_LINE_CHAIN()
        for a, b in ((x, y), (X, y), (X, Y), (x, Y)):
            ring.Append(pcb.VECTOR2I(pcb.FromMM(a), pcb.FromMM(b)))
        ring.SetClosed(True)
        poly = pcb.SHAPE_POLY_SET()
        poly.AddOutline(ring)
        self.add_polygon(category, label, poly)

    def window(self, box):
        return [item for item in self.items if overlaps(item[2], box, DISTANCE_CAP)]


def drill_features(path):
    tools = {}
    tool = None
    for line in path.read_text().splitlines():
        if match := re.fullmatch(r"T(\d+)C([0-9.]+)", line):
            tools[match[1]] = float(match[2])
        elif match := re.fullmatch(r"T(\d+)", line):
            tool = match[1]
        elif line.startswith("X"):
            coordinates = re.findall(r"X(-?[0-9.]+)Y(-?[0-9.]+)", line)
            assert len(coordinates) in (1, 2), line
            points = [(float(x), -float(y)) for x, y in coordinates]
            yield points[0], points[-1], tools[tool]/2


def check_baseline(run, replay, usb):
    saved, actual = (json.loads(path.read_text()) for path in (run/"drc.json", replay))
    def signature(row):
        return row["type"], row["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in row["items"]))
    def open_by_net(report):
        counts = Counter()
        for row in report["unconnected_items"]:
            net, = {item["description"].split("[", 1)[1].split("]", 1)[0]
                    for item in row["items"]}
            counts[net] += 1
        return counts
    assert Counter(map(signature, saved["violations"])) == Counter(map(signature, actual["violations"]))
    open_nets = open_by_net(actual)
    assert open_nets == open_by_net(saved)
    assert (run/"usb.json").read_bytes() == usb.read_bytes()
    return {"drc": dict(Counter(row["type"] for row in actual["violations"])),
            "open_joins": sum(open_nets.values()), "open_nets": len(open_nets),
            "continuity_pairs": 917, "usb_checks": 4}


def flashes(path):
    source = path.read_text()
    assert "%FSLAX46Y46*%" in source and "%MOMM*%" in source
    circles = {int(code): float(size) for code, size in
               re.findall(r"^%ADD(\d+)C,([0-9.]+)\*%$", source, re.M)}
    selection = None
    ref = None
    for line in source.splitlines():
        if match := re.fullmatch(r"D(\d+)\*", line):
            selection = int(match[1])
        elif match := re.fullmatch(r"%TO.C,([^*]+)\*%", line):
            ref = match[1]
        elif line == "%TD*%":
            ref = None
        elif match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
            x, y = map(int, match.groups())
            yield (x/1e6, -y/1e6), circles.get(selection), ref


def paste_envelope(board, cam):
    package = board.FindFootprintByReference("U1")
    assert xy(package.GetPosition()) == CENTER
    pad_boxes = {}
    centers = {}
    for pad in package.Pads():
        assert pad.IsOnLayer(pcb.F_Paste)
        label = pad.GetNumber()
        centers[xy(pad.GetPosition())] = label
        bbox = pad.GetBoundingBox()
        pad_boxes[label] = (*xy(bbox.GetOrigin()), *xy(bbox.GetEnd()))
    openings = {}
    for point, diameter, ref in flashes(cam/"phy-joint-F_Paste.gtp"):
        if ref == "U1":
            assert diameter is not None
            label = centers[point]
            assert label not in openings
            openings[label] = {"xy_mm": point, "diameter_mm": diameter}
    assert openings.keys() == pad_boxes.keys() and len(openings) == 478
    extents = [(*[value-row["diameter_mm"]/2 for value in row["xy_mm"]],
                *[value+row["diameter_mm"]/2 for value in row["xy_mm"]])
               for row in openings.values()]
    bounds = [(min if i < 2 else max)(extent[i] for extent in extents) for i in range(4)]
    return {"count": len(openings), "paste_xyxy_mm": [round(x, 6) for x in bounds],
            "land_xyxy_mm": [(min if i < 2 else max)(box[i] for box in pad_boxes.values())
                             for i in range(4)],
            "corner_pads": {name: openings[name] for name in ("A1", "A27", "AG1", "AG27")}}


def collect(board, cam):
    exclusions = Obstacles()
    rear_pads = defaultdict(list)
    for fp in sorted(board.GetFootprints(), key=lambda fp: fp.GetReference()):
        ref = fp.GetReference()
        exclusions.add_polygon("B.CrtYd", ref, fp.GetCourtyard(pcb.B_CrtYd))
        for graphic in fp.GraphicalItems():
            if isinstance(graphic, pcb.PCB_SHAPE) and graphic.GetLayer() == pcb.B_Fab:
                bbox = graphic.GetBoundingBox()
                exclusions.add_rectangle("B.Fab", ref, (*xy(bbox.GetOrigin()), *xy(bbox.GetEnd())))
        for pad in fp.Pads():
            if pad.IsOnLayer(pcb.B_Mask):
                pos = xy(pad.GetPosition())
                rear_pads[pos].append((ref, f"{ref}.{pad.GetNumber()}", pad))

    mask_path = cam/"phy-joint-B_Mask.gbs"
    via_refs = {xy(via.GetPosition()): via.m_Uuid.AsString() for via in board.GetTracks()
                if isinstance(via, pcb.PCB_VIA)}
    mask_count = 0
    for point, diameter, ref in flashes(mask_path):
        if box_distance(point, WINDOW) > DISTANCE_CAP:
            continue
        pads = [(label, pad) for owner, label, pad in rear_pads[point] if owner == ref]
        if diameter is not None:
            label = pads[0][0] if pads else f"via {via_refs.get(point, point)}"
            exclusions.add_capsule("B.Mask", label, point, point, diameter/2)
        else:
            assert len(pads) == 1, (point, ref)
            label, pad = pads[0]
            grow = max(0, pad.GetSolderMaskExpansion(pcb.B_Mask))
            exclusions.add_item("B.Mask", label, pad, pcb.B_Cu, grow)
        mask_count += 1
    # In this checkpoint the exported mask consists exclusively of flashes.
    assert not re.search(r"D01\*|^G36\*", mask_path.read_text(), re.M)
    drill_counts = {}
    for kind in ("PTH", "NPTH"):
        features = list(drill_features(cam/f"phy-joint-{kind}.drl"))
        for a, b, radius in features:
            label = f"{a} {b} Ø{2*radius:g}"
            if a == b and a in via_refs:
                label += " " + via_refs[a]
            exclusions.add_capsule(kind, label, a, b, radius)
        drill_counts[kind] = len(features)
    for name in ("B_Courtyard", "B_Fab"):
        assert "D01*" in (cam/f"phy-joint-{name}.gbr").read_text()
    items = exclusions.window(WINDOW)
    return items, {"local_obstacles": dict(Counter(item[0] for item in items)),
                   "local_mask_flashes": mask_count, "drills_total": drill_counts}


def distances(point, items, all_categories=False):
    distances = {}
    native = pcb.VECTOR2I(*(pcb.FromMM(value) for value in point))
    for category, label, box, poly, capsule in items:
        key = category if all_categories else "nearest"
        best = distances.get(key, (DISTANCE_CAP, ""))[0]
        if box_distance(point, box) > best:
            continue
        if poly is not None:
            value = pcb.ToMM(poly.Distance(native))
        else:
            a, b, radius = capsule
            value = max(0, segment_distance(point, a, b) - radius)
        distances[key] = min((value, label), distances.get(key, (DISTANCE_CAP, "")))
    return distances


def score(point, items):
    distance, label = distances(point, items).get("nearest", (DISTANCE_CAP, "≥5 mm"))
    return distance - RADIUS - ERROR - GUARD, label


def grid(items):
    left, top, right, bottom = WINDOW
    rows = {name: {} for name in QUADRANTS}
    for i in range(round((right-left)/STEP)):
        x = round(left + (i+.5)*STEP, 6)
        for j in range(round((bottom-top)/STEP)):
            y = round(top + (j+.5)*STEP, 6)
            if min(x-left, right-x, y-top, bottom-y, abs(x-CENTER[0]),
                   abs(y-CENTER[1])) <= ERROR:
                continue
            key = ("N" if y < CENTER[1] else "S") + ("W" if x < CENTER[0] else "E")
            rows[key][x, y] = score((x, y), items)
    return rows


def bound_nw(items, start, inset):
    """Bound the limiting quadrant over a continuous square."""
    left, top, _, _ = WINDOW
    assert CENTER[0]-left == CENTER[1]-top
    left += inset
    top += inset
    size = CENTER[0]-WINDOW[0]-2*inset
    best, point = score(start, items)[0], start
    cells = [(left, top)]
    evaluated = 0
    while True:
        contenders = []
        allowance = size/sqrt(2) + .000003  # native-coordinate rounding
        for x, y in cells:
            center = (x+size/2, y+size/2)
            value = score(center, items)[0]
            evaluated += 1
            if value > best:
                best, point = value, center
            contenders.append((value+allowance, x, y))
        upper = max(row[0] for row in contenders)
        if upper-best <= .003:
            return best, point, upper, evaluated
        size /= 2
        cells = [(x+dx, y+dy) for upper_cell, x, y in contenders if upper_cell >= best
                 for dx, dy in product((0, size), repeat=2)]


def describe(points, items, radius=RADIUS):
    sites = {}
    for name, point in zip(QUADRANTS, points):
        sites[name] = {"xy_mm": point, "clearances": {
            layer: {"obstacle": label, "center_distance_mm": round(value, 6),
                    "residual_mm": round(value - radius - ERROR - GUARD, 6)}
            for layer, (value, label) in sorted(distances(point, items, True).items())}}
    # Moving each vertex by at most ERROR changes the hull support function
    # in any unit direction by at most ERROR.
    signed = []
    for a, b in zip(points, points[1:] + points[:1]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        signed.append((dx*(CENTER[1]-a[1]) - dy*(CENTER[0]-a[0]))/hypot(dx, dy))
    gap = min(hypot(a[0]-b[0], a[1]-b[1]) - 2*(radius+ERROR)
              for a, b in combinations(points, 2))
    clearance = min(score(point, items)[0] for point in points) + RADIUS - radius
    return {"diameter_mm": round(2*radius, 6), "sites": sites, "min_residual_mm": round(clearance, 6),
            "center_containment_mm_after_error": round(min(signed)-ERROR, 6),
            "min_pin_separation_mm_after_error": round(gap, 6),
            "passes": clearance >= REQUIRED and min(signed) > ERROR and gap >= 0}


def reduced_layout(nw_score, nw_point, rows, items):
    # Round down for a physical diameter with a strictly positive margin.
    nw_score = min(nw_score, *(max(rows[name].values())[0] for name in QUADRANTS[1:]))
    diameter = floor(2000*(RADIUS+nw_score-REQUIRED))/1000
    radius = diameter/2
    feasible = None
    options = [[point for point, (value, _) in sorted(rows[name].items(),
                key=lambda entry: entry[1], reverse=True)
                if value + RADIUS - radius >= REQUIRED] for name in QUADRANTS[1:]]
    for other in product(*options):
        candidate = describe([nw_point, *other], items, radius)
        if candidate["passes"]:
            feasible = candidate
            break
    assert feasible
    return feasible


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("manifest", "drc", "usb", "cam"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    path = args.manifest.parent/manifest["board"]
    assert digest(args.manifest) == MANIFEST_SHA
    assert digest(path) == manifest["sha256"] == BOARD_SHA
    board = pcb.LoadBoard(str(path))
    envelope = paste_envelope(board, args.cam)
    items, inventory = collect(board, args.cam)
    rows = grid(items)
    independent = [max(rows[name], key=rows[name].get) for name in QUADRANTS]
    rectangles = []
    for x, y in rows["NW"]:
        X, Y = round(2*CENTER[0]-x, 6), round(2*CENTER[1]-y, 6)
        points = [(x, y), (X, y), (X, Y), (x, Y)]
        if all(point in rows[name] for point, name in zip(points, QUADRANTS)):
            rectangles.append((min(rows[name][point][0] for name, point in
                                   zip(QUADRANTS, points)), points))
    assert rectangles
    nw_score, nw_point, nw_upper, sampled = bound_nw(items, independent[0], ERROR)
    _, _, nominal_upper, nominal_sampled = bound_nw(items, independent[0], 0)
    assert min(nw_point[0]-WINDOW[0], nw_point[1]-WINDOW[1],
               CENTER[0]-nw_point[0], CENTER[1]-nw_point[1]) > ERROR
    feasible = reduced_layout(nw_score, nw_point, rows, items)
    result = {
        "manifest_sha256": MANIFEST_SHA, "board_sha256": BOARD_SHA, "kicad": pcb.Version(),
        "baseline": check_baseline(path.parent, args.drc, args.usb),
        "closed_electrical_joins": 0, "window_xyxy_mm": WINDOW, "u1_center_mm": CENTER,
        "radial_error_mm": ERROR, "pin_diameter_mm": 2*RADIUS, "required_residual_mm": REQUIRED,
        "geometry_guard_mm": GUARD, "grid_mm": STEP, "distance_reporting_cap_mm": DISTANCE_CAP,
        "u1_paste": envelope, "inventory": inventory,
        "quadrant_grid": {name: {"tested": len(values),
                                "passing_clearance": sum(row[0] >= REQUIRED for row in values.values())}
                          for name, values in rows.items()},
        "reduced_diameter": {"verified": feasible,
                             "continuous_upper_bound_mm": round(2*(RADIUS+nw_upper-REQUIRED)+.000001, 6),
                             "limiting_quadrant": "NW",
                             "adaptive_cells_tested": sampled,
                             "nominal_window_upper_bound_mm": round(2*(RADIUS+nominal_upper-REQUIRED)+.000001, 6),
                             "nominal_adaptive_cells_tested": nominal_sampled},
        "independent_centers": describe(independent, items),
        "centered_rectangles": {"tested": len(rectangles),
                                "passing_clearance": sum(value >= REQUIRED for value, _ in rectangles),
                                "best": describe(max(rectangles)[1], items)}}
    assert digest(path) == BOARD_SHA
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
