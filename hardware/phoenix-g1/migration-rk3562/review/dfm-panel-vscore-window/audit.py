"""Read-only V-score study. CAD geometry extraction adapted from 14be33f."""
from hashlib import sha256
import json
from math import asin, cos, degrees, hypot, radians, sin, tan
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory


def parse(source):
    stack = [[]]
    for token in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', source):
        if token == '(':
            stack.append([])
        elif token == ')':
            item = stack.pop()
            stack[-1].append(item)
        else:
            stack[-1].append(token.strip('"'))
    assert len(stack) == 1 and len(stack[0]) == 1
    return stack[0][0]


def items(node, key):
    return [child for child in node if isinstance(child, list) and child[0] == key]


def one(node, key, default=None):
    return next(iter(items(node, key)), default)


def xy(node):
    return tuple(map(float, node[1:3]))


def edges(points):
    return zip(points, points[1:] + points[:1])


PROJECT = Path(__file__).resolve().parents[2]
CHECKPOINT = PROJECT / 'experiments/phy-power-parallel'
MANIFEST = CHECKPOINT / 'layout-eth-cfg-ext-lcsc.json'
ENVELOPES = PROJECT / 'review/mech-connector-envelopes/envelopes.json'
LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rotation(angle):
    c, s = cos(radians(angle)), sin(radians(angle))
    return lambda x, y: (c*x + s*y, -s*x + c*y)


def angle(at, default=0):
    return float(at[3]) if len(at) > 3 else default


def bounds(points, extra=0):
    xs, ys = zip(*points)
    return (min(xs)-extra, min(ys)-extra, max(xs)+extra, max(ys)+extra)


def rectangle(center, size, degrees):
    x, y = center
    w, h = size
    rotate = rotation(degrees)
    return bounds((x+dx, y+dy) for dx, dy in
                  (rotate(i*w/2, j*h/2) for i in (-1, 1) for j in (-1, 1)))


def uuid(node):
    return one(node, 'uuid')[1]


def collect(board, envelopes):
    copper, holes, courtyards, planes = [], [], [], []
    for shape in items(board, 'segment'):
        copper.append((uuid(shape), 'segment', [one(shape, 'layer')[1]],
                       bounds([xy(one(shape, key)) for key in ('start', 'end')],
                              float(one(shape, 'width')[1])/2)))
    assert not items(board, 'arc')
    for via in items(board, 'via'):
        assert one(via, 'layers')[1:] == ['F.Cu', 'B.Cu']
        pos = [xy(one(via, 'at'))]
        copper.append((uuid(via), 'via', LAYERS, bounds(pos, float(one(via, 'size')[1])/2)))
        holes.append((uuid(via), 'via PTH', bounds(pos, float(one(via, 'drill')[1])/2)))
    drills = {hole['uuid']: hole for hole in envelopes['footprint_drills']}
    for footprint in items(board, 'footprint'):
        ref = next(p[2] for p in items(footprint, 'property') if p[1] == 'Reference')
        at = one(footprint, 'at')
        fx, fy = xy(at)
        footprint_angle = angle(at)
        rotate = rotation(footprint_angle)

        def place(local):
            x, y = rotate(*local)
            return fx+x, fy+y

        for pad in items(footprint, 'pad'):
            pad_at = one(pad, 'at')
            center = place(xy(pad_at))
            pad_angle = angle(pad_at, footprint_angle)
            label = f'{ref}.{pad[1]}'
            pad_id = uuid(pad)
            drill = drills.pop(pad_id, None)
            assert bool(drill) == bool(one(pad, 'drill'))
            if drill:
                assert hypot(*(a-b for a, b in zip(center, drill['center_xy_mm']))) < 1e-6
                holes.append((pad_id, f"{label} {'PTH' if drill['plated'] else 'NPTH'}",
                              rectangle(center, drill['size_xy_mm'], drill['angle_kicad_deg'])))
            layers = one(pad, 'layers')[1:]
            layers = LAYERS if '*.Cu' in layers else [layer for layer in LAYERS if layer in layers]
            if not layers or pad[2] == 'np_thru_hole':
                continue
            size = xy(one(pad, 'size'))
            bound = rectangle(center, size, pad_angle)
            if pad[3] == 'custom':
                primitives = one(pad, 'primitives')[1:]
                assert all(p[0] == 'gr_poly' and float(one(p, 'width')[1]) == 0 for p in primitives)
                pad_rotate = rotation(pad_angle)
                points = [pad_rotate(*xy(point)) for p in primitives for point in one(p, 'pts')[1:]]
                bound = bounds([(bound[0], bound[1]), (bound[2], bound[3])]
                               + [(center[0]+x, center[1]+y) for x, y in points])
            copper.append((pad_id, label, layers, bound))

        courtyard_points = {}
        for shape in footprint[1:]:
            if not isinstance(shape, list):
                continue
            layer = one(shape, 'layer')
            if not layer or layer[1] not in ('F.CrtYd', 'B.CrtYd'):
                continue
            kind = shape[0]
            if not kind.startswith('fp_') or kind == 'fp_text':
                continue
            stroke = float(one(one(shape, 'stroke'), 'width')[1])/2
            if kind == 'fp_circle':
                center = xy(one(shape, 'center'))
                end = xy(one(shape, 'end'))
                box = bounds([place(center)], hypot(*(a-b for a, b in zip(center, end))) + stroke)
            elif kind in ('fp_line', 'fp_rect'):
                start, end = [xy(one(shape, key)) for key in ('start', 'end')]
                points = [start, end] if kind == 'fp_line' else [(x, y) for x in
                          (start[0], end[0]) for y in (start[1], end[1])]
                box = bounds(map(place, points), stroke)
            elif kind == 'fp_poly':
                box = bounds((place(xy(point)) for point in one(shape, 'pts')[1:]), stroke)
            else:
                raise ValueError(f'Unsupported courtyard shape {kind}')
            courtyard_points.setdefault(layer[1], []).extend([box[:2], box[2:]])
        for layer, points in courtyard_points.items():
            courtyards.append((ref, layer, bounds(points)))
        assert not any(one(zone, 'filled_polygon') for zone in items(footprint, 'zone'))
    assert not drills
    assert not any(isinstance(n, list) and n[0].startswith('gr_')
                   and one(n, 'layer', [None, None])[1] in LAYERS for n in board)
    for zone in items(board, 'zone'):
        for fill in items(zone, 'filled_polygon'):
            planes.append((uuid(zone), one(fill, 'layer')[1], list(map(xy, one(fill, 'pts')[1:]))))
    return copper, holes, courtyards, planes


def depth(box, y):
    return box[1] if y == 0 else 40-box[3]



# Distances use the board's inside direction on each edge. X is unrestricted
# along the score itself. Clipping is needed for an exact filled-plane witness.
def plane_witness(points, side):
    candidates = []
    for a, b in edges(points):
        candidates.extend(p for p in (a, b) if 0 <= p[0] <= 90)
        for x in (0, 90):
            if min(a[0], b[0]) < x < max(a[0], b[0]):
                y = a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
                candidates.append((x, y))
    return min(set(candidates), key=lambda p: (depth((*p, *p), side), p[0]), default=None)


def inside_strip(obj, side):
    box = obj[-1]
    return box[0] <= 90 and box[2] >= 0 and depth(box, side) <= 1.5


def inventory(side, copper, holes, courtyards, planes, bodies):
    copper_strip = [obj for obj in copper if inside_strip(obj, side)]
    drill_strip = [obj for obj in holes if inside_strip(obj, side)]
    courtyard_strip = [obj for obj in courtyards if inside_strip(obj, side)]
    nearest = {}
    plane_records = []
    for layer in LAYERS:
        distances = []
        for obj in copper:
            if layer in obj[2] and obj[-1][0] <= 90 and obj[-1][2] >= 0:
                distances.append((depth(obj[-1], side), obj[0], obj[1], obj[-1], None))
        for zone_id, plane_layer, points in planes:
            if plane_layer != layer:
                continue
            witness = plane_witness(points, side)
            if witness is None:
                continue
            distance = depth((*witness, *witness), side)
            if distance <= 1.5:
                plane_records.append((layer, zone_id, distance, witness))
            distances.append((distance, zone_id, 'filled zone', None, witness))
        nearest[layer] = min(distances, key=lambda row: row[:3])
    plated_ids = {hole[0] for hole in holes if hole[1].endswith(' PTH')
                  and hole[1] != 'via PTH'}
    return {
        'copper_strip': copper_strip, 'drill_strip': drill_strip,
        'courtyard_strip': courtyard_strip, 'filled_zones_in_strip': plane_records,
        'nearest_copper_by_layer': nearest,
        'nearest_drill': min((depth(obj[-1], side), obj) for obj in holes),
        'nearest_plated_pad_bound': min((depth(obj[-1], side), obj) for obj in copper
            if obj[0] in plated_ids),
        'nearest_via_bound': min((depth(obj[-1], side), obj) for obj in copper if obj[1] == 'via'),
        'nearest_courtyard': min((depth(obj[-1], side), obj) for obj in courtyards),
        'body_distances': {ref: depth(box, side) for ref, box in bodies.items()},
    }


THRESHOLD = .10
FAB_CLEARANCE = .40
STACKS = {'3313': (.0994, .550, .1088), '7628': (.2104, .400, .2028)}
THICKNESSES = (1.44, 1.60, 1.76)
# Fractions preserve the documented relative dielectric spacings while copper
# keeps the documented foil thickness. These are screening sections only.
FOILS = (.035, .0152, .0152, .0152, .0152, .035)


def z_intervals(thickness, stack):
    a, b, c = stack
    dielectrics = [a, b, c, b, a]
    scale = (thickness - sum(FOILS)) / sum(dielectrics)
    z = 0
    intervals = {}
    for i, layer in enumerate(LAYERS):
        intervals[layer] = (z, z + FOILS[i])
        z += FOILS[i]
        if i < len(dielectrics):
            z += dielectrics[i] * scale
    assert abs(z - thickness) < 1e-10
    return intervals


def blade_dist(clearance, z, cut, slope, error):
    # Positive x is inward in this cross-section. The nearest point lies on
    # the inward flank or its endpoints unless the copper is inside the blade.
    x = clearance - error
    if x <= max(0, cut-z) * slope and z <= cut:
        return 0.
    foot = max(0., min(cut, (z + slope * (cut * slope - x)) / (1 + slope*slope)))
    return hypot(x - (cut-foot)*slope, z-foot)


def uniform_limit(predicate, upper):
    if not predicate(0):
        return None
    lo, hi = 0., upper
    for _ in range(54):
        middle = (lo + hi) / 2
        if predicate(middle):
            lo = middle
        else:
            hi = middle
    return lo


def checks(sides, thickness, stack, cut, included_angle, error):
    slope = tan(radians(included_angle / 2))
    intervals = z_intervals(thickness, stack)
    by_face = {}
    for side, data in sides.items():
        by_face[side] = {}
        for face in ('F', 'B'):
            by_face[side][face] = rows = {}
            for layer, interval in intervals.items():
                z = interval[0] if face == 'F' else thickness - interval[1]
                clearance = data['nearest_copper_by_layer'][layer][0]
                rows[layer] = blade_dist(clearance, z, cut, slope, error)
            for name in ('nearest_plated_pad_bound', 'nearest_via_bound', 'nearest_drill'):
                rows[name] = blade_dist(data[name][0], 0, cut, slope, error)
    return by_face


def limiting(rows):
    return min((distance, side, face, label)
               for side, faces in rows.items() for face, checks in faces.items()
               for label, distance in checks.items())


def study(sides, thickness, stack, angle, error):
    def passes(cut, offset=error):
        return limiting(checks(sides, thickness, stack, cut, angle, offset))[0] >= THRESHOLD
    target = thickness / 3
    cap = uniform_limit(passes, thickness / 2)
    rows = checks(sides, thickness, stack, target, angle, error)
    # Symmetric blades on a central hinge, tooling envelope excluded.
    # This upper-bounds intrusion for both outward bends through 0–90 degrees.
    reach = thickness / 2 + error
    nearest_courtyard = min(data['nearest_courtyard'][0] for data in sides.values())
    courtyard_gap = nearest_courtyard - reach
    intrusion_budget = nearest_courtyard - error
    # h*sin(theta) bounds the strip swept inward by a rail pivoting outward.
    bend_limit = degrees(asin(max(0., min(1., intrusion_budget / (thickness / 2)))))
    body_gap = min(min(data['body_distances'].values()) for data in sides.values()) - reach
    return {
        'z_copper_intervals_from_front': z_intervals(thickness, stack),
        'nominal_one_third_web_depth': target,
        'depth_interval_copper_and_drill_only': [0, cap] if cap is not None else None,
        'residual_interval_copper_and_drill_only': [thickness-2*cap, thickness] if cap is not None else None,
        'limiting_at_depth_cap': limiting(checks(sides, thickness, stack, cap, angle, error))
        if cap is not None else None,
        'distances_at_one_third_web': rows,
        'limiting_at_one_third_web': limiting(rows),
        'max_inward_error_at_one_third_web': uniform_limit(lambda e: passes(target, e), .2),
        'rail_sweep_bound_from_edge': reach, 'courtyard_gap_lower_bound': courtyard_gap,
        'dimensioned_body_gap_lower_bound': body_gap,
        'max_bend_angle_degrees_for_courtyard_screen': bend_limit,
        'positive_courtyard_budget_before_bending': intrusion_budget,
        'geometric_one_third_web_pass': passes(target) and min(courtyard_gap, body_gap) > 0,
    }


def main(output):
    # At the mouth the horizontal gap is exact. Past a vertical tip the
    # nearest point is that tip, so both axes contribute.
    assert abs(blade_dist(.25, 0, .5, .2, .05) - .10) < 1e-12
    assert abs(blade_dist(.25, .6, .5, 0, .05) - hypot(.20, .10)) < 1e-12
    assert blade_dist(.20, .1, .6, .5, 0) == 0
    manifest = json.loads(MANIFEST.read_text())
    source = CHECKPOINT / manifest['board']
    parent_manifest = json.loads((CHECKPOINT / manifest['parent_checkpoint']).read_text())
    assert digest(MANIFEST) == 'f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe'
    assert digest(source) == manifest['sha256']
    assert digest(CHECKPOINT / parent_manifest['board']) == manifest['parent_sha256']
    assert digest(ENVELOPES) == '78f92958c5d5869e000344bb17fff562da4f88dfaa46c0f9da851281bf888826'
    envelopes = json.loads(ENVELOPES.read_text())
    assert envelopes['pcb_sha256'] == manifest['sha256']
    assert json.loads(source.with_suffix('.kicad_pro').read_text())[
        'board']['design_settings']['rules']['min_copper_edge_clearance'] == .25
    with TemporaryDirectory() as work:
        private = Path(work) / source.name
        shutil.copyfile(source, private)
        assert digest(private) == manifest['sha256']
        board = parse(private.read_text())
        copper, holes, courtyards, planes = collect(board, envelopes)
        assert digest(private) == manifest['sha256']
    outline = [sorted([xy(one(s, 'start')), xy(one(s, 'end'))]) for s in items(board, 'gr_line')
               if one(s, 'layer')[1] == 'Edge.Cuts']
    assert sorted(outline) == sorted([[(0, 0), (0, 40)], [(0, 0), (90, 0)],
                                      [(0, 40), (90, 40)], [(90, 0), (90, 40)]])
    assert not any(isinstance(n, list) and n[0].startswith('gr_') and n[0] != 'gr_line'
                   and one(n, 'layer', [None, None])[1] == 'Edge.Cuts' for n in board)
    assert float(one(one(board, 'general'), 'thickness')[1]) == 1.6
    assert not one(one(board, 'setup'), 'stackup')
    bodies = {ref: tuple(v for p in data['dimensional_high_at_fixed_datum_mm'] for v in p[:2])
              for ref, data in envelopes['envelopes'].items()}
    targets = [obj for obj in copper if obj[1].startswith('J3.')
               or obj[1] in ('TP2.1', 'TP4.1', 'TP6.1')]
    assert {obj[1] for obj in targets} >= {f'J3.{i}' for i in range(1, 41)} | {'TP2.1', 'TP4.1', 'TP6.1'}
    sides = {side: inventory(side, copper, holes, courtyards, planes, bodies) for side in (0, 40)}
    trials = []
    for name, angle, error in (('25_aligned', 25, 0), ('25_centered_0.10_split', 25, .05),
                               ('25_0.10_inward', 25, .10), ('45_0.10_inward', 45, .10),
                               ('60_aligned', 60, 0)):
        for t in THICKNESSES:
            for code, stack in STACKS.items():
                result = study(sides, t, stack, angle, error)
                trials.append(dict(name=name, thickness=t, stack=code, included_angle=angle,
                                   max_inward_error=error, **result))
    common = {}
    for name in sorted({trial['name'] for trial in trials}):
        rows = [trial for trial in trials if trial['name'] == name]
        cap = min(trial['depth_interval_copper_and_drill_only'][1] for trial in rows)
        r_min = max(trial['residual_interval_copper_and_drill_only'][0] for trial in rows)
        t_min, t_max = min(THICKNESSES), max(THICKNESSES)
        common[name] = {
            'depth_limit_over_all_sections': cap,
            'residual_interval_if_web_controlled': [r_min, t_min] if r_min <= t_min else None,
            'max_inward_error_for_one_third_web_over_all_sections': uniform_limit(
                lambda e: min(limiting(checks(sides, t_min, stack, t_max/3,
                                              rows[0]['included_angle'], e))[0]
                              for stack in STACKS.values()) >= THRESHOLD, .2),
        }
    nominal_failures = {}
    for side, data in sides.items():
        nominal_failures[side] = {
            layer: {'setback_from_nominal_score': row[0],
                    'required_extra_setback': max(0, FAB_CLEARANCE-row[0]),
                    'exact_witness_xy': row[-1]}
            for layer, row in data['nearest_copper_by_layer'].items()
        }
        assert any(row['required_extra_setback'] > 0 and row['exact_witness_xy'] is not None
                   for row in nominal_failures[side].values())
    drc = json.loads((CHECKPOINT / manifest['drc']).read_text())
    usb = json.loads((CHECKPOINT / manifest['usb']).read_text())
    verification = json.loads((CHECKPOINT / manifest['verification']).read_text())
    assert verification['pcb_sha256'] == usb['layout_sha256'] == digest(source)
    assert len(drc['violations']) == 121
    assert usb['validated_layout_pairs'] == len(manifest['verified_pairs']) == 917
    assert usb['validated_selector_pairs'] == 4
    assert manifest['remaining_minimum_joins'] == usb['remaining_minimum_joins'] == 289
    report = {
        'base_commit': 'a6a0b22623d69bffe02b3505b5f3545f982e446a',
        'reservation_commit': '1647f97cd97c1f2e3d07be638aa77b6280438256',
        'manifest_sha256': digest(MANIFEST), 'board_sha256': digest(source),
        'parent_board_sha256': manifest['parent_sha256'], 'envelopes_sha256': digest(ENVELOPES),
        'edge_cuts': outline, 'project_copper_edge_rule': .25,
        'requested_pad_bounds': targets, 'sides': sides, 'trials': trials,
        'jlcpcb_nominal_minimum_setback': FAB_CLEARANCE, 'jlcpcb_checks': nominal_failures,
        'geometric_common_ranges': common, 'jlcpcb_common_window': None, 'archived_layout_pairs': 917, 'archived_usb_pairs': 4,
        'archived_drc': manifest['drc_counts'], 'closed_joins': 0,
        'remaining_minimum_joins': 289, 'open_nets': manifest['open_nets'],
    }
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
