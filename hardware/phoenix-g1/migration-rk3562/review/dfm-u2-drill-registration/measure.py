"""Measure drill registration on a private LCSC PCB copy with KiCad 10."""
import argparse
from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
import re

import pcbnew as pcb

LAYERS = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu)
EXTENSIONS = ("gtl", "g1", "g2", "g3", "g4", "gbl")
PCB_SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
POLYGON_ERROR = 100  # nm, outward approximation for fixed copper
SHIFT = 50_000
SCENARIOS = ((100, 100, 0), (100, 76.2, 0), (75, 100, 0),
             (75, 76.2, 0), (100, 100, 25), (100, 200, 0))


def uid(item):
    return item.m_Uuid.AsString()


def xy(point):
    return point.x, point.y


def nm(value):
    return int(Decimal(value) * 1_000_000)


def um(value):
    # Round down, including signed margins.
    return math.floor(value) / 1000


def in_window(point):
    x, y = point
    return 24_000_000 <= x <= 36_000_000 and 0 <= y <= 18_000_000


def drill_hits(path):
    hits = Counter()
    tools = {}
    tool = None
    content = path.read_text()
    assert "FileFunction,Plated,1,6,PTH" in content and "\nMETRIC\n" in content
    for line in content.splitlines():
        if match := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            tools[match[1]] = nm(match[2])
        elif match := re.fullmatch(r"T(\d+)", line):
            tool = match[1]
        elif match := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line):
            hits[nm(match[1]), -nm(match[2]), tools[tool]] += 1
    return hits


def via_flashes(path):
    hits = Counter()
    apertures = {}
    via = False
    active = None
    content = path.read_text()
    assert "%FSLAX46Y46*%" in content and "%MOMM*%" in content
    for line in content.splitlines():
        if line.startswith("%TA.AperFunction,"):
            via = line == "%TA.AperFunction,ViaPad*%"
        elif line.startswith("%TD"):
            via = False
        elif via and (match := re.fullmatch(r"%ADD(\d+)C,([\d.]+)\*%", line)):
            apertures[match[1]] = nm(match[2])
        elif match := re.fullmatch(r"D(\d+)\*", line):
            active = match[1]
        elif active in apertures and (match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line)):
            hits[int(match[1]), -int(match[2]), apertures[active]] += 1
    return hits, content.count("G36*")


def ground_contour(path):
    """Read the linear GND region plotted on each reference layer."""
    segments = Counter()
    region = False
    ground = False
    previous = None
    for line in path.read_text().splitlines():
        if line.startswith("%TO.N,"):
            ground = line == "%TO.N,GND*%"
        elif line == "G36*":
            region = ground
            previous = None
        elif line == "G37*":
            region = False
        elif region and line != "G01*":
            match = re.fullmatch(r"X(-?\d+)Y(-?\d+)D(01|02)\*", line)
            assert match, line
            point = int(match[1]), -int(match[2])
            if match[3] == "01" and previous != point:
                assert previous is not None
                segments[tuple(sorted((previous, point)))] += 1
            previous = point
    # The Gerber region joins contours with a cut traversed in both directions.
    return [(a, b, segment_box(a, b)) for (a, b), count in segments.items() if count % 2]


def contour_distance(edges, q):
    inside = False
    best = math.inf
    for a, b, box in edges:
        if (a[1] > q[1]) != (b[1] > q[1]):
            crossing = a[0] + (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1])
            inside ^= crossing > q[0]
        if bbox_distance_sq(q, box) < best:
            best = min(best, point_segment_sq(q, a, b))
    return 0 if inside else math.sqrt(best)


def point_segment_sq(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    x, y = q[0] - a[0], q[1] - a[1]
    span = dx * dx + dy * dy
    t = min(1, max(0, (x * dx + y * dy) / span)) if span else 0
    return (x - t * dx) ** 2 + (y - t * dy) ** 2


def bbox_distance_sq(point, box):
    x, y = point
    left, top, right, bottom = box
    return max(0, left - x, x - right) ** 2 + max(0, top - y, y - bottom) ** 2


def segment_box(a, b):
    return min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])


class PolygonCopper:
    def __init__(self, polygon):
        self.polygon = polygon
        self.edges = []
        for i in range(polygon.OutlineCount()):
            rings = [polygon.Outline(i)]
            rings.extend(polygon.Hole(i, j) for j in range(polygon.HoleCount(i)))
            for ring in rings:
                points = [xy(ring.CPoint(j)) for j in range(ring.PointCount())]
                for a, b in zip(points, points[1:] + points[:1]):
                    if a != b:
                        self.edges.append((a, b, segment_box(a, b)))
        assert self.edges

    def distance(self, q):
        if self.polygon.Contains(pcb.VECTOR2I(*q)):
            return 0
        best = math.inf
        for a, b, box in self.edges:
            if bbox_distance_sq(q, box) < best:
                best = min(best, point_segment_sq(q, a, b))
        return math.sqrt(best)


class CircularCopper:
    def __init__(self, a, b, radius):
        self.a, self.b, self.radius = a, b, radius

    def distance(self, q):
        return max(0, math.sqrt(point_segment_sq(q, self.a, self.b)) - self.radius)


def copper(board):
    by_layer = defaultdict(list)

    def add(layer, item, kind, shape, label=None, box=None):
        data = {"kind": kind, "uuid": uid(item), "net": item.GetNetname()}
        if label:
            data["pad"] = label
        if box is None:
            bbox = item.GetBoundingBox()
            box = bbox.GetLeft(), bbox.GetTop(), bbox.GetRight(), bbox.GetBottom()
        by_layer[layer].append((data, shape, box))

    def polygon(item, layer):
        shape = pcb.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(shape, layer, 0, POLYGON_ERROR, pcb.ERROR_OUTSIDE)
        return PolygonCopper(shape) if shape.OutlineCount() else None

    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH:
                continue
            for layer in LAYERS:
                if pad.IsOnLayer(layer) and pad.FlashLayer(layer):
                    shape = polygon(pad, layer)
                    if shape:
                        add(layer, pad, "pad", shape, f"{fp.GetReference()}.{pad.GetNumber()}")
    for item in board.GetTracks():
        for layer in LAYERS:
            if isinstance(item, pcb.PCB_VIA):
                if item.IsOnLayer(layer) and item.FlashLayer(layer):
                    q = xy(item.GetPosition())
                    add(layer, item, "via", CircularCopper(q, q, item.GetWidth(layer) / 2))
            elif item.GetLayer() == layer:
                if type(item) is pcb.PCB_TRACK:
                    shape = CircularCopper(xy(item.GetStart()), xy(item.GetEnd()), item.GetWidth() / 2)
                else:
                    shape = polygon(item, layer)
                if shape:
                    add(layer, item, "trace", shape)
    for zone in board.Zones():
        if zone.GetIsRuleArea():
            continue
        for layer in LAYERS:
            if zone.HasFilledPolysForLayer(layer):
                shape = pcb.SHAPE_POLY_SET(zone.GetFilledPolysList(layer))
                if shape.OutlineCount():
                    shape.Unfracture()
                    add(layer, zone, "plane", PolygonCopper(shape))
    # No unaccounted drawing copper in this checkpoint.
    drawings = list(board.GetDrawings())
    for fp in board.GetFootprints():
        drawings.extend(fp.GraphicalItems())
    assert all(not any(item.IsOnLayer(layer) for layer in LAYERS) for item in drawings)
    return by_layer


def nearest_foreign(objects, q, net):
    best = math.inf
    limit = None
    for data, shape, box in objects:
        if data["net"] == net and net:
            continue
        # The 1 µm allowance covers rounding and outward polygon approximation.
        if bbox_distance_sq(q, box) > (best + 1000) ** 2:
            continue
        distance = shape.distance(q)
        if distance < best or (distance == best and data["uuid"] < limit["uuid"]):
            best, limit = distance, data
    assert limit is not None
    return best, limit


def ball_search(connection, start, front_only):
    """Follow explicit copper, excluding shared pours and stopping at foreign nets."""
    pending = [start]
    visited = set()
    balls = set()
    while pending:
        item = pending.pop()
        key = uid(item)
        if key in visited or item.GetNetCode() != start.GetNetCode():
            continue
        visited.add(key)
        if isinstance(item, pcb.PAD):
            if item.GetParentFootprint().GetReference() == "U2":
                balls.add(item.GetNumber())
            if front_only and not item.IsOnLayer(pcb.F_Cu):
                continue
        if front_only:
            if isinstance(item, pcb.PCB_VIA):
                if key != uid(start):
                    continue
            elif not isinstance(item, pcb.PAD) and item.GetLayer() != pcb.F_Cu:
                continue
        pending.extend(connection.GetConnectedTracks(item))
        pending.extend(connection.GetConnectedPads(item))
    return sorted(balls)


def audit(board_path, cam):
    before = hashlib.sha256(board_path.read_bytes()).hexdigest()
    assert before == PCB_SHA
    board = pcb.LoadBoard(str(board_path))
    footprint = next(f for f in board.GetFootprints() if f.GetReference() == "U2")
    assert xy(footprint.GetPosition()) == (30_000_000, 9_000_000)
    objects = copper(board)
    vias = sorted((v for v in board.GetTracks()
                   if isinstance(v, pcb.PCB_VIA) and in_window(xy(v.GetPosition()))),
                  key=lambda v: (xy(v.GetPosition()), uid(v)))
    assert all(v.GetViaType() == pcb.VIATYPE_THROUGH for v in vias)
    drills = drill_hits(cam / f"{board_path.stem}-PTH.drl")
    drills = Counter({key: count for key, count in drills.items() if in_window(key[:2])})
    drill_rounding_nm = 0
    for via in vias:
        x, y = xy(via.GetPosition())
        diameter = via.GetDrillValue()
        candidates = [(dx * dx + dy * dy, (x + dx, y + dy, diameter))
                      for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
                      if drills[x + dx, y + dy, diameter]]
        assert candidates, (uid(via), x, y, diameter)
        delta_sq, hit = min(candidates)
        drills[hit] -= 1
        drill_rounding_nm = max(drill_rounding_nm, delta_sq)
    assert not +drills

    regions = {}
    contours = {}
    cam_plane_delta = 0
    for layer, extension in zip(LAYERS, EXTENSIONS):
        name = board.GetLayerName(layer)
        gerber = cam / f"{board_path.stem}-{name.replace('.', '_')}.{extension}"
        flashes, regions[name] = via_flashes(gerber)
        expected = Counter((*xy(v.GetPosition()), v.GetWidth(layer)) for v in vias if v.FlashLayer(layer))
        assert Counter({key: count for key, count in flashes.items() if in_window(key[:2])}) == expected
        if any(data["kind"] == "plane" for data, _, _ in objects[layer]):
            assert regions[name] == 1
            contours[layer] = ground_contour(gerber)
            assert contours[layer]

    rows = []
    connection = board.GetConnectivity()
    for via in vias:
        q, net = xy(via.GetPosition()), via.GetNetname()
        radius = via.GetDrillValue() / 2
        layers = {}
        for layer in LAYERS:
            flash = via.GetWidth(layer) / 2 if via.FlashLayer(layer) else None
            distance, obstacle = nearest_foreign(objects[layer], q, net)
            plane = []
            for data, shape, _ in objects[layer]:
                if data["kind"] != "plane":
                    continue
                gap = shape.distance(q)
                assert data["net"] == "GND"
                delta = abs(gap - contour_distance(contours[layer], q))
                assert delta <= 100, (uid(via), board.GetLayerName(layer), gap, delta)
                cam_plane_delta = max(cam_plane_delta, delta)
                plane.append({
                    **data, "role": ("foreign_antipad" if data["net"] != net else
                                     "same_net_contact" if gap < (flash or radius) else "same_net_separated"),
                    "hole_gap_um": um(gap - radius),
                    "hole_gap_at_50_um": um(gap - radius - SHIFT),
                    "flash_gap_um": um(gap - flash) if flash and data["net"] != net else None,
                })
            layers[board.GetLayerName(layer)] = {
                "flash_diameter_um": um(2 * flash) if flash else None,
                "ring_um": um(flash - radius) if flash else None,
                "ring_at_50_um": um(flash - radius - SHIFT) if flash else None,
                "hole_to_foreign_um": um(distance - radius),
                "hole_to_foreign_at_50_um": um(distance - radius - SHIFT),
                "flash_to_foreign_um": um(distance - flash) if flash else None,
                "nearest_foreign": obstacle,
                "planes": plane,
            }
        front_balls = ball_search(connection, via, True)
        explicit_balls = ball_search(connection, via, False)
        min_gap = min(row["hole_to_foreign_um"] for row in layers.values())
        min_ring = min(row["ring_um"] for row in layers.values() if row["ring_um"] is not None)
        rows.append({
            "uuid": uid(via), "xy_mm": [v / 1e6 for v in q], "net": net,
            "drill_um": um(radius * 2), "front_balls": front_balls,
            "explicit_copper_balls": explicit_balls,
            "limiting_ring_layers": [n for n, r in layers.items() if r["ring_um"] == min_ring],
            "limiting_clearance_layers": [n for n, r in layers.items() if r["hole_to_foreign_um"] == min_gap],
            "min_ring_um": min_ring, "min_hole_to_foreign_um": min_gap,
            "min_ring_at_50_um": round(min_ring - 50, 3),
            "min_hole_to_foreign_at_50_um": round(min_gap - 50, 3),
            "layers": layers,
        })
    assert hashlib.sha256(board_path.read_bytes()).hexdigest() == before
    return rows, regions, drill_rounding_nm, math.ceil(cam_plane_delta)


def scenarios(rows):
    results = []
    assert rows
    for ring, gap, extra_radius in SCENARIOS:
        limits = [(round(min(row["min_ring_um"] - ring, row["min_hole_to_foreign_um"] - gap)
                         - extra_radius, 3), row["uuid"]) for row in rows]
        cap = min(value for value, _ in limits)
        results.append({
            "ring_threshold_um": ring, "hole_to_foreign_threshold_um": gap,
            "extra_drill_radius_um": extra_radius, "signed_radial_budget_um": cap,
            "margin_at_50_um": round(cap - 50, 3),
            "limiting_vias": [key for value, key in limits if value == cap],
            "passing_at_50": sum(value >= 50 for value, _ in limits),
            "per_via_budget_um": {key: value for value, key in limits},
        })
    return results


def checkpoint_checks(baseline, latest, usb):
    def signatures(drc):
        return Counter(
            (row["type"], row["severity"],
             tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in row["items"])))
            for row in drc["violations"]
        )

    def opens_by_net(drc):
        counts = Counter()
        for row in drc["unconnected_items"]:
            net_names = {re.search(r"\[([^\]]+)\]", obj["description"])[1] for obj in row["items"]}
            net, = net_names
            counts[net] += 1
        return counts

    assert signatures(baseline) == signatures(latest)
    assert opens_by_net(baseline) == opens_by_net(latest)
    assert len(latest["violations"]) == 121
    assert len(latest["unconnected_items"]) == 289
    assert usb["layout_sha256"] == PCB_SHA
    assert usb["validated_layout_pairs"] == 917 and usb["validated_selector_pairs"] == 4
    assert usb["remaining_minimum_joins"] == 289 and not usb["introduced_drc"]
    return {
        "drc_signatures_preserved": len(latest["violations"]),
        "remaining_minimum_joins": len(latest["unconnected_items"]),
        "open_nets_with_preserved_counts": len(opens_by_net(latest)),
        "layout_pairs_on_usb_copy": usb["validated_layout_pairs"],
        "selector_pairs_on_usb_copy": usb["validated_selector_pairs"],
        "closed_joins": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("cam", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("baseline_drc", type=Path)
    parser.add_argument("replayed_drc", type=Path)
    parser.add_argument("usb_verification", type=Path)
    args = parser.parse_args()
    rows, regions, drill_rounding_nm, cam_plane_delta_nm = audit(args.board, args.cam)
    report = {
        "checkpoint_checks": checkpoint_checks(*(json.loads(path.read_text()) for path in
             (args.baseline_drc, args.replayed_drc, args.usb_verification))),
        "pcb_sha256": PCB_SHA, "kicad": pcb.Version(), "window_mm": [24, 36, 0, 18],
        "study_shift_um": 50, "cam_regions": regions,
        "drill_export_max_coordinate_delta_nm": drill_rounding_nm,
        "cam_plane_distance_max_delta_nm": cam_plane_delta_nm,
        "scenarios": {
            name: scenarios(group) for name, group in (
                ("front_fanout", [r for r in rows if r["front_balls"]]),
                ("explicit_copper_to_u2", [r for r in rows if r["explicit_copper_balls"]]),
                ("all_through_vias_in_window", rows),
            )
        },
        "vias": rows,
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
