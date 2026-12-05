"""Measure underside selective-solder access on the immutable LCSC checkpoint."""
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import sys
import tempfile

LAYOUT = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
BOARD_SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
WINDOW = (0, 12, 12, 28)
XY = 0.25


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blocks(text, depth, names):
    indent = "\t" * depth
    return re.findall(rf"^{indent}\((?:{names})\b.*?^{indent}\)", text, re.M | re.S)


def field(block, name):
    match = re.search(r"\(" + name + r" ([^()\n]+)", block)
    return match[1].strip().strip('"') if match else None


def numbers(block, name):
    return tuple(map(float, field(block, name).split()))


def rotate(x, y, angle):
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return x*c + y*s, -x*s + y*c


def placed(x, y, origin, angle):
    dx, dy = rotate(x, y, angle)
    return origin[0] + dx, origin[1] + dy


def box(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)


def within_window(bounds):
    x0, y0, x1, y1 = bounds
    return x0 <= WINDOW[1] and x1 >= WINDOW[0] and y0 <= WINDOW[3] and y1 >= WINDOW[2]


def rectangle_distance(point, bounds):
    x, y = point
    x0, y0, x1, y1 = bounds
    return math.hypot(max(x0-x, x-x1, 0), max(y0-y, y-y1, 0))


def segment_distance(point, start, end):
    dx, dy = end[0]-start[0], end[1]-start[1]
    length_sq = dx*dx + dy*dy
    if not length_sq:
        return math.dist(point, start)
    t = ((point[0]-start[0])*dx + (point[1]-start[1])*dy) / length_sq
    t = max(0, min(1, t))
    return math.dist(point, (start[0]+t*dx, start[1]+t*dy))


def capsule(kind, label, start, end, radius, uuid=None):
    x0, y0, x1, y1 = box((start, end))
    return (kind, label, uuid, (x0-radius, y0-radius, x1+radius, y1+radius),
            lambda point: max(0, segment_distance(point, start, end)-radius))


def pad_shape(kind, label, center, size, angle, shape, ratio, uuid):
    w, h = size
    bounds = box(placed(x*w/2, y*h/2, center, angle) for x in (-1, 1) for y in (-1, 1))
    if shape in ("circle", "oval"):
        radius = min(w, h)/2
    elif shape == "roundrect":
        radius = min(w, h)*ratio
    else:
        radius = 0
    hw, hh = w/2-radius, h/2-radius

    def distance(point):
        local = rotate(point[0]-center[0], point[1]-center[1], -angle)
        return max(0, rectangle_distance(local, (-hw, -hh, hw, hh))-radius)

    return kind, label, uuid, bounds, distance


def read_geometry(board):
    assert "(pad_to_mask_clearance 0)" in board
    assert "(tenting\n\t\t\t(front yes)\n\t\t\t(back yes)" in board
    assert not re.search(r"\(solder_mask_margin|\(layer \"B.Mask\"\)", board)
    edges = [item for item in blocks(board, 1, "gr_line") if field(item, "layer") == "Edge.Cuts"]
    assert len(edges) == 4
    assert len(blocks(board, 1, "footprint")) == 378
    assert len(blocks(board, 1, "segment")) == 8181
    assert len(blocks(board, 1, "via")) == 714
    outline = [frozenset(numbers(item, key) for key in ("start", "end")) for item in edges]
    corners = ((0, 0), (90, 0), (90, 40), (0, 40))
    assert set(outline) == {frozenset((corners[i-1], point)) for i, point in enumerate(corners)}
    assert all(field(item, "layer") != "B.Cu" for item in blocks(board, 1, "zone"))
    copper, access, targets = [], [], []
    for fp in blocks(board, 1, "footprint"):
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
        fx, fy, *fa = numbers(fp, "at")
        mount = fa[0] if fa else 0
        courtyard = []
        for item in blocks(fp, 2, "fp_\w+"):
            if field(item, "layer") != "B.CrtYd":
                continue
            kind = item.split()[0].lstrip("(")
            if kind == "fp_circle":
                origin, edge = numbers(item, "center"), numbers(item, "end")
                x, y = placed(*origin, (fx, fy), mount)
                radius = math.dist(origin, edge)
                courtyard.extend(((x-radius, y-radius), (x+radius, y+radius)))
                continue
            if kind == "fp_poly":
                vertices = re.findall(r"\(xy ([^()]+)\)", item)
                assert len(vertices) >= 3
                courtyard.extend(placed(*map(float, p.split()), (fx, fy), mount)
                                 for p in vertices)
                continue
            assert kind in ("fp_rect", "fp_line"), kind
            start, end = [numbers(item, key) for key in ("start", "end")]
            local_points = ((start[0], start[1]), (end[0], end[1]))
            if kind == "fp_rect":
                local_points += ((start[0], end[1]), (end[0], start[1]))
            courtyard.extend(placed(*p, (fx, fy), mount) for p in local_points)
        if courtyard:
            bounds = box(courtyard)
            access.append(("B.CrtYd", ref, None, bounds,
                           lambda point, b=bounds: rectangle_distance(point, b)))
        for pad in blocks(fp, 2, "pad"):
            name, kind, shape = re.search(r'\(pad "([^"]*)" (\S+) (\S+)', pad).groups()
            layers = re.findall(r'"([^"]+)"', re.search(r"\(layers ([^()]+)\)", pad)[1])
            px, py, *pa = numbers(pad, "at")
            angle = pa[0] if pa else 0
            center = placed(px, py, (fx, fy), mount)
            uuid = field(pad, "uuid")
            label = f"{ref}.{name}"
            offset = numbers(pad, "offset") if field(pad, "offset") else (0, 0)
            land_center = placed(*offset, center, angle)
            size = numbers(pad, "size")
            ratio = float(field(pad, "roundrect_rratio") or 0)
            land = pad_shape("B.Cu", label, land_center, size, angle, shape, ratio, uuid)
            if within_window(land[3]) and set(layers) & {"B.Cu", "*.Cu", "B.Mask", "*.Mask"}:
                assert shape in ("rect", "roundrect", "oval", "circle"), (label, shape)
            if set(layers) & {"B.Cu", "*.Cu"} and kind != "np_thru_hole":
                copper.append(land)
            if set(layers) & {"B.Mask", "*.Mask"}:
                access.append(("B.Mask", *land[1:]))
            if kind in ("thru_hole", "np_thru_hole"):
                drill = tuple(map(float, field(pad, "drill").removeprefix("oval ").split()))
                if len(drill) == 1:
                    drill = drill * 2
                access.append(pad_shape("PTH" if kind == "thru_hole" else "NPTH", label,
                                        center, drill, angle, "oval", 0, uuid))
                if ref == "J1" and name == "SH":
                    assert field(pad, "net") == "USB_SHIELD" and angle == 270
                    targets.append((center, land_center, drill[::-1], size[::-1], uuid))
    for item in blocks(board, 1, "segment|via"):
        uuid = field(item, "uuid")
        label = field(item, "net")
        if item.startswith("\t(segment"):
            if field(item, "layer") == "B.Cu":
                copper.append(capsule("B.Cu piste", label, numbers(item, "start"),
                                      numbers(item, "end"), float(field(item, "width"))/2, uuid))
        elif "B.Cu" in field(item, "layers"):
            center = numbers(item, "at")
            radius = float(field(item, "size"))/2
            copper.append(capsule("B.Cu vie", label, center, center, radius, uuid))
            tenting = re.search(r"\(tenting\s+\(front \w+\)\s+\(back (yes|no)\)", item)
            if tenting and tenting[1] == "no":
                access.append(capsule("B.Mask", f"via {label}", center, center, radius, uuid))
            # Include even nominally tented drills in the support exclusion.
            drill_kind = "PTH via aperta" if tenting and tenting[1] == "no" else "PTH via"
            access.append(capsule(drill_kind, label, center, center,
                                  float(field(item, "drill"))/2, uuid))
    return ([a for a in access if within_window(a[3])],
            [c for c in copper if within_window(c[3])], sorted(targets))


def closest(items, point, excluded):
    return sorted(((distance(point), kind, label, uuid)
                   for kind, label, uuid, bounds, distance in items if uuid != excluded), key=lambda row: row[:3])


def hit(row):
    distance, kind, label, uuid = row
    return dict(distance_mm=round(distance, 6), layer=kind, object=label, uuid=uuid)


def covering_radius(point, center, size):
    half_axis = (size[0]-size[1])/2
    return max(math.dist(point, (center[0]+dx, center[1]))
               for dx in (-half_axis, half_axis)) + size[1]/2 + XY


def placement_limits(access, target_uuid, point, center, land, slot, opening):
    mask_radius = covering_radius(point, land, opening)
    slot_radius = covering_radius(point, center, slot)
    edge = (point[0], "Edge.Cuts", "x=0", None)
    others = closest(access, point, target_uuid)
    obstacle = min(edge, others[0])
    max_radius = obstacle[0] - XY
    return dict(
        xy_mm=[round(v, 6) for v in point],
        min_wet_diameter_mm=round(2*slot_radius, 6),
        min_mask_inner_diameter_mm=round(2*mask_radius, 6),
        max_outer_diameter_mm=round(2*max_radius, 6),
        max_radial_lip_mm=round(max_radius-mask_radius, 6),
        slot_margin_mm=round(max_radius-slot_radius, 6),
        first_obstacle=hit(obstacle),
        nearest_by_layer=[hit(next(row for row in others if row[1] == layer))
                          for layer in sorted({row[1] for row in others})],
    )


def oblong_mask_support(access, land, opening, uuid):
    # Cover the swept B.Mask capsule with a constant-width lip. Distance to
    # every closed obstacle is 1-Lipschitz along the sampled center segment.
    half_axis = (opening[0]-opening[1])/2
    count = math.ceil(2*half_axis/0.005)
    step = 2*half_axis/count
    hits = []
    for i in range(count+1):
        point = (land[0]-half_axis+i*step, land[1])
        hits.append(min((point[0], "Edge.Cuts", "x=0", None),
                        closest(access, point, uuid)[0]))
    limit = min(hits)
    radius = opening[1]/2 + XY
    return dict(inner_capsule_xy_mm=[v+2*XY for v in opening],
                radial_lip_lower_bound_mm=round(limit[0]-step/2-radius-XY, 6),
                radial_lip_upper_bound_mm=round(limit[0]-radius-XY, 6),
                limiting_sample=hit(limit), sample_pitch_mm=round(step, 6))


def offset_search(access, target):
    center, land, slot, opening, uuid = target
    best = None
    for i in range(-40, 41):
        for j in range(-40, 41):
            point = (land[0]+i*0.025, land[1]+j*0.025)
            obstacle = min(point[0], closest(access, point, uuid)[0][0])
            lip = obstacle-XY-covering_radius(point, land, opening)
            if best is None or lip > best[0]:
                best = (lip, point)
    return dict(search_half_width_mm=1, pitch_mm=0.025,
                **placement_limits(access, uuid, best[1], center, land, slot, opening))


def evaluate(access, copper, target):
    center, land, slot, opening, uuid = target
    assert abs(center[1]-land[1]) < 1e-8
    placements = [
        dict(center=name, **placement_limits(access, uuid, point, center, land, slot, opening))
        for name, point in (("slot_center", center), ("mask_center", land))
    ]
    tent_ok = [item for item in access if item[0] != "PTH via"]
    tenting = placement_limits(tent_ok, uuid, land, center, land, slot, opening)
    return dict(uuid=uuid, slot_xy_mm=slot, mask_xy_mm=opening,
                slot_capsule_swept_xy_mm=[v+2*XY for v in slot],
                mask_capsule_swept_xy_mm=[v+2*XY for v in opening],
                mask_left_edge_gap_mm=round(land[0]-opening[0]/2, 6),
                edge_only_lip_bound_mm=round(land[0]-opening[0]/2-2*XY, 6),
                nearest_copper=[hit(row) for row in closest(copper, center, uuid)[:5]],
                placements=placements, intact_tenting_sensitivity=tenting,
                offset_circle=offset_search(access, target),
                oblong_mask_support=oblong_mask_support(access, land, opening, uuid))


def main(output):
    manifest_path = LAYOUT / "layout-eth-cfg-ext-lcsc.json"
    assert sha(manifest_path) == MANIFEST_SHA
    manifest = json.loads(manifest_path.read_text())
    source = LAYOUT / manifest["board"]
    assert sha(source) == manifest["sha256"] == BOARD_SHA
    with tempfile.TemporaryDirectory(prefix="phoenix-j1-") as work:
        private = Path(work) / source.name
        shutil.copyfile(source, private)
        assert sha(private) == BOARD_SHA
        access, copper, targets = read_geometry(private.read_text())
        assert len(targets) == 4
        expected = [(1.77, 15.38), (1.77, 24.62), (7.13, 15.68), (7.13, 24.32)]
        assert [tuple(round(x, 6) for x in target[0]) for target in targets] == expected
        measurement = dict(
            manifest_sha256=MANIFEST_SHA, board_sha256=BOARD_SHA, window_mm=WINDOW,
            radial_xy_tolerance_mm=XY, electrical_closures=0,
            baseline_open_joins=manifest["remaining_minimum_joins"],
            baseline_drc=manifest["drc_counts"],
            access_objects=len(access), copper_objects=len(copper),
            tabs=[evaluate(access, copper, target) for target in targets],
        )
        assert sha(private) == sha(source) == BOARD_SHA
        assert sha(manifest_path) == MANIFEST_SHA
    output.write_text(json.dumps(measurement, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
