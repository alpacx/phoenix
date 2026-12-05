"""Reproduce the read-only Phoenix X-ray study with Python 3 (stdlib only)."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
import re
import shutil
import tempfile

OUT = Path(__file__).resolve().parent
EXP = OUT.parents[1] / "experiments" / "phy-power-parallel"
MANIFEST = EXP / "layout-eth-cfg-ext-lcsc.json"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
STACK = EXP / "runs/stack-jlc06161h-3313-explicit/phy-joint.kicad_pcb"
WINDOW = (27, 0, 49, 20)
LAYERS = ("F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu")
THRESHOLD = .10
REGISTRATION = .05


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_board(path):
    stack = []
    tokens = r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+'
    for match in re.finditer(tokens, path.read_text()):
        token = match[0]
        if token == "(":
            stack.append([])
        elif token == ")":
            node = stack.pop()
            if not stack:
                return node
            stack[-1].append(node)
        else:
            stack[-1].append(token[1:-1] if token.startswith('"') else token)
    raise ValueError("Malformed PCB")


def nodes(node, key):
    return [child for child in node if isinstance(child, list) and child[0] == key]


def get(node, key, default=()):
    matches = nodes(node, key)
    return matches[0][1:] if matches else default


def xy(values):
    return tuple(map(float, values[:2]))


def bounds(points):
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)


def intersects(box, window=WINDOW):
    return all(box[i] <= window[i + 2] and box[i + 2] >= window[i] for i in (0, 1))


def distance(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = dx * dx + dy * dy
    t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / length)) if length else 0
    return math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)


def inside(x, y, points):
    hit = False
    a = points[-1]
    for b in points:
        if (a[1] > y) != (b[1] > y):
            hit ^= x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]
        a = b
    return hit


def extract(board, z):
    targets, joints, holes, bodies = [], [], [], []
    copper = defaultdict(list)

    def feature(layer, label, points, radius):
        x0, y0, x1, y1 = bounds(points)
        box = x0-radius, y0-radius, x1+radius, y1+radius
        if intersects(box):
            copper[layer].append((label, points, radius, box))

    def drill(label, x, y, bore, outer, layers):
        if intersects((x-outer, y-outer, x+outer, y+outer)):
            ends = sorted(z[layer] for layer in layers)
            holes.append((label, x, y, bore, outer, ends[0], ends[-1]))

    for fp in nodes(board, "footprint"):
        reference = next(p[2] for p in nodes(fp, "property") if p[1] == "Reference")
        side, = get(fp, "layer")
        at = get(fp, "at")
        fx, fy = xy(at)
        angle = math.radians(float(at[2])) if len(at) == 3 else 0

        def transform(point):
            x, y = xy(point)
            return fx + x*math.cos(angle) + y*math.sin(angle), fy - x*math.sin(angle) + y*math.cos(angle)

        fab = []
        for obj in fp:
            if not isinstance(obj, list) or get(obj, "layer") != [side[0] + ".Fab"]:
                continue
            if obj[0] == "fp_rect":
                x0, y0 = xy(get(obj, "start"))
                x1, y1 = xy(get(obj, "end"))
                fab.extend(transform((x, y)) for x in (x0, x1) for y in (y0, y1))
            elif obj[0] in ("fp_line", "fp_arc"):
                fab.extend(transform(get(obj, key)) for key in ("start", "mid", "end") if get(obj, key))
            elif obj[0] == "fp_circle":
                center = xy(get(obj, "center"))
                end = xy(get(obj, "end"))
                radius = math.dist(center, end)
                x, y = transform(center)
                fab.extend(((x-radius, y-radius), (x+radius, y+radius)))
            elif obj[0] == "fp_poly":
                fab.extend(transform(p[1:]) for p in get(obj, "pts"))
        if fab and intersects(bounds(fab)):
            bodies.append((reference, side, bounds(fab)))

        for pad in nodes(fp, "pad"):
            label = f"{reference}.{pad[1]}"
            x, y = transform(get(pad, "at"))
            width, height = xy(get(pad, "size"))
            radius = width/2 if pad[3] == "circle" else math.hypot(width, height)/2
            layers = get(pad, "layers")
            if pad[2] != "np_thru_hole":
                for layer in (LAYERS if "*.Cu" in layers else set(layers) & set(LAYERS)):
                    feature(layer, label, [(x, y)], radius)
            if pad[2] == "thru_hole":
                dims = [float(v) for v in get(pad, "drill") if isinstance(v, str) and v != "oval"]
                drill(label, x, y, max(dims)/2, radius, ("F.Cu", "B.Cu"))
            if pad[2] == "smd" and intersects((x-radius, y-radius, x+radius, y+radius)):
                item = label, x, y, radius, side
                if reference == "U8001":
                    targets.append(item)
                joints.append(item)

    for via in nodes(board, "via"):
        x, y = xy(get(via, "at"))
        outer = float(get(via, "size")[0])/2
        bore = float(get(via, "drill")[0])/2
        layers = get(via, "layers")
        label = "via:" + get(via, "uuid")[0]
        drill(label, x, y, bore, outer, layers)
        low, high = sorted(LAYERS.index(layer) for layer in layers)
        for layer in LAYERS[low:high+1]:
            feature(layer, label, [(x, y)], outer)

    for segment in nodes(board, "segment"):
        layer, = get(segment, "layer")
        feature(layer, get(segment, "uuid")[0],
                [xy(get(segment, key)) for key in ("start", "end")],
                float(get(segment, "width")[0])/2)
    if nodes(board, "arc"):
        raise ValueError("Track arcs require a projection implementation")
    for zone in nodes(board, "zone"):
        for polygon in nodes(zone, "filled_polygon"):
            feature(get(polygon, "layer")[0], "zone:" + get(zone, "net_name", get(zone, "net"))[0],
                    [xy(point[1:]) for point in get(polygon, "pts")], 0)
    return targets, joints, holes, bodies, copper


def project(pose):
    theta, azimuth = map(math.radians, pose)
    c, s = math.cos(azimuth), math.sin(azimuth)
    ct, st = math.cos(theta), math.sin(theta)

    def uv(x, y, z):
        x, y = x-38, y-9
        return (c*x+s*y)*ct - st*z, -s*x+c*y

    return uv


def evaluate(pose, targets, obstacles, target_depth):
    uv = project(pose)
    grid = defaultdict(list)
    for label, x, y, r, za, zb in obstacles:
        u0, v = uv(x, y, za)
        u1, _ = uv(x, y, zb)
        a, b = sorted((u0, u1))
        # One mm of search margin beyond each envelope. Every target has
        # a same-package neighbour closer than this over the sampled domain.
        for iu in range(math.floor(a-r-1), math.floor(b+r+1)+1):
            for iv in range(math.floor(v-r-1), math.floor(v+r+1)+1):
                grid[iu, iv].append((label, a, b, v, r))

    result = []
    for label, x, y, radius, _ in targets:
        u0, v = uv(x, y, target_depth[0])
        u1, _ = uv(x, y, target_depth[1])
        a, b = sorted((u0, u1))
        near = grid[math.floor((a+b)/2), math.floor(v)]
        result.append(min((math.hypot(max(lo-b, a-hi, 0), v-ov) - radius-r-REGISTRATION, other)
                          for other, lo, hi, ov, r in near if other != label))
    return result


def population(mask):
    return bin(mask).count("1")


def choose(poses, results):
    masks = [sum(1 << i for i, (gap, _) in enumerate(row) if gap >= THRESHOLD-1e-12)
             for row in results]
    # Keep one representative for each identical coverage mask, favouring
    # worst-pad margin and then the original pose order.
    unique = {}
    for i, mask in enumerate(masks):
        if mask not in unique or min(results[i]) > min(results[unique[mask]]):
            unique[mask] = i
    masks_unique = sorted(unique, key=lambda m: (-population(m), unique[m]))
    best_union, best = 0, ()
    total = 0
    sizes = {mask: population(mask) for mask in masks_unique}
    union_all = 0
    for mask in masks_unique:
        union_all |= mask
    upper_bound = population(union_all)
    for i, a in enumerate(masks_unique):
        if total == upper_bound or 3*sizes[a] <= total:
            break
        for j in range(i, len(masks_unique)):
            if total == upper_bound or sizes[a]+2*sizes[masks_unique[j]] <= total:
                break
            b = masks_unique[j]
            ab = a | b
            ab_size = population(ab)
            for k in range(j, len(masks_unique)):
                m = masks_unique[k]
                if total == upper_bound or ab_size + sizes[m] <= total:
                    break
                combined = ab | m
                if population(combined) > total:
                    total = population(combined)
                    best_union, best = combined, tuple(dict.fromkeys((unique[a], unique[b], unique[m])))
    if not best:
        best = (max(range(len(poses)), key=lambda i: min(results[i])),)
    # Remove redundant views.
    for i in best:
        others = [masks[j] for j in best if j != i]
        union = 0
        for mask in others:
            union |= mask
        if others and union == best_union:
            best = tuple(j for j in best if j != i)
    return best, masks


def context(pose, target, center_z, copper, bodies, z):
    theta, azimuth = map(math.radians, pose)
    dx = math.tan(theta)*math.cos(azimuth)
    dy = math.tan(theta)*math.sin(azimuth)
    _, x, y, _, _ = target

    def ray(depth):
        return x + dx*(depth-center_z), y + dy*(depth-center_z)

    layer_hits = {}
    for layer in LAYERS:
        px, py = ray(z[layer])
        hits = []
        for label, points, radius, box in copper[layer]:
            if not intersects(box, (px, py, px, py)):
                continue
            if len(points) > 2:
                hit = inside(px, py, points)
            else:
                hit = distance(px, py, points[0], points[-1]) <= radius
            if hit:
                hits.append(label)
        layer_hits[layer] = hits

    body_hits = []
    for label, side, box in bodies:
        # Fixed illustrative body envelope, with package-specific eMMC height.
        height = .8 if label == "U8001" else 1.0
        sign = 1 if side == "F.Cu" else -1
        a, b = ray(z[side]), ray(z[side]+sign*height)
        if intersects(bounds((a, b)), box):
            body_hits.append(label)
    return layer_hits, body_hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)
    assert sha(MANIFEST) == MANIFEST_SHA
    manifest = json.loads(MANIFEST.read_text())
    parent_path = EXP / manifest["parent_checkpoint"]
    parent = json.loads(parent_path.read_text())
    assert sha(EXP / parent["board"]) == parent["sha256"] == manifest["parent_sha256"]
    source = EXP / manifest["board"]
    verified = json.loads((EXP / manifest["verification"]).read_text())
    usb = json.loads((EXP / manifest["usb"]).read_text())
    assert verified["pcb_sha256"] == usb["layout_sha256"] == manifest["sha256"]
    with tempfile.TemporaryDirectory(prefix="phoenix-xray-") as directory:
        copy = Path(directory) / source.name
        shutil.copyfile(source, copy)
        assert sha(copy) == manifest["sha256"]
        board = read_board(copy)
    thickness = float(get(get(board, "general"), "thickness")[0])
    # Borrow only relative copper depths from the local 3313 study, scaling
    # the outer copper midplanes to the LCSC nominal 1.6 mm separation.
    stack = get(get(read_board(STACK), "setup"), "stackup")
    depth, centers = 0, {}
    for layer in stack:
        height = float(get(layer, "thickness")[0])
        if layer[1] in LAYERS:
            centers[layer[1]] = depth + height/2
        depth += height
    z = {layer: thickness/2 - thickness*(centers[layer]-centers["F.Cu"]) /
         (centers["B.Cu"]-centers["F.Cu"]) for layer in LAYERS}
    targets, joints, holes, bodies, copper = extract(board, z)
    assert len(targets) == len({p[0] for p in targets}) == 153
    assert {"U8001.A1", "U8001.P14"} <= {p[0] for p in targets}
    u8001 = next(fp for fp in nodes(board, "footprint") if
                 any(p[1:3] == ["Reference", "U8001"] for p in nodes(fp, "property")))
    assert xy(get(u8001, "at")) == (38, 9)
    assert project((0, 0))(39, 10, 5) == (1, 1)
    assert abs(project((30, 0))(38, 9, 1)[0] + .5) < 1e-12
    assert {p[4] for p in targets} == {"B.Cu"}
    assert any(p[0].startswith("U2.") and p[4] == "F.Cu" for p in joints)
    assert all(copper[layer] for layer in LAYERS)

    assert len(manifest["verified_pairs"]) == 917
    assert verified["layout_pairs"] == usb["validated_layout_pairs"] == 917
    assert verified["selector_pairs"] == usb["validated_selector_pairs"] == 4
    assert manifest["drc_counts"] == verified["drc_counts"] == {"via_dangling": 121}
    assert manifest["remaining_minimum_joins"] == usb["remaining_minimum_joins"] == 289
    poses = [(0, 0)] + [(theta, az) for theta in range(2, 61, 2) for az in range(0, 360, 5)]
    scenarios = {
        "land_bore": (0, 0, 0, "bore"),
        "plated_annuli": (.025, .05, .15, "plated_annuli"),
        "nominal": (.025, .05, .15, "collar"),
        "enlarged": (.05, .025, .20, "collar"),
    }
    summary = {}
    for name, (extra, lower, upper, hole_model) in scenarios.items():
        pads = [(label, x, y, r+extra, side) for label, x, y, r, side in targets]
        obstacles = []
        for label, x, y, r, side in joints:
            sign = 1 if side == "F.Cu" else -1
            obstacles.append((label, x, y, r+extra, z[side]+sign*lower, z[side]+sign*upper))
        for label, x, y, bore, collar, a, b in holes:
            barrel = {"bore": bore, "plated_annuli": bore+.025, "collar": collar}[hole_model]
            obstacles.append((label, x, y, barrel, a, b))
            if hole_model == "plated_annuli":
                for layer, depth in z.items():
                    if a <= depth <= b:
                        obstacles.append((f"{label}@{layer}", x, y, collar, depth, depth))
        obstacle_xy = {label: (x, y) for label, x, y, *_ in obstacles}
        depths = z["B.Cu"]-upper, z["B.Cu"]-lower
        results = [evaluate(pose, pads, obstacles, depths) for pose in poses]
        best, masks = choose(poses, results)
        rows = []
        for i, pad in enumerate(pads):
            gap, obstacle, view = max((*results[j][i], j) for j in best)
            all_gap, all_obstacle, all_view = max((*row[i], j) for j, row in enumerate(results))
            passing = gap >= THRESHOLD-1e-12
            detail = "coperto" if passing else (
                "vista aggiuntiva nella griglia" if all_gap >= THRESHOLD-1e-12 else
                "nessuna vista della griglia supera la soglia; valutare sezione tomografica")
            row = {
                "pad": pad[0], "x_mm": pad[1], "y_mm": pad[2], "coperto": passing,
                "margine_mm": round(gap, 6), "ostacolo": obstacle,
                "ostacolo_x_mm": round(obstacle_xy[obstacle][0], 6),
                "ostacolo_y_mm": round(obstacle_xy[obstacle][1], 6),
                "posa_migliore": best.index(view)+1, "margine_griglia_mm": round(all_gap, 6),
                "ostacolo_griglia": all_obstacle, "theta_griglia": poses[all_view][0],
                "azimut_griglia": poses[all_view][1], "esito": detail,
            }
            for index, j in enumerate(best, 1):
                layers, fab = context(poses[j], pad, sum(depths)/2, copper, bodies, z)
                row[f"vista_{index}_margine_mm"] = round(results[j][i][0], 6)
                row[f"vista_{index}_ostacolo"] = results[j][i][1]
                row[f"vista_{index}_rame"] = " ".join(f"{layer}={len(hits)}" for layer, hits in layers.items())
                row[f"vista_{index}_fab"] = " ".join(fab)
            rows.append(row)
        with (options.output / f"pads-{name}.csv").open("w", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        summary[name] = {
            "joint_extra_radius_mm": extra, "joint_z_from_surface_mm": [lower, upper],
            "hole_screen": hole_model,
            "normal_pass": population(masks[0]),
            "grid_union_pass": sum(any(mask & (1 << i) for mask in masks) for i in range(len(pads))),
            "selected_poses": [
                {"tilt_deg": poses[j][0], "azimuth_deg": poses[j][1], "passes": population(masks[j])}
                for j in best
            ],
            "covered": sum(row["coperto"] for row in rows),
            "additional_view": sum(not row["coperto"] and row["margine_griglia_mm"] >= THRESHOLD for row in rows),
            "failures_by_obstacle": dict(Counter(
                row["ostacolo"] if not row["ostacolo"].startswith("via:") else "via"
                for row in rows if not row["coperto"])),
            "worst_best_margin_mm": min(row["margine_mm"] for row in rows),
        }
    assert sha(source) == manifest["sha256"] and sha(MANIFEST) == MANIFEST_SHA
    evidence = {
        "manifest_sha256": MANIFEST_SHA, "pcb_sha256": manifest["sha256"],
        "parent_pcb_sha256": parent["sha256"], "stack_proxy_sha256": sha(STACK),
        "window_mm": WINDOW, "datum_mm": [38, 9], "layers_z_mm": z, "targets": len(targets),
        "baseline_selector_pairs": verified["selector_pairs"], "baseline_open_nets": verified["open_nets"],
        "joints_by_side": dict(Counter(p[4] for p in joints)),
        "U2_joints": sum(p[0].startswith("U2.") for p in joints), "plated_holes": len(holes),
        "F_B_Fab_boxes": bodies, "copper_features": {layer: len(copper[layer]) for layer in LAYERS},
        "pose_count": len(poses), "threshold_mm": THRESHOLD, "registration_mm": REGISTRATION,
        "baseline_pairs": len(manifest["verified_pairs"]), "baseline_drc": manifest["drc_counts"],
        "baseline_open_joins": manifest["remaining_minimum_joins"], "scenarios": summary,
    }
    (options.output / "study.json").write_text(json.dumps(evidence, indent=2) + "\n")


if __name__ == "__main__":
    main()
