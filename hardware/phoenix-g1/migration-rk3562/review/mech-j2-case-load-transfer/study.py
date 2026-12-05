"""Read-only screening of opposing J2 case stops. Units are N, mm and radians."""
from functools import cache
from hashlib import sha256
from itertools import combinations, product
import json
from math import cos, dist, hypot, radians, sin, sqrt
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

MIGRATION = Path(__file__).resolve().parents[2]
MANIFEST = Path("experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json")
PARENT = "10b04a9596368ccf87ecae6454721223198a4488"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
DATUM = (76.7, 20., 0.)
SUPPORT = (70.2, 34., 0.)
WINDOW = (68., 10., 90., 30.)
# Effective six-axis support rates referred to H8105, including the rest of the
# case and mount constraint. A single pin at H8105 could not supply these moments.
SUPPORT_RATES = (1500., 1500., 2200., 24000., 24000., 24000.)
JOINTS = {"P": (45., 6.), "L": (45., 6.), "S": (160., 18.)}
PEG_CLEARANCE = .075
GAP_ERROR = .04
PLUG = (14., 26., 1.20, 12.)  # y low/high, z low/high, full axial swept prism
CHEEK_WIDTH = .50
CHEEK_HEIGHT = 2.
APERTURE_ERROR = .40  # plug pose + stop profile relative to J2, worst direction
MIN_LIGHT = .25
SAMPLE_FORCE = 30.


def digest(data):
    return sha256(data).hexdigest()


def records(text, tag, indent):
    line = "\t" * indent
    return re.findall(rf"^{line}\({tag}(?=[ \n]).*?^{line}\)", text, re.M | re.S)


def field(record, tag):
    return re.search(rf"\({tag} ([^()]+)\)", record)[1]


def numbers(record, tag):
    return tuple(map(float, field(record, tag).split()))


def intersects(box, window):
    return all(box[i] <= window[i+2] and window[i] <= box[i+2] for i in range(2))


def geometry(text, archive):
    pads, envelopes = {}, {}
    archive_rows = {row["uuid"]: row for row in archive["footprint_drills"]
                    if row["ref"] in ("J2", "H8105")}
    for footprint in records(text, "footprint", 1):
        ref = re.search(r'\(property "Reference" "([^"]+)"', footprint)[1]
        x, y, *angle = numbers(footprint, "at")
        theta = -radians((angle or [0])[0])

        def xy(u, v):
            return round(x+u*cos(theta)-v*sin(theta), 6), round(y+u*sin(theta)+v*cos(theta), 6)

        graphics = {}
        for tag in ("fp_line", "fp_rect", "fp_poly", "fp_circle", "fp_arc"):
            for shape in records(footprint, tag, 2):
                layer = json.loads(field(shape, "layer"))
                if layer not in ("F.Fab", "F.CrtYd", "B.CrtYd", "F.SilkS"):
                    continue
                vertices = re.findall(r"\((?:start|end|mid|center|xy) (-?[\d.]+) (-?[\d.]+)\)", shape)
                points = [xy(float(u), float(v)) for u, v in vertices]
                if tag == "fp_circle":
                    center, rim = points
                    radius = dist(center, rim)
                    points = [(center[0]-radius, center[1]-radius), (center[0]+radius, center[1]+radius)]
                graphics.setdefault(layer, []).extend(points)
        bounds = {layer: [min(u for u, _ in points), min(v for _, v in points),
                          max(u for u, _ in points), max(v for _, v in points)]
                  for layer, points in graphics.items() if points}
        local = {layer: box for layer, box in bounds.items()
                 if intersects(box, WINDOW) and (ref == "J2" or layer != "F.SilkS")}
        if local:
            envelopes[ref] = local
        if ref not in ("J2", "H8105"):
            continue
        if ref == "J2":
            assert (x, y, angle) == (*DATUM[:2], [-90.])
        else:
            assert (x, y) == SUPPORT[:2]
        for pad in records(footprint, "pad", 2):
            name, kind, shape = re.search(r'\(pad "(.*?)" (\S+) (\S+)', pad).groups()
            u, v, *_ = numbers(pad, "at")
            center = xy(u, v)
            uuid = json.loads(field(pad, "uuid"))
            saved = archive_rows.pop(uuid)
            drill, = numbers(pad, "drill")
            plated = kind == "thru_hole"
            assert saved["center_xy_mm"] == list(center) and saved["size_xy_mm"] == [drill, drill]
            assert saved["plated"] == plated and field(pad, "layers") == '"*.Cu" "*.Mask"'
            if ref == "J2":
                assert intersects((*center, *center), WINDOW)
            net = re.search(r'\(net "([^"]*)"', pad)
            key = name or f"NPTH-y{center[1]:.3f}"
            pads[ref if ref == "H8105" else key] = {
                "xy_mm": center, "drill_mm": drill, "uuid": uuid, "shape": shape,
                "land_mm": numbers(pad, "size") if plated else None,
                "outer_copper": ["F.Cu", "B.Cu"] if plated else [],
                "net": net[1] if net else None,
            }
    edges = [edge for edge in records(text, "gr_line", 1) if field(edge, "layer") == '"Edge.Cuts"']
    outline = sorted(numbers(edge, "start") for edge in edges)
    assert outline == [(0., 0.), (0., 40.), (90., 0.), (90., 40.)] and not archive_rows
    assert len(pads) == 19 and sum(p["land_mm"] is not None for p in pads.values()) == 16
    return pads, envelopes, outline


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def offset(a, b):
    return tuple(x-y for x, y in zip(a, b))


def arm(point, direction, origin):
    x, y, z = offset(point, origin)
    a, b, c = direction
    return (*direction, y*c-z*b, z*a-x*c, x*b-y*a)


def solve(matrix, vector):
    rows = [list(row)+[value] for row, value in zip(matrix, vector)]
    for i in range(len(rows)):
        pivot = rows[i][i]
        assert pivot > 0
        rows[i] = [value/pivot for value in rows[i]]
        for j, row in enumerate(rows):
            if j != i:
                rows[j] = [value-row[i]*factor for value, factor in zip(row, rows[i])]
    return [row[-1] for row in rows]


AXES = ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.))


def structure(pads, tab_scale, support_scale):
    joints = {}
    for name, pad in pads.items():
        if pad["land_mm"] is None:
            continue
        group = name[0] if name.startswith(("P", "S")) else "L"
        rate, limit = JOINTS[group]
        if group == "S":
            rate *= tab_scale
        point = (*pad["xy_mm"], 0.)
        joints[name] = (rate, limit, [arm(point, axis, DATUM) for axis in AXES])
    matrix = [[sum(rate*sum(row[i]*row[j] for row in rows)
                   for rate, _, rows in joints.values()) for j in range(6)] for i in range(6)]

    @cache
    def flex(point_a, direction_a, point_b, direction_b):
        a = arm(point_a, direction_a, DATUM)
        b = arm(point_b, direction_b, DATUM)
        s = arm(point_a, direction_a, SUPPORT)
        t = arm(point_b, direction_b, SUPPORT)
        return dot(a, solve(matrix, b))+sum(x*y/(k*support_scale)
                                            for x, y, k in zip(s, t, SUPPORT_RATES))
    return joints, matrix, flex


def contacts(flex, load, force, stops, gaps, rate):
    closure = [force*flex(*stop, *load)-gap for stop, gap in zip(stops, gaps)]
    compliance = [[flex(*a, *b)+(i == j)/rate for j, b in enumerate(stops)]
                  for i, a in enumerate(stops)]
    for count in range(len(stops)+1):
        for active in combinations(range(len(stops)), count):
            reactions = [0.]*len(stops)
            if active:
                solution = solve([[compliance[i][j] for j in active] for i in active],
                                 [closure[i] for i in active])
                for i, value in zip(active, solution):
                    reactions[i] = value
            if min(reactions, default=0.) >= -1e-8 and all(
                    closure[i]-dot(compliance[i], reactions) <= 1e-8 for i in range(len(stops))):
                return reactions
    raise AssertionError("No unilateral contact equilibrium")


def response(pads, mechanics, load, force, stops, gaps, rate, lateral_light):
    joints, matrix, flex = mechanics
    reactions = contacts(flex, load, force, stops, gaps, rate)
    drive = arm(*load, DATUM)
    arms = [arm(*stop, DATUM) for stop in stops]
    wrench = [force*value-sum(reaction*row[i] for reaction, row in zip(reactions, arms))
              for i, value in enumerate(drive)]
    motion = solve(matrix, wrench)
    utilization = {name: stiffness*hypot(*(dot(row, motion) for row in rows))/limit
                   for name, (stiffness, limit, rows) in joints.items()}
    terminal = max(utilization, key=utilization.get)

    def displacement(point, axis):
        return force*flex(point, axis, *load)-sum(
            reaction*flex(point, axis, *stop) for reaction, stop in zip(reactions, stops))

    peg = max(hypot(*(dot(arm((*pad["xy_mm"], 0.), axis, DATUM), motion) for axis in AXES[:2]))
              for name, pad in pads.items() if name.startswith("NPTH"))
    # Entire modeled plug/latch prism at the faces of the front stops. Axial
    # travel is unrestricted in the center opening. Inspect both outer corners
    # of the stop depth to bound the rigid linear displacement in y.
    low, high, bottom, top = PLUG
    corners = tuple(product((89.59, 91.), (low, high), (bottom, top)))
    drift_y = max(abs(displacement(point, AXES[1])) for point in corners)
    drift_z = max(abs(displacement(point, AXES[2])) for point in corners)
    # Include both the case floor and the PCB lip. Board motion can cancel
    # jack motion relative to the case, so check the relative term separately.
    board_drift_z = max(abs(dot(arm(point, AXES[2], DATUM), motion)) for point in corners)
    light = min(lateral_light-drift_y, bottom-max(drift_z, board_drift_z), 14.5-top-drift_z)-APERTURE_ERROR
    return {"force_N": force, "load_displacement_mm": displacement(*load),
            "stop_reactions_N": reactions, "terminal": terminal,
            "terminal_force_N": utilization[terminal]*joints[terminal][1],
            "terminal_use": utilization[terminal], "all_terminal_use": utilization,
            "peg_relative_travel_mm": peg,
            "plug_latch_residual_mm": light}


def vertex(equations):
    """Solve a small intersection with pivoting. Parallel planes give no vertex."""
    rows = [list(normal)+[bound] for normal, bound in equations]
    for i in range(len(rows)):
        j = max(range(i, len(rows)), key=lambda index: abs(rows[index][i]))
        if abs(rows[j][i]) < 1e-10:
            return None
        rows[i], rows[j] = rows[j], rows[i]
        pivot = rows[i][i]
        rows[i] = [value/pivot for value in rows[i]]
        for j, row in enumerate(rows):
            if i != j:
                rows[j] = [value-row[i]*factor for value, factor in zip(row, rows[i])]
    return tuple(row[-1] for row in rows)


def domain_vertices(flex, load, stops, gap_range, rate):
    """Partition the load/gap box by active contact sets (at most two cheeks)."""
    count = len(stops)
    slopes = [flex(*stop, *load) for stop in stops]
    compliance = [[flex(*a, *b)+(i == j)/rate for j, b in enumerate(stops)]
                  for i, a in enumerate(stops)]
    basis = [tuple(float(i == j) for j in range(count+1)) for i in range(count+1)]
    bounds = [(0., SAMPLE_FORCE)] + [gap_range]*count
    box = [(tuple(sign*v for v in axis), sign*bound)
           for axis, (low, high) in zip(basis, bounds)
           for sign, bound in ((-1., low), (1., high))]
    demand = [(slope, *(-v for v in basis[i+1][1:])) for i, slope in enumerate(slopes)]
    for size in range(count+1):
        for active in combinations(range(count), size):
            normal_matrix = [[compliance[i][j] for j in active] for i in active]
            columns = [solve(normal_matrix, [demand[i][j] for i in active])
                       for j in range(count+1)]
            reactions = dict(zip(active, zip(*columns)))
            inequalities = box + [(tuple(-v for v in row), 0.) for row in reactions.values()]
            inequalities += [(tuple(value-sum(compliance[i][j]*row[k]
                                              for j, row in reactions.items())
                                    for k, value in enumerate(demand[i])), 0.)
                             for i in range(count) if i not in active]
            for planes in combinations(inequalities, count+1):
                point = vertex(planes)
                if point is not None and all(dot(row, point) <= bound+1e-8
                                             for row, bound in inequalities):
                    yield point


def sweep(pads, mechanics, loads, designs, nominal_gaps=(.07, .10, .13)):
    cases = []
    flex = mechanics[2]
    for (name, rear_ys, front_ys, z, rate), (direction_name, load), nominal in product(
            designs, loads, nominal_gaps):
        rear = [((68.29, y, z), (-1., 0., 0.)) for y in rear_ys]
        front = [((89.59, y, z), (1., 0., 0.)) for y in front_ys]
        stops, opposite = (rear, front) if load[1][0] < 0 else (front, rear)
        low, high = nominal-GAP_ERROR, nominal+GAP_ERROR
        low_cheek, high_cheek = front_ys or (12.85, 27.15)
        lateral_light = min(PLUG[0]-low_cheek-CHEEK_WIDTH/2,
                            high_cheek-CHEEK_WIDTH/2-PLUG[1])
        transfer = max((flex(*stop, *load) for stop in stops), default=0.)
        first = high/transfer if transfer > 0 else None
        free = response(pads, mechanics, load, 1., [], [], rate, lateral_light)
        curve_end = min(first, SAMPLE_FORCE) if first is not None else SAMPLE_FORCE
        curve = [response(pads, mechanics, load, f, stops, [high]*len(stops), rate, lateral_light)
                 for f in (0., curve_end/4, curve_end/2, 3*curve_end/4, curve_end, SAMPLE_FORCE)]
        vertices = sorted(set(tuple(round(value, 10) for value in row)
                              for row in domain_vertices(flex, load, stops, (low, high), rate)))
        assert vertices
        results = []
        min_opposite = low
        for force, *gaps in vertices:
            result = response(pads, mechanics, load, force, stops, gaps, rate, lateral_light)
            result["as_built_gaps_mm"] = gaps
            results.append(result)
            for stop in opposite:
                closure = force*flex(*stop, *load)-sum(
                    reaction*flex(*stop, *other)
                    for reaction, other in zip(result["stop_reactions_N"], stops))
                min_opposite = min(min_opposite, low-closure)
        assert min_opposite > -1e-8, (name, direction_name, min_opposite)
        worst = max(results, key=lambda row: row["terminal_use"])
        cases.append({"design": name, "load": direction_name, "gap_mm": nominal,
                      "as_built_gap_interval_mm": [low, high], "first_contact_N": first,
                      "earliest_contact_N": low/transfer if transfer > 0 else None,
                      "first_contact_displacement_mm": first*free["load_displacement_mm"] if first else None,
                      "free_joint_limit_N": 1/free["terminal_use"], "curve_at_max_gaps": curve,
                      "contact_domain_vertices": len(vertices), "worst_vertex": worst,
                      "minimum_opposing_stop_gap_mm": min_opposite,
                      "peak_joint_use_through_sample": worst["terminal_use"],
                      "max_peg_travel_mm": max(row["peg_relative_travel_mm"] for row in results),
                      "min_light_mm": min(row["plug_latch_residual_mm"] for row in results)})
    return cases


def main():
    original = MIGRATION / MANIFEST
    manifest_bytes = original.read_bytes()
    committed = subprocess.check_output(["git", "-C", str(MIGRATION), "show", f"{PARENT}:./{MANIFEST}"])
    assert manifest_bytes == committed and digest(manifest_bytes) == MANIFEST_SHA
    manifest = json.loads(manifest_bytes)
    board = original.parent / manifest["board"]
    drawing = MIGRATION.parent / "reference/HR911130A.pdf"
    drawing_sha = digest(drawing.read_bytes())
    assert drawing_sha == "b54a098fdd21c20b07ef95727b6872a9f20308cd3804dd975182b6c7e2eb87e6"
    archive = json.loads((MIGRATION / "review/mech-connector-envelopes/envelopes.json").read_text())
    with TemporaryDirectory() as temp:
        private = Path(temp) / board.name
        shutil.copyfile(board, private)
        data = private.read_bytes()
        assert digest(data) == manifest["sha256"] == archive["pcb_sha256"]
        pads, envelopes, outline = geometry(data.decode(), archive)
    assert digest(board.read_bytes()) == manifest["sha256"]
    loads = []
    for sign, label in ((-1, "insertion"), (1, "pull")):
        for dy, dz in ((0., 0.), *product((-.20, .20), (-.15, .15))):
            direction = (sign, dy, dz)
            length = sqrt(dot(direction, direction))
            loads.append((f"{label}:{dy:+.2f},{dz:+.2f}",
                          ((89.59, 20., 7.), tuple(v/length for v in direction))))
    designs = [
        ("rear_only", (20.,), (), 7., 600.),
        ("paired_soft", (12.85, 27.15), (12.85, 27.15), 7., 60.),
        ("paired_stiff", (12.85, 27.15), (12.85, 27.15), 7., 600.),
        ("paired_low", (12.85, 27.15), (12.85, 27.15), 3., 600.),
    ]
    studies = {label: sweep(pads, structure(pads, tab, mount), loads, designs if label == "reference" else designs[2:3])
               for label, tab, mount in (("reference", 1., 1.), ("compliant_shield", .5, 1.),
                                         ("compliant_mount", 1., .5), ("stiff_mount", 1., 2.))}
    design = designs[2]
    for label, tab, mount, rate in (
            ("half_shield_and_125pct_mount", .5, 1.25, 600.),
            ("half_shield_and_75pct_mount", .5, .75, 600.),
            ("half_shield_and_300Nmm_cheeks", .5, 1., 300.),
            ("half_shield_and_900Nmm_cheeks", .5, 1., 900.)):
        studies[label] = sweep(pads, structure(pads, tab, mount), loads, [(*design[:-1], rate)], (.10,))
    cable_loads = [(label, ((105., 20., 7.), direction)) for label, (_, direction) in loads]
    studies["cable_15p41mm_lever"] = sweep(pads, structure(pads, 1., 1.), cable_loads, [design], (.10,))
    wider = ("paired_wider", (12.55, 27.45), (12.55, 27.45), 7., 600.)
    for label, chosen, support_scale in (
            ("cable_wider_aperture", wider, 1.),
            ("cable_stiffer_mount", design, 1.25),
            ("cable_wider_aperture_half_shield", wider, 1.)):
        tab_scale = .5 if label.endswith("half_shield") else 1.
        studies[label] = sweep(pads, structure(pads, tab_scale, support_scale),
                               cable_loads, [chosen], (.10,))
    studies["face_wider_aperture"] = sweep(pads, structure(pads, 1., 1.), loads, [wider], (.10,))
    soft_wider = ("paired_wider_soft", *wider[1:-1], 60.)
    studies["cable_wider_soft_control"] = sweep(pads, structure(pads, 1., 1.),
                                               cable_loads, [soft_wider], (.10,))
    front_low = 12.85 + CHEEK_WIDTH/2
    front_high = 27.15 - CHEEK_WIDTH/2
    assert min(PLUG[0]-front_low, front_high-PLUG[1]) >= .90-1e-10
    assert envelopes["J2"].get("F.Fab") is None
    h8105 = pads["H8105"]
    assert h8105["land_mm"] is None
    # Nominal x setbacks measured from the projected terminal lands, at the
    # absolute x extremes of any J2 land. The stops themselves sit above PCB.
    copper = [(pad["xy_mm"][0]-pad["land_mm"][0]/2,
               pad["xy_mm"][0]+pad["land_mm"][0]/2, name)
              for name, pad in pads.items() if pad["land_mm"]]
    rear_limit = min(copper)
    front_limit = max(copper)
    output_geometry = {
        "hanrun_body_xyz_mm": [68.29, 11.98, 0., 89.59, 28.02, 13.50],
        "J2_F_Fab_present": False,
        "front_aperture_y_mm": [front_low, front_high],
        "cheek_width_y_mm": CHEEK_WIDTH, "cheek_height_z_mm": CHEEK_HEIGHT,
        "front_aperture_z_mm": [0., 14.5],
        "nearest_J2_land_to_rear_plane_mm": [rear_limit[0]-68.29, rear_limit[2]],
        "nearest_J2_land_to_front_plane_mm": [89.59-front_limit[1], front_limit[2]],
    }
    output = {"parent": PARENT, "manifest_sha256": MANIFEST_SHA, "board_sha256": manifest["sha256"],
              "drawing_sha256": drawing_sha, "outline_xy_mm": outline, "pad_geometry": pads,
              "courtyards_and_fab": envelopes, "stop_geometry": output_geometry, "designs": [*designs, wider, soft_wider], "load_cases": loads, "cable_load_cases": cable_loads,
              "parameters": {"mount_rates": SUPPORT_RATES, "joint_rates_and_limits": JOINTS,
                             "peg_clearance_mm": PEG_CLEARANCE, "gap_error_mm": GAP_ERROR,
                             "plug_ylo_yhi_zlo_zhi_mm": PLUG, "aperture_error_mm": APERTURE_ERROR,
                             "sample_force_N": SAMPLE_FORCE},
              "scenarios": {}, "case_results": studies}
    for model, cases in studies.items():
        summaries = []
        for design, nominal in sorted({(row["design"], row["gap_mm"]) for row in cases}):
            selected = [row for row in cases if (row["design"], row["gap_mm"]) == (design, nominal)]
            worst = max(selected, key=lambda row: row["peak_joint_use_through_sample"])
            summaries.append({"design": design, "nominal_gap_mm": nominal,
                              "actual_gap_mm": [nominal-GAP_ERROR, nominal+GAP_ERROR],
                              "latest_contact_N": (max(row["first_contact_N"] for row in selected)
                                                   if all(row["first_contact_N"] is not None for row in selected)
                                                   else None),
                              "light_mm": min(row["min_light_mm"] for row in selected),
                              "peg_travel_mm": max(row["max_peg_travel_mm"] for row in selected),
                              "worst": worst,
                              "pass_study_bounds": all(row["peak_joint_use_through_sample"] < 1 and
                                                  row["min_light_mm"] >= MIN_LIGHT and
                                                  row["max_peg_travel_mm"] < PEG_CLEARANCE and
                                                  row["as_built_gap_interval_mm"][0] > 0 and
                                                  row["first_contact_N"] is not None and
                                                  row["first_contact_N"] < min(SAMPLE_FORCE, row["free_joint_limit_N"])
                                                  for row in selected)})
        output["scenarios"][model] = summaries
    for cases in studies.values():
        for case in cases:
            for row in case["curve_at_max_gaps"]:
                del row["all_terminal_use"]
    print(json.dumps(output, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
