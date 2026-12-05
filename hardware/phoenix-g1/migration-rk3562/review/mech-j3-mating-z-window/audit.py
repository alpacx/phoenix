"""Reproduce the fixed-XY J3 spacer and underside clearance study."""
from hashlib import sha256
from itertools import product
import json
from math import hypot, radians
from pathlib import Path
import re
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory
import types

ROOT = Path(__file__).resolve().parents[2]
PARENT = "7e2a639c3c13c4dcc7be19cc6280a6570fb8234e"
FASTENER = "24908ec9ab9abf62c653eb9d7db73adb5a89e0b7"
SLOT = "fd75b5e4db9d6046cdfb2c49f3c661610280d55a"
GUIDE_BAND = (3.50, 3.75)
SOCKET_RESERVE = (61.5, 0, 73.5, 5)
SOCKET_LENGTH = 10.80
SOCKET_WIDTH = 3.83  # Includes the wider recommended land-pattern envelope.
BODY_CAP = 2.20
UNDERSIDE = .50
GAP = .30
SPAN = hypot(30, 1)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def committed(commit, path):
    return git("show", f"{commit}:./{path.relative_to(ROOT)}")


def digest(data):
    return sha256(data).hexdigest()


def clip(poly, box):
    """Clip the outline by each half-plane of the component's enclosing box."""
    for axis, bound, sign in ((0, box[0], 1), (0, box[2], -1),
                              (1, box[1], 1), (1, box[3], -1)):
        output = []
        for a, b in zip(poly[-1:] + poly[:-1], poly):
            da, db = (a[axis] - bound) * sign, (b[axis] - bound) * sign
            if (da >= 0) != (db >= 0):
                t = da / (da - db)
                output.append(tuple(x + t * (y - x) for x, y in zip(a, b)))
            if db >= 0:
                output.append(b)
        poly = output
    return poly


def lever(p):
    """Coordinates along and perpendicular to the supports, from their midpoint."""
    x, y = p[0] - 68, p[1] - 3.5
    return (30*x - y) / SPAN**2, (x + 30*y) / SPAN


def levers(vertices):
    return tuple(max(abs(v[i]) for v in map(lever, vertices)) for i in range(2))


def bounds(audit, fp, origin, angle, layer):
    vertices = []
    for graphic in audit.blocks(fp, "fp_", 2):
        if f'(layer "{layer}")' not in graphic:
            continue
        kind = graphic.split()[0]
        if kind == "fp_text":
            continue
        if kind == "fp_circle":
            center, = audit.points(graphic, "center")
            end, = audit.points(graphic, "end")
            radius = hypot(*(x-y for x, y in zip(center, end)))
            x, y = audit.rotate(center, angle)
            vertices.extend(((x-radius, y-radius), (x+radius, y+radius)))
        else:
            assert kind in ("fp_rect", "fp_poly", "fp_line"), kind
            xy = [point for key in ("start", "end", "xy")
                  for point in audit.points(graphic, key)]
            if kind == "fp_rect":
                xy = list(product(*zip(*xy)))
            vertices.extend(audit.rotate(point, angle) for point in xy)
    if vertices:
        x, y = zip(*vertices)
        return min(x)+origin[0], min(y)+origin[1], max(x)+origin[0], max(y)+origin[1]


def rectangle(box):
    left, top, right, bottom = box
    return [(left, top), (right, top), (right, bottom), (left, bottom)]


def box_gap(a, b):
    return hypot(max(a[0]-b[2], b[0]-a[2], 0), max(a[1]-b[3], b[1]-a[3], 0))


def geometry(audit, board, outline, pads):
    overlaps, near_socket = {}, {}
    for fp in audit.blocks(board, "footprint", 1):
        if not re.search(r'^\t\t\(layer "F.Cu"\)', fp, re.M):
            continue
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
        x, y, *rotation = audit.points(fp, "at")[0]
        angle = -radians(rotation[0]) if rotation else 0
        if ref.startswith("H"):
            continue
        entry = {}
        for layer in ("F.Fab", "F.CrtYd"):
            box = bounds(audit, fp, (x, y), angle, layer)
            region = clip(outline, box) if box else []
            if region:
                entry[layer] = {"box_xy": box, "overlap_levers": levers(region)}
                if clip(rectangle(SOCKET_RESERVE), box):
                    near_socket.setdefault(ref, []).append(layer)
        if entry:
            overlaps[ref] = entry
    assert "J3" in overlaps and set(pads) == set(range(1, 41))
    return overlaps, near_socket


def drills_under_daughter(audit, board, outline):
    drills = {}
    for fp in audit.blocks(board, "footprint", 1):
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
        x, y, *rotation = audit.points(fp, "at")[0]
        angle = -radians(rotation[0]) if rotation else 0
        for pad in audit.blocks(fp, r'pad "[^"]*" (?:np_thru_hole|thru_hole) ', 2):
            spec, = re.findall(r"\(drill ([^()]*)", pad)
            drill = tuple(map(float, spec.removeprefix("oval ").split()))
            dx, dy = audit.rotate(audit.points(pad, "at")[0][:2], angle)
            px, py = x+dx, y+dy
            radius = max(drill)/2
            if clip(outline, (px-radius, py-radius, px+radius, py+radius)):
                drills.setdefault(ref, []).append({"xy": (px, py), "drill": drill,
                                                     "pad": pad.split('"')[1]})
    return drills


def solve(pads, obstacles, mated, solder, tilt, mismatch, flex, tolerance):
    # Effective mean of the supports is h +/- tolerance. Individual seat errors
    # feed the mismatch independently of the tolerance on their mean.
    def excursion(arms):
        along, across = arms
        return along*mismatch + across*tilt + flex

    contact = {}
    low, high = GUIDE_BAND[0] + solder[1], GUIDE_BAND[1] + solder[0]
    for number, (x, y) in pads.items():
        arms = tuple(map(abs, lever((67.5+x, 2.5+y))))
        delta = excursion(arms)
        contact[number] = {"xy": (67.5+x, 2.5+y), "levers": arms,
                           "effective_window": (low+delta, high-delta)}
    lower_pad = max(contact, key=lambda n: contact[n]["effective_window"][0])
    pad_window = contact[lower_pad]["effective_window"]
    socket_delta = excursion(levers(rectangle(socket_box())))
    lower, upper = low + socket_delta, high - socket_delta
    assert lower >= pad_window[0] and upper <= pad_window[1]
    obstacles_result = {}
    for ref, entry in obstacles.items():
        if ref == "J3":
            continue
        arms = tuple(max(row["overlap_levers"][i] for row in entry.values())
                     for i in range(2))
        h = mated if ref == "J2001" else BODY_CAP
        delta = excursion(arms)
        obstacles_result[ref] = {"assigned_assembled_base_cap": h, "levers": arms,
                                 "required_mean": h+UNDERSIDE+GAP+delta}
    limiting = max(obstacles_result, key=lambda ref: obstacles_result[ref]["required_mean"])
    low_common = max(lower, obstacles_result[limiting]["required_mean"])
    nominal = (low_common + upper)/2
    for row in obstacles_result.values():
        row["sample_max_base_height_at_nominal"] = (
            nominal-tolerance-excursion(row["levers"])-UNDERSIDE-GAP)
    return {"mismatch": mismatch, "transverse_slope": tilt, "flex_amplitude": flex,
            "solder_sum_range": solder, "mean_tolerance": tolerance,
            "pad_only_mean_window": pad_window, "socket_guard_excursion": socket_delta,
            "all_contacts": contact, "maximum_excursion_pad": lower_pad,
            "component_limit": limiting, "component_checks": obstacles_result,
            "effective_mean_window": (low_common, upper),
            "nominal_window_with_mean_tolerance": (low_common+tolerance, upper-tolerance),
            "midpoint_nominal": nominal, "passes": low_common+2*tolerance <= upper}


def socket_box():
    return (67.5-SOCKET_LENGTH/2, 2.5-SOCKET_WIDTH/2,
            67.5+SOCKET_LENGTH/2, 2.5+SOCKET_WIDTH/2)


def main():
    audit_path = ROOT / "review/mech-daughter-fastener-tol/audit.py"
    audit = types.ModuleType("fastener")
    audit.__file__ = str(audit_path)
    exec(compile(committed(FASTENER, audit_path), str(audit_path), "exec"), audit.__dict__)
    board_path, coupon, base, _, pads, _, hole_courtyards = audit.read_geometry()
    ledger = audit.PROPOSAL / "board-evidence.json"
    catalog = ROOT / "experiments/stacked-expansion/hirose-df40-catalog.pdf"
    cad_paths = (audit.MANIFEST, board_path, coupon, ledger, catalog)
    with TemporaryDirectory() as scratch:
        inputs = {}
        for path in cad_paths:
            copy = Path(scratch) / path.name
            copyfile(path, copy)
            private = copy.read_bytes()
            assert private == committed(PARENT, path)
            inputs[path.name] = digest(private)
        assert inputs[board_path.name] == digest(base.encode())
    slot = json.loads(committed(SLOT, ROOT / "review/mech-daughter-kinematic-slot/evidence.json"))
    assert slot["base_sha256"] == inputs[board_path.name]
    assert slot["daughter_sha256"] == inputs[coupon.name]
    outline = [tuple(p) for p in json.loads(ledger.read_text())["proposal_edge_xy_mm"]]
    corners = {p for line in audit.edge_lines(base) for p in line}
    assert corners == set(product((0, 90), (0, 40)))
    overlaps, near_socket = geometry(audit, base, outline, pads)
    metrics = audit.PROPOSAL / "metrics.json"
    assert metrics.read_bytes() == committed(PARENT, metrics)
    expected = json.loads(metrics.read_text())["overlapping_base_front_refs_needing_z_verification"]
    assert set(overlaps) == set(expected) | {"J3"}
    drills = drills_under_daughter(audit, base, outline)
    assert set(audit.HOLES) <= set(drills)

    # Pitch/roll from the two seats plus residual local flex. Both signs covered.
    cases = {
        "parallel_reference": solve(pads, overlaps, 2.55, (0,.10), 0, 0, 0, 0),
        "bare_or_low_profile_coax": solve(pads, overlaps, 2.05, (0,.10), .001, .035, .003, .05),
        "tall_coax": solve(pads, overlaps, 2.55, (0,.10), .001, .035, .003, .05),
        "excess_support_mismatch": solve(pads, overlaps, 2.55, (0,.10), .001, .15, .003, .05),
        "excess_coax_height": solve(pads, overlaps, 2.95, (0,.10), .001, .035, .003, .05),
        "excess_local_flex": solve(pads, overlaps, 2.55, (0,.10), .001, .035, .030, .05),
    }

    preferred = cases["tall_coax"]
    assert preferred["passes"] and not cases["excess_support_mismatch"]["passes"]
    assert not cases["excess_local_flex"]["passes"]
    assert not cases["excess_coax_height"]["passes"]
    assert cases["excess_coax_height"]["component_limit"] == "J2001"
    nominal = preferred["midpoint_nominal"]
    budget = min(nominal-.05-3.60, 3.75-nominal-.05)
    socket_along, socket_across = levers(rectangle(socket_box()))
    clearance_mismatch_cap = (budget-.003-socket_across*.001)/socket_along
    clearance_flex_cap = budget-socket_along*.035-socket_across*.001
    # Worst longitudinal Z difference over the maximum plug housing width.
    # Treat total peak-to-peak slope plus residual flex as warpage conservatively.
    body_length = SOCKET_LENGTH
    warp_budget = .02
    across_longitudinal = body_length / SPAN
    along_longitudinal = body_length * 30 / SPAN**2
    max_warp_mismatch = (warp_budget-2*.003-across_longitudinal*.001)/along_longitudinal
    max_warp_flex = (warp_budget-along_longitudinal*.035-across_longitudinal*.001)/2
    assert .035 < max_warp_mismatch and .003 < max_warp_flex
    socket_gaps = {ref: {layer: box_gap(socket_box(), row["box_xy"])
                         for layer, row in overlaps[ref].items()}
                   for ref in near_socket if ref != "J3"}
    assert socket_gaps and min(v for row in socket_gaps.values() for v in row.values()) > 0
    delta = preferred["socket_guard_excursion"]
    solder_min = max(0, nominal+.05+delta-GUIDE_BAND[1])
    solder_max = nominal-.05-delta-GUIDE_BAND[0]
    assert solder_min == 0 and solder_max >= .10
    outline_levers = levers(outline)
    free_cable_cap = (nominal-.05-UNDERSIDE-GAP
                      - outline_levers[0]*.035 - outline_levers[1]*.001 - .003)
    assert free_cable_cap > 2.55
    for case in cases.values():
        case["longitudinal_max_span"] = (along_longitudinal*case["mismatch"]
                                         + across_longitudinal*case["transverse_slope"]
                                         + 2*case["flex_amplitude"])

    result = {"git_parent": PARENT, "input_sha256": inputs,
              "base_outline_corners_xy": sorted(corners), "base_hole_diameter": 2.20,
              "daughter_outline_xy": outline, "base_drilled_pads_under_daughter": drills,
              "free_coax_cable_height_cap_at_nominal": free_cable_cap,
              "supports_xy": audit.HOLES, "support_span": SPAN,
              "support_courtyards": hole_courtyards, "datum": audit.DATUM,
              "socket_check_xy": socket_box(), "socket_gaps_to_reserved_neighbors": socket_gaps,
              "admissible_solder_sum_at_nominal": (solder_min, solder_max),
              "socket_reserve_xy": SOCKET_RESERVE, "socket_reserve_intersections": near_socket,
              "overlaps": overlaps, "underside_study_cap": UNDERSIDE, "required_gap": GAP,
              "effective_connector_guide_band_excluding_solder": GUIDE_BAND,
              "local_excursion_budget_at_nominal": budget,
              "longitudinal_warpage_limit": warp_budget,
              "combined_limit_formula": {"mismatch_factor": along_longitudinal,
                                         "transverse_slope_factor": across_longitudinal,
                                         "flex_amplitude_factor": 2},
              "max_mismatch_at_study_slope_and_flex": min(clearance_mismatch_cap, max_warp_mismatch),
              "max_flex_at_study_slope_and_mismatch": min(clearance_flex_cap, max_warp_flex),
              "cases": cases, "net_joins_closed": 0}
    # Keep one full per-pad and per-body audit. Other cases retain the extrema.
    for name, case in cases.items():
        if name != "tall_coax":
            del case["all_contacts"], case["component_checks"]
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
