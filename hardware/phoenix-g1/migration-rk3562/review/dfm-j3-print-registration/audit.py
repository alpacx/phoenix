"""Reproduce the J3 stencil registration study with Python's standard library."""
from hashlib import sha256
from itertools import product
import json
from math import cos, hypot, radians, sin
from pathlib import Path
import re
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
PARENT = "fbd5c1968b02d0b0ef935e731940c9ec4f169d83"
MANIFEST = ROOT / "experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
DATUM = (67.5, 2.5)
WINDOW = (62, .5, 73, 4.5)
GUARD = (61.5, 0, 73.5, 5)


def checked(path):
    data = path.read_bytes()
    parent = subprocess.check_output(
        ["git", "-C", str(ROOT), "show", f"{PARENT}:./{path.relative_to(ROOT)}"]
    )
    assert data == parent, path.name
    return sha256(data).hexdigest()


def parse(source):
    stack = []
    for token in re.finditer(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', source):
        word = token[0]
        if word == "(":
            node = []
            if stack:
                stack[-1].append(node)
            stack.append(node)
        elif word == ")":
            node = stack.pop()
        else:
            stack[-1].append(word[1:-1] if word.startswith('"') else word)
    assert not stack
    return node


def children(node, key):
    return [item for item in node if isinstance(item, list) and item[0] == key]


def field(node, key):
    fields = children(node, key)
    assert len(fields) <= 1, key
    return fields[0][1:] if fields else []


def rotate(x, y, angle):
    return x*cos(angle)-y*sin(angle), x*sin(angle)+y*cos(angle)


def rect(x, y, w, h):
    return x-w/2, y-h/2, x+w/2, y+h/2


def grow(box, x, y):
    a, b, c, d = box
    return a-x, b-y, c+x, d+y


def intersect(a, b):
    overlap = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    return overlap if overlap[0] <= overlap[2] and overlap[1] <= overlap[3] else None


def distance(a, b):
    return hypot(max(a[0]-b[2], b[0]-a[2], 0), max(a[1]-b[3], b[1]-a[3], 0))


def bbox(points):
    x, y = zip(*points)
    return min(x), min(y), max(x), max(y)


def inventory(board, project):
    setup, = children(board, "setup")
    assert field(setup, "pad_to_mask_clearance") == ["0"]
    assert children(field(setup, "tenting"), "front") == [["front", "yes"]]
    rules = project["board"]["design_settings"]
    assert rules["rules"]["solder_mask_to_copper_clearance"] == 0
    assert not any("paste" in item[0] for item in setup if isinstance(item, list))
    assert all(not value for key, value in rules.get("defaults", {}).items()
               if "mask" in key or "paste" in key)
    pads, openings, conductors = {}, {}, {}
    for footprint in children(board, "footprint"):
        reference = next(p[2] for p in children(footprint, "property") if p[1] == "Reference")
        fx, fy, *fa = map(float, field(footprint, "at"))
        for pad in children(footprint, "pad"):
            layers = field(pad, "layers")
            front_copper = "F.Cu" in layers or "*.Cu" in layers
            front_mask = "F.Mask" in layers or "*.Mask" in layers
            if not (front_copper or front_mask or "F.Paste" in layers):
                continue
            x, y, *pa = map(float, field(pad, "at"))
            dx, dy = rotate(x, y, -radians(fa[0] if fa else 0))
            x, y = fx+dx, fy+dy
            w, h = map(float, field(pad, "size"))
            angle = radians(pa[0] if pa else 0)
            bounds = rect(x, y, w*abs(cos(angle))+h*abs(sin(angle)),
                          w*abs(sin(angle))+h*abs(cos(angle)))
            if not intersect(bounds, GUARD):
                continue
            assert not any("margin" in item[0] or item[0] == "primitives"
                           for node in (pad, footprint) for item in node if isinstance(item, list))
            name = f"{reference}.{pad[1]}"
            uuid, = field(pad, "uuid")
            if front_mask:
                openings[name] = bounds
            if front_copper and pad[2] != "np_thru_hole":
                conductors[uuid] = (name, field(pad, "net"), bounds)
            if reference == "J3":
                assert pad[2:4] == ["smd", "rect"] and not fa and not pa
                assert front_copper and front_mask and "F.Paste" in layers
                assert (w, h) == ((.23, .66) if pad[1].isdigit() else (.35, .66))
                assert intersect(bounds, WINDOW) == bounds
                pads[name] = (x, y, uuid, bounds)
    for via in children(board, "via"):
        if "F.Cu" not in field(via, "layers"):
            continue
        x, y = map(float, field(via, "at"))
        size, = map(float, field(via, "size"))
        bounds = rect(x, y, size, size)
        if intersect(bounds, GUARD):
            uuid, = field(via, "uuid")
            tenting = field(via, "tenting") or field(setup, "tenting")
            if children(tenting, "front") != [["front", "yes"]]:
                openings[uuid] = bounds
            conductors[uuid] = ("via", field(via, "net"), bounds)
    for track in children(board, "segment"):
        if field(track, "layer") != ["F.Cu"]:
            continue
        radius = float(field(track, "width")[0])/2
        bounds = grow(bbox(tuple(map(float, field(track, key))) for key in ("start", "end")),
                      radius, radius)
        if intersect(bounds, GUARD):
            uuid, = field(track, "uuid")
            conductors[uuid] = ("segment", field(track, "net"), bounds)
    for container in [board, *children(board, "footprint")]:
        for item in container:
            if not isinstance(item, list):
                continue
            if item[0] == "zone":
                assert not any(field(polygon, "layer") == ["F.Cu"]
                               for polygon in children(item, "filled_polygon"))
            if item[0] == "arc" or item[0].startswith(("gr_", "fp_")):
                assert not set(field(item, "layer")) & {"F.Cu", "F.Mask", "F.Paste"}
    assert set(pads) == ({f"J3.{i}" for i in range(1, 41)}
                         | {f"J3.MP{i}" for i in range(1, 5)})
    return pads, openings, conductors


def shift(box, dx, dy):
    return box[0]+dx, box[1]+dy, box[2]+dx, box[3]+dy


def corners(box):
    a, b, c, d = box
    return [(a, b), (c, b), (c, d), (a, d)]


def rotation_bound(box, angle):
    x, y = DATUM
    rx = max(abs(box[i]-x) for i in (0, 2))
    ry = max(abs(box[i]-y) for i in (1, 3))
    return ((1-cos(angle))*rx+sin(angle)*ry,
            (1-cos(angle))*ry+sin(angle)*rx)


def clip(poly, box):
    for axis, edge, sign in ((0, box[0], 1), (0, box[2], -1),
                              (1, box[1], 1), (1, box[3], -1)):
        output = []
        for a, b in zip(poly[-1:]+poly[:-1], poly):
            da, db = (a[axis]-edge)*sign, (b[axis]-edge)*sign
            if (da >= 0) != (db >= 0):
                t = da/(da-db)
                output.append(tuple(u+t*(v-u) for u, v in zip(a, b)))
            if db >= 0:
                output.append(b)
        poly = output
    return poly


def sampled_coverage(box, m, s, angle):
    """Exact polygon intersections at signed corners and at the nominal angle."""
    w, h = box[2]-box[0], box[3]-box[1]
    result = []
    for theta in sorted({-angle, 0, angle}):
        rotated = [rotate(x-DATUM[0], y-DATUM[1], theta) for x, y in corners(box)]
        for mx, my, sx, sy in product((-1, 1), repeat=4):
            exposed = intersect(box, shift(box, mx*m[0], my*m[1]))
            paste = [(x+DATUM[0]+sx*s[0], y+DATUM[1]+sy*s[1]) for x, y in rotated]
            polygon = clip(paste, exposed)
            # Shift close to the origin before computing the shoelace sum.
            polygon = [(x-box[0], y-box[1]) for x, y in polygon]
            area = abs(sum(x*v-y*u for (x, y), (u, v) in
                           zip(polygon, polygon[1:]+polygon[:1])))/2
            result.append((area/(w*h), (mx*m[0], my*m[1], sx*s[0], sy*s[1], theta)))
    return min(result)


def envelope(pads, openings, conductors, mask, stencil, degrees, sample=False):
    angle = radians(degrees)
    exposed = []
    for aperture, bounds in openings.items():
        for uuid, (item, net, copper) in conductors.items():
            overlap = intersect(grow(bounds, *mask), copper)
            if overlap:
                exposed.append((aperture, item, uuid, net, overlap))

    result = {}
    for name, (x, y, uuid, box) in pads.items():
        w, h = box[2]-box[0], box[3]-box[1]
        rotation = rotation_bound(box, angle)
        # Compare upper and lower edges across copper, mask and inset paste.
        losses = [max(m+s+r, 2*r) for m, s, r in zip(mask, stencil, rotation)]
        coverage = max(0, 1-losses[0]/w)*max(0, 1-losses[1]/h)
        paste = grow(box, *(s+r for s, r in zip(stencil, rotation)))
        # Every opening that can expose copper within 0.25 mm is inventoried.
        assert intersect(grow(paste, .25+mask[0], .25+mask[1]), GUARD) == grow(
            paste, .25+mask[0], .25+mask[1])
        net = conductors[uuid][1]
        clearance, aperture, item, foreign_uuid = min(
            (distance(paste, bounds), aperture, item, other)
            for aperture, item, other, other_net, bounds in exposed
            if other != uuid and (aperture != name or item in openings or other_net != net)
        )
        result[name] = {"xy_mm": (x, y), "uuid": uuid, "net": net,
                        "copper_exposed_paste_fraction_lower_bound": coverage,
                        "foreign_copper_clearance_lower_bound_mm": clearance,
                        "limiting_aperture": aperture, "limiting_copper": item,
                        "limiting_copper_uuid": foreign_uuid}
        if sample:
            fraction, pose = sampled_coverage(box, mask, stencil, angle)
            assert fraction+1e-10 >= coverage
            result[name]["lowest_corner_paste_fraction"] = fraction
            result[name]["lowest_corner_pose_mask_xy_stencil_xy_mm_and_angle_rad"] = pose
    return result


def extrema(rows):
    coverage_key = "copper_exposed_paste_fraction_lower_bound"
    clearance_key = "foreign_copper_clearance_lower_bound_mm"
    coverage = min(row[coverage_key] for row in rows.values())
    clearance = min(row[clearance_key] for row in rows.values())
    return {"minimum_fraction": coverage, "minimum_clearance_mm": clearance,
            "coverage_limiters": [name for name, row in rows.items()
                                  if abs(row[coverage_key]-coverage) < 1e-9],
            "clearance_limiters": [name for name, row in rows.items()
                                   if abs(row[clearance_key]-clearance) < 1e-9],
            "passes": coverage >= .8-1e-10 and clearance >= .1-1e-10}


def main():
    hashes = {MANIFEST.name: checked(MANIFEST)}
    assert hashes[MANIFEST.name] == MANIFEST_SHA
    manifest = json.loads(MANIFEST.read_text())
    source = MANIFEST.parent/manifest["board"]
    project, rules = (source.with_suffix(ext) for ext in (".kicad_pro", ".kicad_dru"))
    for path in (source, project, rules):
        hashes[path.name] = checked(path)
    assert hashes[source.name] == manifest["sha256"]
    assert not re.search(r"mask|paste", rules.read_text(), re.I)
    with TemporaryDirectory(prefix="phoenix-j3-print-") as directory:
        for path in (source, project, rules):
            copyfile(path, Path(directory)/path.name)
        board, settings = [(Path(directory)/path.name).read_text() for path in (source, project)]
        pads, openings, conductors = inventory(parse(board), json.loads(settings))
    contacts = {name: pad for name, pad in pads.items() if not name.startswith("J3.MP")}
    anchors = {name: pad for name, pad in pads.items() if name not in contacts}
    configurations = {
        "nominal": ((0, 0), (0, 0), 0),
        "mask_only_30um": ((.030, .030), (0, 0), 0),
        "stencil_only_30um": ((0, 0), (.030, .030), 0),
        "rotation_only_0.10deg": ((0, 0), (0, 0), .10),
        "recommended_combined": ((.015, .020), (.012, .015), .10),
        "combined_20um_both": ((.020, .020), (.020, .020), .10),
        "combined_25um_both": ((.025, .025), (.025, .025), .10),
        "recommended_stencil_x_increased_to_20um": ((.015, .020), (.020, .015), .10),
        "recommended_rotation_increased_to_0.25deg": ((.015, .020), (.012, .015), .25),
        "x_only_at_46um": ((.046, 0), (0, 0), 0),
    }
    scenarios = {}
    for name, (mask, stencil, angle) in configurations.items():
        rows = envelope(contacts, openings, conductors, mask, stencil, angle, sample=True)
        summary = extrema(rows)
        summary.update(mask_xy_mm=mask, stencil_xy_mm=stencil, stencil_angle_deg=angle,
                       lowest_sampled_fraction=min(row["lowest_corner_paste_fraction"]
                                                   for row in rows.values()))
        scenarios[name] = summary
        if name == "recommended_combined":
            recommended_rows = rows
    assert abs(scenarios["nominal"]["minimum_clearance_mm"]-.170) < 1e-9
    assert scenarios["recommended_combined"]["passes"]
    assert scenarios["x_only_at_46um"]["passes"]
    for key in ("combined_20um_both", "combined_25um_both",
                "recommended_stencil_x_increased_to_20um",
                "recommended_rotation_increased_to_0.25deg"):
        assert scenarios[key]["lowest_sampled_fraction"] < .8

    mask, stencil, angle = configurations["recommended_combined"]
    anchor_rows = envelope(anchors, openings, conductors, mask, stencil, angle, sample=True)
    assert extrema(anchor_rows)["passes"]

    # At fixed mask, stencil Y and angle, solve the area bound for stencil X.
    x_limits = {}
    for name, (_, _, _, box) in contacts.items():
        w, h = box[2]-box[0], box[3]-box[1]
        rx, ry = rotation_bound(box, radians(angle))
        remaining_y = h-max(mask[1]+stencil[1]+ry, 2*ry)
        x_limits[name] = w*(1-.8*h/remaining_y)-mask[0]-rx
    x_limit = min(x_limits.values())
    limit_rows = envelope(contacts, openings, conductors, mask, (x_limit, stencil[1]), angle)
    assert extrema(limit_rows)["passes"]
    for path in (source, project, rules):
        assert sha256(path.read_bytes()).hexdigest() == hashes[path.name]
    data = {"git_parent": PARENT, "input_sha256": hashes, "datum_mm": DATUM,
            "window_mm": WINDOW, "inventory_guard_mm": GUARD,
            "front_mask_openings": openings, "front_copper_items": len(conductors),
            "criteria": {"area_fraction": .8, "foreign_clearance_mm": .1},
            "scenarios": scenarios, "recommended_per_pad": recommended_rows,
            "recommended_anchor_checks": anchor_rows,
            "stencil_x_bound_with_other_recommended_limits": {
                "mm": x_limit, "summary": extrema(limit_rows)},
            "nominal_contact_size_mm": [.23, .66],
            "checkpoint_open_nets": manifest["open_nets"],
            "checkpoint_drc_counts": manifest["drc_counts"],
            "checkpoint_verified_pairs": len(manifest["verified_pairs"]),
            "checkpoint_open_joins_before_and_after": manifest["remaining_minimum_joins"],
            "closed_joins": 0}
    print(json.dumps(data, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
