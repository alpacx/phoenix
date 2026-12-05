"""Model J1 rework envelopes on a private copy of the LCSC checkpoint."""
import json
import math
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import types

HERE = Path(__file__).resolve().parent
LAYOUT = HERE.parents[1] / "experiments/phy-power-parallel"
PRIOR = "41be680fd68d4857dc320895c1ff40cccea00b5a"
PRIOR_DIR = HERE.parent.relative_to(HERE.parents[4]) / "dfm-j1-selective-access"
ERROR = 0.10
RESIDUAL = 0.25
BUDGET = ERROR + RESIDUAL


def previous(filename):
    return subprocess.check_output(
        ["git", "show", f"{PRIOR}:{PRIOR_DIR}/{filename}"], cwd=HERE, text=True
    )


geometry = types.ModuleType("selective_access")
geometry.__file__ = str(HERE / "replay.py")
exec(compile(previous("replay.py"), "selective-access/replay.py", "exec"), geometry.__dict__)
geometry.WINDOW = (0, 16, 12, 28)


def gap(a, b):
    return math.hypot(max(a[0]-b[2], b[0]-a[2], 0), max(a[1]-b[3], b[1]-a[3], 0))


def expand(bounds, amount):
    x0, y0, x1, y1 = bounds
    return x0-amount, y0-amount, x1+amount, y1+amount


def union(bounds):
    return geometry.box(point for x0, y0, x1, y1 in bounds for point in ((x0, y0), (x1, y1)))


def inventory(board):
    outlines, pads, copper, holes = [], [], [], []
    for fp in geometry.blocks(board, 1, "footprint"):
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
        x, y, *angle = geometry.numbers(fp, "at")
        mount = angle[0] if angle else 0
        layers = {}
        for item in geometry.blocks(fp, 2, r"fp_rect|fp_line|fp_circle|fp_poly|fp_arc"):
            layer = geometry.field(item, "layer")
            if layer not in ("F.Fab", "B.Fab", "F.CrtYd", "B.CrtYd"):
                continue
            points = []
            if item.lstrip().startswith("(fp_poly"):
                points = [tuple(map(float, s.split())) for s in re.findall(r"\(xy ([^()]+)\)", item)]
            elif item.lstrip().startswith("(fp_circle"):
                c = geometry.numbers(item, "center")
                r = math.dist(c, geometry.numbers(item, "end"))
                cx, cy = geometry.placed(*c, (x, y), mount)
                layers.setdefault(layer, []).append((cx-r, cy-r, cx+r, cy+r))
                continue
            else:
                start, end = [geometry.numbers(item, key) for key in ("start", "end")]
                if item.lstrip().startswith("(fp_arc"):
                    # Use courtyard to bound curved Fab artwork.
                    assert layer.endswith(".Fab"), (ref, layer)
                    continue
                points = [start, end]
                if item.lstrip().startswith("(fp_rect"):
                    points.extend(((start[0], end[1]), (end[0], start[1])))
            layers.setdefault(layer, []).append(
                geometry.box(geometry.placed(*p, (x, y), mount) for p in points))
        for layer, rectangles in layers.items():
            bounds = union(rectangles)
            if geometry.within_window(bounds):
                outlines.append(dict(ref=ref, layer=layer, bounds=bounds))
        for pad in geometry.blocks(fp, 2, "pad"):
            px, py, *pa = geometry.numbers(pad, "at")
            theta = pa[0] if pa else 0
            center = geometry.placed(px, py, (x, y), mount)
            offset = geometry.field(pad, "offset")
            land = geometry.placed(*map(float, offset.split()), center, theta) if offset else center
            size = geometry.numbers(pad, "size")
            name, kind, shape = re.search(r'\(pad "([^"]*)" (\S+) (\S+)', pad).groups()
            uuid = geometry.field(pad, "uuid")
            bounds = geometry.pad_shape("", name, land, size, theta, shape, 0, uuid)[3]
            if not geometry.within_window(bounds):
                continue
            layer_set = re.findall(r'"([^"]+)"', re.search(r"\(layers ([^()]+)\)", pad)[1])
            row = dict(ref=ref, pad=name, xy=center, land_xy=land, bounds=bounds,
                       uuid=uuid, net=geometry.field(pad, "net"), layers=layer_set)
            if ref == "J1":
                pads.append(row)
            if kind != "np_thru_hole" and set(layer_set) & {"F.Cu", "B.Cu", "*.Cu"}:
                copper.append(row)
            if geometry.field(pad, "drill"):
                holes.append(dict(ref=ref, pad=name, uuid=uuid, xy=center,
                                  drill=geometry.field(pad, "drill"), angle=theta))
    for item in geometry.blocks(board, 1, "segment|via"):
        layer = geometry.field(item, "layer") or geometry.field(item, "layers")
        if "F.Cu" not in layer and "B.Cu" not in layer:
            continue
        uuid = geometry.field(item, "uuid")
        net = geometry.field(item, "net")
        via = item.startswith("\t(via")
        start = geometry.numbers(item, "at" if via else "start")
        end = start if via else geometry.numbers(item, "end")
        width = float(geometry.field(item, "size" if via else "width"))
        bounds = geometry.capsule("", "", start, end, width/2)[3]
        if geometry.within_window(bounds):
            copper.append(dict(uuid=uuid, net=net, layers=layer, bounds=bounds))
            if via:
                holes.append(dict(uuid=uuid, net=net, xy=start, drill=geometry.field(item, "drill")))
    return outlines, pads, copper, holes


def underside(access, targets):
    results = []
    for center, _, drill, _, uuid in targets:
        obstacles = [a for a in access if a[2] != uuid]
        edge = ("Edge.Cuts", "x=0", None, (0, 0, 0, 40), lambda p: p[0])
        obstacles.append(edge)

        def nearest(points):
            return min((a[4](point), a[0], a[1], a[2], a[3])
                       for point in points for a in obstacles)

        x, y = center
        axis = (drill[0]-drill[1])/2
        steps = math.ceil(2*axis/0.005)
        points = [(x-axis+2*axis*i/steps, y) for i in range(steps+1)]
        flat = nearest([center])
        shaped = nearest(points)
        lower = shaped[0]-axis/steps
        inner_circle = drill[0]+2*ERROR
        inner_radius = drill[1]/2+ERROR
        wall = 0.10
        # The maximum possible gain between grid nodes is 2 × half the cell diagonal.
        step = 0.025
        offsets = range(-40, 41)
        shifted = max(
            (nearest([point])[0]-BUDGET
             -max(math.hypot(dx*step+sign*axis, dy*step) for sign in (-1, 1))
             -drill[1]/2-ERROR,
             point)
            for dx in offsets for dy in offsets
            for point in [(x+dx*step, y+dy*step)]
        )
        results.append(dict(xy=center, slot=drill, uuid=uuid,
                            circle_min_inner=inner_circle, circle_max_outer=2*(flat[0]-BUDGET),
                            circle_limit=flat, circle_shifted_xy=shifted[1],
                            circle_shifted_wall=shifted[0],
                            circle_shifted_wall_upper=shifted[0]+math.sqrt(2)*step,
                            capsule_limit=shaped,
                            capsule_min_inner=(2*(axis+inner_radius), 2*inner_radius),
                            capsule_max_outer=(2*(axis+lower-BUDGET), 2*(lower-BUDGET)),
                            capsule_wall=wall,
                            capsule_proposed_outer=(2*(axis+inner_radius+wall), 2*(inner_radius+wall)),
                            capsule_residual_lower=lower-inner_radius-wall-ERROR))
    return results


def front(outlines, pads):
    courtyard = [o for o in outlines if o["layer"] == "F.CrtYd" and o["ref"] != "J1"]
    body, = [o["bounds"] for o in outlines if o["layer"] == "F.Fab" and o["ref"] == "J1"]
    smd = [p for p in pads if p["pad"] != "SH"]
    assert {p["pad"] for p in smd} == {f"{row}{n}" for row in "AB" for n in range(1, 13)}
    rows = {r: union([p["bounds"] for p in smd if p["pad"].startswith(r)]) for r in "AB"}

    def assess(bounds):
        distance, ref, obstacle = min((gap(bounds, o["bounds"]), o["ref"], o["bounds"])
                                      for o in courtyard)
        return dict(bounds=bounds, distance=distance, residual=distance-ERROR, obstacle=ref,
                    obstacle_bounds=obstacle, max_uniform_growth=distance-BUDGET)

    # Open toward the edge. Three-sided walls start at x=0 and extend above both rows.
    shield_envelope = (-0.75, body[1]-0.60, max(body[2], rows["B"][2])+0.60, body[3]+0.60)
    # Nearest courtyard on each side of the U, represented by bounding bars.
    _, y0, x1, y1 = shield_envelope
    walls = [(0, y0, x1, y0+0.15), (0, y1-0.15, x1, y1),
             (x1-0.15, y0, x1, y1)]
    wide_cap = expand(union([body, *rows.values()]), 0.30)
    narrow_cap = expand(union([body, *rows.values()]), 0.05)
    return dict(body=body, rows=rows, coplanar_row_to_body={r: gap(b, body) for r, b in rows.items()},
                overhead_nozzle=assess(wide_cap),
                shielded_nozzle=assess(narrow_cap),
                wide_cap_to_shield=min(gap(wide_cap, b) for b in walls)-ERROR,
                narrow_cap_to_shield=min(gap(narrow_cap, b) for b in walls)-ERROR,
                shield_walls=[assess(b) for b in walls],
                shield_wall_inner_to_body=[gap(body, b)-ERROR for b in walls],
                lift_courtyard=assess(body),
                elevated_exit_projection=assess((-10, body[1], body[2], body[3])))


def extraction(targets):
    rows = []
    for center, _, drill, _, uuid in targets:
        length = 1.40 if center[0] < 2 else 1.00
        thickness = 0.20
        axis = (drill[0]-drill[1])/2
        clearance = drill[1]/2-math.hypot(max(length/2-axis, 0), thickness/2)
        rows.append(dict(xy=center, uuid=uuid, tab_section=(length, thickness),
                         nominal_clearance=clearance, residual=clearance-ERROR,
                         zero_width_upper_bound=drill[1]/2-ERROR,
                         max_outward_translation_before_tab_clear=drill[0]/2-length/2-BUDGET))
    return rows


def main(output):
    manifest_path = LAYOUT / "layout-eth-cfg-ext-lcsc.json"
    assert geometry.sha(manifest_path) == geometry.MANIFEST_SHA
    manifest = json.loads(manifest_path.read_text())
    source = LAYOUT / manifest["board"]
    assert manifest["sha256"] == geometry.sha(source) == geometry.BOARD_SHA
    parent = json.loads((LAYOUT / manifest["parent_checkpoint"]).read_text())
    assert geometry.sha(LAYOUT / parent["board"]) == parent["sha256"] == manifest["parent_sha256"]
    prior = json.loads(previous("verification.json"))
    assert prior["board_sha256"] == manifest["sha256"]
    assert prior["manifest_sha256"] == geometry.MANIFEST_SHA
    with tempfile.TemporaryDirectory(prefix="phoenix-j1-rework-") as directory:
        private = Path(directory) / source.name
        shutil.copyfile(source, private)
        board = private.read_text()
        assert "(thickness 1.6)" in board
        assert not any(geometry.field(z, "layer") in {"F.Cu", "B.Cu"}
                       for z in geometry.blocks(board, 1, "zone"))
        access, _, targets = geometry.read_geometry(board)
        outlines, pads, copper, holes = inventory(board)
        assert len(pads) == 28 and len(targets) == len(prior["tabs"]) == 4
        drc = json.loads((LAYOUT / manifest["drc"]).read_text())
        assert len(drc["unconnected_items"]) == manifest["remaining_minimum_joins"] == 289
        assert len(drc["violations"]) == manifest["drc_counts"]["via_dangling"] == 121
        assert all(v["type"] == "via_dangling" for v in drc["violations"])
        result = dict(board_sha=geometry.BOARD_SHA, manifest_sha=geometry.MANIFEST_SHA,
                      prior_revision=PRIOR, prior_tab_count=len(prior["tabs"]),
                      window=geometry.WINDOW, error=ERROR, residual_required=RESIDUAL,
                      outlines=outlines, pads=pads, surface_copper=copper, holes=holes,
                      underside=underside(access, targets), front=front(outlines, pads),
                      extraction=extraction(targets), electrical_joins_closed=0)
        assert geometry.sha(private) == geometry.sha(source) == geometry.BOARD_SHA
        assert geometry.sha(manifest_path) == geometry.MANIFEST_SHA
    def rounded(value):
        if isinstance(value, float):
            return round(value, 6) or 0.0
        if isinstance(value, (tuple, list)):
            return [rounded(item) for item in value]
        if isinstance(value, dict):
            return {key: rounded(item) for key, item in value.items()}
        return value

    output.write_text(json.dumps(rounded(result), indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
