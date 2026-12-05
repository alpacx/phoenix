"""Read-only mechanical audit. Run with Python 3 and redirect stdout to evidence.json."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from math import asin, cos, degrees, dist, hypot, radians, sin
from pathlib import Path
import re
from shutil import copyfile
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json"
PROPOSAL = ROOT / "review/mech-daughter-proposal"
WINDOW = (49, 0, 87, 8)
DATUM = (67.5, 2.5)
HOLES = {"H8101": (53, 4), "H8102": (83, 3)}


def blocks(source, prefix, tabs):
    indent = "\t" * tabs
    return re.findall(rf"^{indent}\(({prefix}[^\n]*\n.*?)^{indent}\)", source, re.M | re.S)


def points(source, key):
    return [tuple(map(float, s.split())) for s in re.findall(rf"\({key} ([^()]+)\)", source)]


def rotate(p, angle):
    x, y = p
    return x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle)


def offset(p, q):
    return tuple(a - b for a, b in zip(p, q))


def distance_to_segment(p, a, b):
    dx, dy = offset(b, a)
    x, y = offset(p, a)
    f = max(0, min(1, (x * dx + y * dy) / (dx * dx + dy * dy)))
    return hypot(x - f * dx, y - f * dy)


def courtyard_boxes(footprint, origin, angle):
    layers = defaultdict(list)
    for graphic in blocks(footprint, "fp_", 2):
        layer = re.search(r'\(layer "([FB]\.CrtYd)"\)', graphic)
        if not layer:
            continue
        kind = graphic.split()[0]
        if kind == "fp_circle":
            center, = points(graphic, "center")
            end, = points(graphic, "end")
            radius = dist(center, end)
            x, y = rotate(center, angle)
            bounds = [(x - radius, y - radius), (x + radius, y + radius)]
        else:
            assert kind in ("fp_rect", "fp_line", "fp_poly"), kind
            vertices = (points(graphic, "start") + points(graphic, "end") + points(graphic, "xy"))
            if kind == "fp_rect":
                vertices = list(product(*zip(*vertices)))
            bounds = [rotate(p, angle) for p in vertices]
        layers[layer[1]].extend((x + origin[0], y + origin[1]) for x, y in bounds)
    for layer, vertices in layers.items():
        xs, ys = zip(*vertices)
        yield layer, (min(xs), min(ys), max(xs), max(ys))


def box_distance(p, box):
    x, y = p
    l, n, r, s = box
    return hypot(max(l - x, 0, x - r), max(n - y, 0, y - s))


def edge_lines(source):
    return [(points(g, "start")[0], points(g, "end")[0])
            for g in blocks(source, "gr_line", 1) if '(layer "Edge.Cuts")' in g]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_geometry():
    manifest = json.loads(MANIFEST.read_text())
    board = MANIFEST.parent / manifest["board"]
    coupon = PROPOSAL / "daughter-proposal.kicad_pcb"
    ledger = json.loads((PROPOSAL / "board-evidence.json").read_text())
    assert digest(board) == manifest["sha256"] == ledger["source_sha256"]
    with TemporaryDirectory() as scratch:
        copies = [Path(scratch) / p.name for p in (board, coupon)]
        for source, target in zip((board, coupon), copies):
            copyfile(source, target)
            assert digest(source) == digest(target)
        base, daughter = [p.read_text() for p in copies]
    lines = edge_lines(daughter)
    loop = ledger["proposal_edge_xy_mm"]
    assert {tuple(sorted((tuple(a), tuple(b)))) for a, b in zip(loop, loop[1:] + loop[:1])} == {
        tuple(sorted(line)) for line in lines}
    circles = {points(g, "center")[0]: round(dist(points(g, "center")[0], points(g, "end")[0]), 8)
               for g in blocks(daughter, "gr_circle", 1) if '(layer "Edge.Cuts")' in g}
    assert circles == dict.fromkeys(HOLES.values(), 1.1)
    assert not blocks(daughter, "footprint", 1)
    pads, courtyards, hole_courtyards = {}, defaultdict(list), {}
    local_npth = set()
    for fp in blocks(base, "footprint", 1):
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
        at = points(fp, "at")[0]
        origin = at[:2]
        angle = -radians(at[2]) if len(at) == 3 else 0
        if ref in HOLES:
            assert origin == HOLES[ref]
            npth, = blocks(fp, r'pad "[^"]*" np_thru_hole ', 2)
            assert points(npth, "at")[0][:2] == (0, 0) and points(npth, "drill") == [(2.2,)]
        for pad in blocks(fp, r'pad "[^"]*" np_thru_hole ', 2):
            x, y = rotate(points(pad, "at")[0][:2], angle)
            if 49 <= x + origin[0] <= 87 and 0 <= y + origin[1] <= 8:
                local_npth.add(ref)
        if ref == "J3":
            assert origin == DATUM and angle == 0
            pads = {int(p.split('"')[1]): points(p, "at")[0][:2]
                    for p in blocks(fp, r'pad "\d+" ', 2)}
        for layer, box in courtyard_boxes(fp, origin, angle):
            if ref in HOLES:
                hole_courtyards.setdefault(ref, {})[layer] = box
            elif box[0] <= WINDOW[2] and box[2] >= WINDOW[0] and box[1] <= WINDOW[3] and box[3] >= WINDOW[1]:
                courtyards[layer].append((ref, box))
    assert set(pads) == set(range(1, 41))
    assert local_npth == set(HOLES)
    assert all(courtyards.values()) and len(courtyards) == 2
    return board, coupon, base, lines, pads, courtyards, hole_courtyards


def main():
    board, coupon, base, lines, pads, courtyards, hole_courtyards = read_geometry()
    radial_play = (2.20 - .08 - 2.00) / 2
    position_xy = .075
    pair_error = 2 * hypot(position_xy, position_xy)
    # Opposite axial errors on each board. Rotation and translation preserve pitch.
    h1, h2 = HOLES.values()
    span = dist(h1, h2)
    span_error = hypot(30 + .15, -1) - hypot(30 - .15, -1)
    assert span_error > 4 * radial_play
    example_t, example_angle = .025, radians(.1)
    pad_radius = max(hypot(*p) for p in pads.values())
    pad_move = example_t + 2 * pad_radius * sin(example_angle / 2)
    result = {
        "manifest_sha256": digest(MANIFEST), "base_sha256": digest(board),
        "daughter_sha256": digest(coupon), "window_xy_mm": WINDOW,
        "j3_datum_mm": DATUM, "j3_pad_centers_relative_mm": pads,
        "j3_farthest_pads": [i for i, p in pads.items() if abs(hypot(*p) - pad_radius) < 1e-10],
        "j3_capture_screen_mm": .33 - pad_move,
        "j3_required_radial_free_play_before_connector_registration_mm": pad_move,
        "j3_zero_load_geometric_budget_residual_mm": -pad_move,
        "combined_example": {"radial_translation_mm": example_t, "absolute_rotation_deg": .1},
        "nominal_pitch_mm": span, "fixed_axis_pitch_counterexample_mm": span_error,
        "floating_axis_pitch_deficit_mm": span_error - 4 * radial_play,
        "floating_axis_min_equal_nominal_drill_for_counterexample_mm": 2.08 + span_error / 2,
        "nominal_centered_common_translation_radius_mm": .1,
        "common_shift_hole_first_example_mm": 2 * position_xy,
        "common_shift_j3_zero_load_residual_mm": -2 * position_xy,
        "max_equal_per_board_registration_per_axis_at_exact_j3_mm":
            radial_play / (2 * hypot(1, 1)),
        "fixed_axis_pitch_missing_radial_play_per_hole_mm": span_error / 2 - radial_play,
        "fixed_axis_min_nominal_drill_for_counterexample_mm": 2 + .08 + span_error,
        "nominal_hole_only_theta_max_deg_at_zero_translation":
            min(degrees(2 * asin(.1 / (2 * dist(p, DATUM)))) for p in HOLES.values()),
        "courtyards_in_window": courtyards, "mount_courtyards": hole_courtyards,
        "mounts": {},
    }
    for ref, p in HOLES.items():
        edge = min(distance_to_segment(p, *line) for line in lines)
        base_edge = min(distance_to_segment(p, *line) for line in edge_lines(base))
        assert edge == base_edge == p[1]
        travel = example_t + 2 * dist(p, DATUM) * sin(example_angle / 2)
        centering = hypot(position_xy, position_xy) + travel
        nearby = {layer: min((box_distance(p, box), name) for name, box in boxes)
                  for layer, boxes in courtyards.items()}
        result["mounts"][ref] = {
            "xy_mm": p, "nominal_npth_mm": 2.2, "nominal_edge_distance_mm": edge,
            "nominal_radial_play_mm": .1, "min_size_radial_play_mm": radial_play,
            "residual_j3_centered_fixed_axes_mm": radial_play - pair_error,
            "residual_combined_fixed_axes_mm": radial_play - pair_error - travel,
            "min_nominal_drill_j3_centered_mm": 2.08 + 2 * pair_error,
            "min_nominal_drill_combined_mm": 2.08 + 2 * (pair_error + travel),
            "max_head_od_nominal_mm": 2 * edge,
            "max_head_od_cnc_regular_nominal_pose_mm": 2 * (edge - .20 - .075),
            "max_head_od_cnc_precision_nominal_pose_mm": 2 * (edge - .10 - .075),
            "max_head_od_cnc_regular_combined_mm": 2 * (edge - .20 - centering),
            "max_head_od_cnc_precision_combined_mm": 2 * (edge - .10 - centering),
            "head_5_4_remaining_edge_budget_combined_mm": edge - 2.7 - centering,
            "nearest_other_base_courtyard_box_mm": nearby,
            "max_base_coplanar_od_with_position_allowance_mm":
                {layer: 2 * (d - hypot(position_xy, position_xy)) for layer, (d, _) in nearby.items()},
        }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
