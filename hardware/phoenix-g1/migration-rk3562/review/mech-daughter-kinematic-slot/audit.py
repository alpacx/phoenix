"""Reproduce the read-only NPTH capsule and fixed-base envelope audit."""
from itertools import product
import json
from math import atan2, cos, degrees, dist, hypot, radians, sin
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import types

ROOT = Path(__file__).resolve().parents[2]
PRIOR = "24908ec9ab9abf62c653eb9d7db73adb5a89e0b7"
PARENT = "f29da0a2b674d37a9375e48dedb9b6d2e955e149"
BASE_SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
XY = .075
SIZE_TOL = .08
DRIFT = .025
THETA = radians(.1)
WIDTH, LENGTH = 2.95, 3.55
OUTER = ("F.Cu", "B.Cu")


def previous_audit():
    path = ROOT / "review/mech-daughter-fastener-tol/audit.py"
    relative = path.relative_to(Path.cwd())
    source = subprocess.check_output(["git", "show", f"{PRIOR}:{relative}"], text=True)
    module = types.ModuleType("fastener")
    module.__file__ = str(path)
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


def copper_audit(base, a):
    """Distances to enclosing disks for pads and exact capsules for tracks."""
    objects = {layer: [] for layer in OUTER}
    for fp in a.blocks(base, "footprint", 1):
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
        x, y, *angle = a.points(fp, "at")[0]
        angle = -radians(angle[0]) if angle else 0
        assert not any(f'(layer "{layer}")' in graphic
                       for graphic in a.blocks(fp, "fp_", 2) for layer in OUTER)
        for pad in a.blocks(fp, "pad ", 2):
            header = pad.splitlines()[0]
            if " np_thru_hole " in header:
                continue
            px, py = a.rotate(a.points(pad, "at")[0][:2], angle)
            center = x + px, y + py
            width, height = a.points(pad, "size")[0]
            radius = hypot(width, height) / 2
            if header.endswith(" circle"):
                assert width == height
                radius = width / 2
            if header.endswith(" custom"):
                assert set(re.findall(r"\((gr_\w+)", pad)) == {"gr_poly"}
                assert all(n == (0,) for n in a.points(pad, "width"))
                radius = max(radius, *(hypot(*p) for p in a.points(pad, "xy")))
            assert header.split()[-1] in ("rect", "roundrect", "circle", "oval", "custom")
            layers = re.search(r"\(layers ([^\n]+)\)", pad)[1]
            for layer in OUTER:
                if f'"{layer}"' in layers or '"*.Cu"' in layers:
                    objects[layer].append((ref + "." + header.split('"')[1], center, center, radius))
    for segment in a.blocks(base, "segment", 1):
        layer = re.search(r'\(layer "([^"]+)"\)', segment)[1]
        if layer in objects:
            start, = a.points(segment, "start")
            end, = a.points(segment, "end")
            width, = a.points(segment, "width")[0]
            objects[layer].append((re.search(r'\(uuid "([^"]+)"', segment)[1], start, end, width / 2))
    for via in a.blocks(base, "via", 1):
        center, = a.points(via, "at")
        diameter, = a.points(via, "size")[0]
        layers = re.search(r"\(layers ([^\n]+)\)", via)[1]
        for layer in OUTER:
            if f'"{layer}"' in layers:
                objects[layer].append((re.search(r'\(uuid "([^"]+)"', via)[1], center, center, diameter / 2))
    assert not a.blocks(base, "arc|gr_poly|gr_rect|gr_arc", 1)
    assert not any(f'(layer "{layer}")' in zone
                   for zone in a.blocks(base, "zone", 1) if "(filled_polygon" in zone
                   for layer in OUTER)

    def closest(point, shapes):
        return min(((dist(point, start) if start == end else a.distance_to_segment(point, start, end))
                    - radius, label) for label, start, end, radius in shapes)

    return {ref: {layer: closest(point, shapes) for layer, shapes in objects.items()}
            for ref, point in a.HOLES.items()}


def model(a, slot, round_hole, pads, edges, courtyard, copper, axis):
    slot_xy, round_xy = a.HOLES[slot], a.HOLES[round_hole]
    pitch = a.offset(slot_xy, round_xy)
    axis_vector = cos(axis), sin(axis)
    half_straight = (LENGTH - WIDTH) / 2
    ends = [tuple(sign * half_straight * v for v in axis_vector) for sign in (-1, 1)]
    # Extreme differential position errors of the four independent holes.
    corner = max(a.distance_to_segment(e, *ends) for e in product((-4 * XY, 4 * XY), repeat=2))
    pad_radius = max(hypot(*p) for p in pads.values())
    rotation_chord = 2 * sin(THETA / 2)
    pitch_rotation = hypot(*pitch) * rotation_chord
    round_rotation = dist(round_xy, a.DATUM) * rotation_chord
    span_low = hypot(30 - 2 * XY, 1 - 2 * XY)
    span_high = hypot(30 + 2 * XY, 1 + 2 * XY)
    results = {}
    radial = (2.20 - SIZE_TOL - 2.00) / 2
    slot_radial = (WIDTH - SIZE_TOL - 2.00) / 2
    for scheme, base_play in (("fixed", 0), ("floating", radial)):
        round_play = radial + base_play
        center_residual = round_play - DRIFT
        # The translation projects the round-hole mismatch onto its usable disk.
        # The independent residual translation is then allowed in any direction.
        total_slot_error = corner + pitch_rotation + center_residual + DRIFT
        translation = max(0, 2 * XY * hypot(1, 1) + round_rotation - center_residual) + DRIFT
        projected_center_motion = translation + dist(slot_xy, a.DATUM) * rotation_chord + XY * hypot(1, 1)
        margins = {}
        for ref, p in ((slot, slot_xy), (round_hole, round_xy)):
            edge = min(a.distance_to_segment(p, *line) for line in edges)
            assert edge == p[1]
            if ref == slot:
                # Nominal daughter frame: three XY errors, differential rotation,
                # round residual and possible fastener float on the base.
                north = 3 * XY + pitch_rotation + round_play + base_play
                all_direction = 3 * XY * hypot(1, 1) + pitch_rotation + round_play + base_play
                slot_radius = (LENGTH + SIZE_TOL) / 2
                # Opening and screw share the daughter registration error.
                cover_radius = slot_radius + (all_direction + XY * hypot(1, 1))
            else:
                north = XY + radial
                all_direction = XY * hypot(1, 1) + radial
                cover_radius = (2.20 + SIZE_TOL) / 2 + radial
            edge_available = min(
                a.distance_to_segment(p, start, end) -
                (north if start[0] == end[0] or start[1] == end[1] else all_direction)
                for start, end in edges
            )
            nearby = {layer: min((a.box_distance(p, box), name) for name, box in boxes)
                      for layer, boxes in courtyard.items()}
            margins[ref] = {
                "role": "slot" if ref == slot else "round",
                "max_washer_od_daughter_regular_precision": [2 * (edge_available - route)
                                                             for route in (.20, .10)],
                "sufficient_od_to_cover_opening": 2 * cover_radius,
                "daughter_edge_north_motion_bound": north,
                "base_copper_distance_lower_bound_and_object": copper[ref],
                "base_courtyard_distance_lower_bound_and_ref": nearby,
                "max_od_if_coplanar_with_base_courtyard": {
                    layer: 2 * (distance - XY * hypot(1, 1) - base_play)
                    for layer, (distance, _) in nearby.items()},
            }
        major = (LENGTH + SIZE_TOL) / 2 + XY * hypot(1, 1)
        results[scheme] = {
            "round_margin_combined": 0.0,
            "slot_margin_combined": slot_radial + base_play - total_slot_error,
            "axis_segment_ends_xy_mm": [tuple(v + p for v, p in zip(e, slot_xy)) for e in ends],
            "slot_min_ligament_daughter_regular_lower_bound": slot_xy[1] - major - .20,
            "projected_slot_clearance_to_base_copper_lower_bound": {
                layer: distance - (LENGTH + SIZE_TOL) / 2 - projected_center_motion
                for layer, (distance, _) in copper[slot].items()},
            "slot_margin_if_width_and_length_both_reduced_by_0_10_mm":
                slot_radial + base_play - total_slot_error - .05,
            "slot_width_needed_at_same_straight_length": 2 + SIZE_TOL + 2 * (total_slot_error - base_play),
            "j3_zero_angle_minimax_required_radial_play_with_drift": 2 * XY * hypot(1, 1) - round_play + 2 * DRIFT,
            "j3_zero_angle_minimax_required_radial_play_no_drift": 2 * XY * hypot(1, 1) - round_play,
            "j3_combined_sufficient_radial_play": translation + pad_radius * rotation_chord,
            "per_board_xy_max_at_neutral_j3_without_drift": round_play / (2 * hypot(1, 1)),
            "mounts": margins,
        }
    return {
        "slot": slot, "round": round_hole, "axis_deg": degrees(axis) % 180,
        "max_span_difference_all_corners": span_high - span_low,
        "cases": results,
    }


def main():
    a = previous_audit()
    board, coupon, base, edges, pads, courtyard, _ = a.read_geometry()
    assert a.digest(board) == BASE_SHA
    prior_path = a.MANIFEST.relative_to(Path.cwd())
    parent_manifest = subprocess.check_output(["git", "show", f"{PARENT}:{prior_path}"])
    assert parent_manifest == a.MANIFEST.read_bytes()
    with TemporaryDirectory() as scratch:
        # Project settings are also examined from an isolated copy.
        config = Path(scratch) / board.with_suffix(".kicad_pro").name
        config.write_bytes(board.with_suffix(".kicad_pro").read_bytes())
        rules = json.loads(config.read_text())["board"]["design_settings"]["rules"]
    assert a.edge_lines(base) and len(a.edge_lines(base)) == 4
    x_axis = 0
    pitch_axis = atan2(-1, 30)
    transverse_axis = pitch_axis + radians(90)
    copper = copper_audit(base, a)
    hypotheses = [model(a, slot, other, pads, edges, courtyard, copper, axis)
                  for slot, other in (("H8101", "H8102"), ("H8102", "H8101"))
                  for axis in (x_axis, pitch_axis, transverse_axis)]
    for h in hypotheses:
        for case in h["cases"].values():
            assert case["slot_margin_combined"] >= 0
            assert case["slot_margin_if_width_and_length_both_reduced_by_0_10_mm"] < 0
            assert case["slot_min_ligament_daughter_regular_lower_bound"] >= rules["min_copper_edge_clearance"]
            assert min(case["projected_slot_clearance_to_base_copper_lower_bound"].values()) >= rules["min_hole_clearance"]
    evidence = {
        "parent_git": PARENT, "base_sha256": BASE_SHA, "manifest_sha256": a.digest(a.MANIFEST),
        "daughter_sha256": a.digest(coupon), "project_sha256": a.digest(board.with_suffix(".kicad_pro")),
        "window_xy_mm": a.WINDOW, "j3_datum_mm": a.DATUM, "j3_pad_centers_relative_mm": pads,
        "j3_farthest_pads": [i for i, p in pads.items() if hypot(*p) == max(hypot(*q) for q in pads.values())],
        "assumptions": {"position_per_axis_mm": XY, "width_length_tolerance_mm": SIZE_TOL,
                        "translation_residual_mm": DRIFT, "absolute_rotation_deg": degrees(THETA),
                        "max_shank_mm": 2, "round_drill_mm": 2.20},
        "slot_nominal_width_length_mm": [WIDTH, LENGTH],
        "original_pitch_difference_mm": hypot(30.15, 1) - hypot(29.85, 1),
        "original_four_round_hole_play_mm": 4 * (2.20 - SIZE_TOL - 2) / 2,
        "project_min_hole_clearance_mm": rules["min_hole_clearance"],
        "electrical_joins_closed": 0, "hypotheses": hypotheses,
    }
    print(json.dumps(evidence, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
