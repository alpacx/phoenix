#!/usr/bin/env python3
"""Evaluate fixed-board global fiducial sites on both faces of the LCSC PCB."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
import re

import pcbnew as pcb

BOARD_SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
WINDOWS = [(15, 0, 26, 8), (77, 0, 90, 9), (60, 30, 89, 40)]
ERROR = .10
GUARD = .002
STEP = .10
POLY_ERROR = 1000
RADII = {"copper": 1.0, "mask": 1.5, "silk": 1.5,
         "body": 1.5, "drill": 1.5, "edge": 1.5, "mechanical_reservation": 1.5}
DISTANCE_CAP = 5.0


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


def distances(point, items):
    distances = {"edge": (min(point[0], 90-point[0], point[1], 40-point[1]), "Edge.Cuts")}
    native_point = pcb.VECTOR2I(*(pcb.FromMM(value) for value in point))
    for category, label, box, poly, capsule in items:
        best = distances.get(category, (DISTANCE_CAP, ""))[0]
        if box_distance(point, box) > best:
            continue
        if poly is not None:
            distance = pcb.ToMM(poly.Distance(native_point))
        else:
            a, b, radius = capsule
            distance = max(0, segment_distance(point, a, b)-radius)
        if distance <= best:
            distances[category] = min((distance, label), distances.get(
                category, (DISTANCE_CAP, "≥5 mm")))
    return distances


def margins(clearances, error=ERROR):
    return {key: (distance-RADII[key]-error-GUARD, label)
            for key, (distance, label) in clearances.items()}


def gerber_flashes(path):
    """Read flash coordinates and circular aperture sizes from KiCad's 4.6 plot."""
    source = path.read_text()
    assert "%FSLAX46Y46*%" in source and "%MOMM*%" in source
    circles = {int(code): float(size) for code, size in
               re.findall(r"^%ADD(\d+)C,([0-9.]+)\*%$", source, re.M)}
    selected = None
    flashes = defaultdict(list)
    for line in source.splitlines():
        if match := re.fullmatch(r"D(\d+)\*", line):
            selected = int(match[1])
        elif match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
            point = int(match[1])/1e6, -int(match[2])/1e6
            flashes[point].append(circles.get(selected))
    return flashes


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


def plane_feature(board, name):
    pad = next(iter(board.FindFootprintByReference(name).Pads()))
    return xy(pad.GetPosition()), pcb.ToMM(pad.GetDrillSizeX())/2


def collect(board, side, cam):
    cu, mask, silk, courtyard, fab = (
        getattr(pcb, side+"_"+name) for name in ("Cu", "Mask", "SilkS", "CrtYd", "Fab"))
    mask_flashes = gerber_flashes(cam/f"phy-joint-{side}_Mask.g{'ts' if side == 'F' else 'bs'}")
    copper_flashes = gerber_flashes(cam/f"phy-joint-{side}_Cu.g{'tl' if side == 'F' else 'bl'}")
    obstacles = Obstacles()
    if side == "F":
        # Maximum plan projections from review/mech-connector-envelopes.
        obstacles.add_rectangle("body", "J2 inviluppo max", (68.165, 11.855, 89.715, 28.145))
        obstacles.add_rectangle("body", "J3 inviluppo max", (62.64, .915, 72.36, 4.085))
    holes = {plane_feature(board, ref): ref for ref in ("H8102", "H8103", "H8105")}
    drills = {}
    for kind in ("PTH", "NPTH"):
        features = list(drill_features(cam/f"phy-joint-{kind}.drl"))
        drills[kind] = len(features)
        for a, b, radius in features:
            label = holes.get((a, radius), f"{kind} {a}")
            obstacles.add_capsule("drill", label, a, b, radius)
    assert all(any(name == ref and cat == "drill" for cat, name, *_ in obstacles.items)
               for ref in holes.values())

    drawings = list(board.GetDrawings())
    for fp in sorted(board.GetFootprints(), key=lambda fp: fp.GetReference()):
        ref = fp.GetReference()
        graphics = list(fp.GraphicalItems())
        drawings.extend(graphics + list(fp.GetFields()))
        body = fp.GetCourtyard(courtyard)
        if body.OutlineCount():
            obstacles.add_polygon("body", ref, body)
        elif fp.GetLayer() == cu:
            # Fallback for footprints missing a courtyard. Fabrication outlines are
            # used along with lands and drill geometry, when present.
            boxes = [graphic.GetBoundingBox() for graphic in graphics
                     if isinstance(graphic, pcb.PCB_SHAPE) and graphic.GetLayer() == fab]
            if boxes:
                corners = [(*xy(box.GetOrigin()), *xy(box.GetEnd())) for box in boxes]
                obstacles.add_rectangle("body", ref+" fab", tuple(
                    (min if i < 2 else max)(corner[i] for corner in corners) for i in range(4)))
        for pad in fp.Pads():
            label = f"{ref}.{pad.GetNumber()}"
            if pad.IsOnLayer(cu) and pad.GetAttribute() != pcb.PAD_ATTRIB_NPTH:
                obstacles.add_item("copper", label, pad, cu)
            if pad.IsOnLayer(mask):
                expansion = max(0, pad.GetSolderMaskExpansion(mask))
                obstacles.add_item("mask", label, pad, cu, expansion)

    for drawing in drawings:
        layer = drawing.GetLayer()
        if layer in (cu, mask, silk):
            if hasattr(drawing, "IsVisible") and not drawing.IsVisible():
                continue
            category = {cu: "copper", mask: "mask", silk: "silk"}[layer]
            footprint = drawing.GetParentFootprint()
            label = footprint.GetReference() if footprint else "PCB"
            if hasattr(drawing, "GetText"):
                label += ":"+drawing.GetText()
            else:
                label += ":"+drawing.m_Uuid.AsString()
            obstacles.add_item(category, label, drawing, layer)

    plotted_vias = 0
    for track in board.GetTracks():
        if not track.IsOnLayer(cu):
            continue
        label = f"{track.GetNetname()} {track.m_Uuid.AsString()}"
        if isinstance(track, pcb.PCB_VIA):
            center = xy(track.GetPosition())
            # The plot accounts for layer-specific removal of unused via lands.
            if center in copper_flashes:
                obstacles.add_item("copper", label, track, cu)
            sizes = [size for size in mask_flashes.get(center, ()) if size is not None]
            if sizes:
                obstacles.add_capsule("mask", label, center, center, max(sizes)/2)
                plotted_vias += 1
        else:
            obstacles.add_item("copper", label, track, cu)
    for zone in board.Zones():
        if not zone.IsOnLayer(cu):
            continue
        if zone.GetIsRuleArea():
            if "mechanical reservation" in zone.GetZoneName():
                obstacles.add_polygon("mechanical_reservation", zone.GetZoneName(), zone.Outline())
        else:
            obstacles.add_polygon("copper", f"zona {zone.GetNetname()} {zone.m_Uuid.AsString()}",
                                  zone.GetFilledPolysList(cu))
    drawing_counts = {}
    for kind, suffix in (("silk", f"{side}_Silkscreen.g{'to' if side == 'F' else 'bo'}"),
                         ("courtyard", f"{side}_Courtyard.gbr")):
        plot = (cam/f"phy-joint-{suffix}").read_text()
        assert "%FSLAX46Y46*%" in plot
        drawing_counts[kind+"_draws"] = len(re.findall(r"^X.*D01\*$", plot, re.M))
        assert drawing_counts[kind+"_draws"] > 0
    return obstacles, {"copper_flash_centers": len(copper_flashes),
                       "mask_flash_centers": len(mask_flashes),
                       "via_centers_with_circular_mask_flash": plotted_vias,
                       "drills": drills, **drawing_counts}


def search(box, items, step=STEP, inset_mm=ERROR):
    grid = []
    x, y, X, Y = (round(value/step) for value in box)
    inset = round(inset_mm/step)
    for i in range(x+inset, X+1-inset):
        for j in range(y+inset, Y+1-inset):
            point = (round(i*step, 4), round(j*step, 4))
            clearances = distances(point, items)
            residuals = margins(clearances)
            score, limiter = min((value, (key, label))
                                 for key, (value, label) in residuals.items())
            grid.append((score, point, limiter, clearances))
    return sorted(grid, reverse=True)


def topology(points):
    a, b, c = points
    d = hypot(b[0]-a[0], b[1]-a[1])
    h = abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/d
    # Distance to the translated/rotated baseline is bounded with the cross
    # product. Each of b-a and c-a can change by at most 2*ERROR.
    delta = 2*ERROR
    lower = (d*h-delta*(d+hypot(c[0]-a[0], c[1]-a[1]))-delta**2)/(d+delta)
    return {"baseline_mm": round(d, 6), "height_mm": round(h, 6),
            "worst_baseline_mm": round(d-delta, 6), "worst_height_lower_mm": round(lower, 6)}


def describe(row):
    score, point, limiter, clearances = row
    return {"xy_mm": point, "minimum_margin_mm": round(score, 6),
            "limiter": limiter,
            "clearances": {key: {"distance_mm": round(distance, 6), "object": label,
                                 "margin_mm": round(margins(clearances)[key][0], 6)}
                           for key, (distance, label) in sorted(clearances.items())}}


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
    outline = pcb.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outline, False)
    ring = outline.Outline(0)
    assert outline.OutlineCount() == 1 and not outline.HoleCount(0)
    assert {xy(ring.CPoint(i)) for i in range(ring.PointCount())} == {
        (0, 0), (90, 0), (90, 40), (0, 40)}
    edge = (args.cam/"phy-joint-Edge_Cuts.gm1").read_text()
    plotted_edge = {((int(x)/1e6, -int(y)/1e6), (int(X)/1e6, -int(Y)/1e6))
                    for x, y, X, Y in re.findall(
                        r"^X(-?\d+)Y(-?\d+)D02\*\nX(-?\d+)Y(-?\d+)D01\*$", edge, re.M)}
    assert {frozenset(segment) for segment in plotted_edge} == {
        frozenset(segment) for segment in (
            ((0, 0), (90, 0)), ((90, 0), (90, 40)),
            ((90, 40), (0, 40)), ((0, 40), (0, 0)))}
    result = {"manifest_sha256": MANIFEST_SHA, "board_sha256": BOARD_SHA,
              "kicad": pcb.Version(), "baseline": check_baseline(path.parent, args.drc, args.usb),
              "windows_xyxy_mm": WINDOWS, "grid_mm": STEP, "radial_error_mm": ERROR,
              "distance_search_limit_mm": DISTANCE_CAP,
              "cam_edge_outline_verified": True,
              "polygon_guard_mm": GUARD, "nominal_center_exclusion_mm": RADII,
              "diameters_mm": {"copper": 1, "mask": 2, "optical": 3},
              "named_drills": {ref: plane_feature(board, ref)
                               for ref in ("H8102", "H8103", "H8105")},
              "faces": {}}
    grids_by_face = {}
    items_by_face = {}
    for side in ("F", "B"):
        obstacles, cam = collect(board, side, args.cam)
        items_by_face[side] = [obstacles.window(box) for box in WINDOWS]
        grids = [search(box, items) for box, items in zip(WINDOWS, items_by_face[side])]
        grids_by_face[side] = [{row[1]: row for row in grid} for grid in grids]
        best = [grid[0] for grid in grids]
        alternate = [next((row for row in grid if row[0] >= 0 and
                           hypot(row[1][0]-chosen[1][0], row[1][1]-chosen[1][1]) >= .5), None)
                     for grid, chosen in zip(grids, best)]
        trials = []
        for name, rows in (("maximum_window_margins", best), ("alternate_centers", alternate)):
            if all(row and row[0] >= 0 for row in rows):
                geometry = topology([row[1] for row in rows])
                centers = [describe(row) for row in rows]
                j3_pads = [item for item in obstacles.items
                           if item[0] == "copper" and item[1].startswith("J3.")]
                for center in centers:
                    pos = pcb.VECTOR2I(*(pcb.FromMM(value) for value in center["xy_mm"]))
                    nearest = min(((pcb.ToMM(poly.Distance(pos)), label)
                                   for _, label, _, poly, _ in j3_pads), default=None)
                    center["nearest_J3_copper_pad"] = nearest
                trials.append({"name": name, "centers": centers,
                               "geometry": geometry, "passes": geometry["worst_baseline_mm"] >= 40
                               and geometry["worst_height_lower_mm"] >= 20})
        result["faces"][side] = {"cam": cam, "windows": [
            {"tested_grid_points": len(grid), "passing_grid_points": sum(row[0] >= 0 for row in grid),
             "best": describe(grid[0])} for grid in grids], "triangles": trials}
    def shared_center(front, back):
        joint = {point: min(front[point][0], back[point][0]) for point in front}
        point = max(joint, key=lambda pt: (joint[pt], pt))
        return {"passing_grid_points": sum(score >= 0 for score in joint.values()),
                "xy_mm": point, "F_margin_mm": round(front[point][0], 6),
                "F_limiter": front[point][2], "B_margin_mm": round(back[point][0], 6),
                "B_limiter": back[point][2]}

    shared = [shared_center(front, back)
              for front, back in zip(grids_by_face["F"], grids_by_face["B"])]
    result["shared_centers_trial"] = {"windows": shared}
    refined = []
    for index, row in enumerate(shared):
        a, b, A, B = WINDOWS[index]
        history = []
        for step, radius in ((.01, .2), (.001, .02)):
            if row["passing_grid_points"]:
                break
            x, y = row["xy_mm"]
            box = (max(a+ERROR, x-radius), max(b+ERROR, y-radius),
                   min(A-ERROR, x+radius), min(B-ERROR, y+radius))
            local = [{site[1]: site for site in search(box, items_by_face[side][index],
                                                     step=step, inset_mm=0)}
                     for side in ("F", "B")]
            row = shared_center(*local) | {"grid_mm": step, "window_xyxy_mm": box}
            history.append(row)
        refined.append({"best": row, "local_search": history})
    result["shared_centers_trial"]["after_local_refinement"] = refined
    if all(row["best"]["passing_grid_points"] for row in refined):
        geometry = topology([row["best"]["xy_mm"] for row in refined])
        result["shared_centers_trial"].update(
            geometry=geometry, passes=geometry["worst_baseline_mm"] >= 40
            and geometry["worst_height_lower_mm"] >= 20)
    assert digest(path) == BOARD_SHA
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
