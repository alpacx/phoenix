import json
import re
import sys
def parse(src):
    stack=[[]]
    for token in re.finditer(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+',src):
        t=token[0]
        if t=='(':
            stack.append([])
        elif t==')':
            item=stack.pop()
            stack[-1].append(item)
        else:
            stack[-1].append(t.strip('"'))
    assert len(stack)==1 and len(stack[0])==1
    return stack[0][0]
def items(node,key):
    return [x for x in node if isinstance(x,list) and x[0]==key]
def one(node,key,default=None):
    return next(iter(items(node,key)),default)
def xy(node):
    return tuple(map(float,node[1:3]))
def merge(spans):
    merged=[]
    for lo,hi in sorted(spans):
        if merged and lo<=merged[-1][1]+1e-8:
            merged[-1][1]=max(hi,merged[-1][1])
        else:
            merged.append([lo,hi])
    return merged
def edges(points):
    return zip(points,points[1:]+points[:1])
def clip(a,b,low,high):
    if a[1]>b[1]:
        a,b=b,a
    if b[1]<low or a[1]>high:
        return None
    if a[1]==b[1]:
        return sorted([a[0], b[0]])
    def x(y):
        return a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
    return sorted([x(max(a[1],low)),x(min(b[1],high))])

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from math import cos, sin, radians, hypot
import shutil

PROJECT = Path(__file__).resolve().parents[2]
CHECKPOINT = PROJECT / 'experiments/phy-power-parallel'
MANIFEST = CHECKPOINT / 'layout-eth-cfg-ext-lcsc.json'
ENVELOPES = PROJECT / 'review/mech-connector-envelopes/envelopes.json'
LAYERS = ('F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu')
R_MIN, R_MAX, COPPER_MARGIN = .9, 1.1, .3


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


def box_distance(box, a, b, y):
    return hypot(max(a-box[2], box[0]-b, 0), max(box[1]-y, y-box[3], 0))


def point_segment(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length_sq = dx*dx+dy*dy
    t = max(0, min(1, ((p[0]-a[0])*dx +(p[1]-a[1])*dy)/length_sq)) if length_sq else 0
    return hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy)


def plane_distance(points, lo, hi, y):
    # All tool centers are outside the board, so none can be inside a fill.
    return min(min(point_segment((lo, y), a, b), point_segment((hi, y), a, b),
                   hypot(max(lo-a[0], a[0]-hi, 0), a[1]-y),
                   hypot(max(lo-b[0], b[0]-hi, 0), b[1]-y))
               for a, b in edges(points))


def closest(objects, distance):
    return min((distance(obj), obj[:2]) for obj in objects)


def trial(offset, gap, tabs, side, copper, holes, courtyards, planes, bodies):
    tool_y = -offset if side == 0 else 40+offset
    paths = [(0, tabs[0][0]-R_MAX), (tabs[0][1]+R_MAX, tabs[1][0]-R_MAX),
             (tabs[1][1]+R_MAX, 90)]
    assert all(lo < hi for lo, hi in paths)
    distance = lambda obj: min(box_distance(obj[-1], lo, hi, tool_y) for lo, hi in paths)
    plane_min = closest(planes, lambda obj: min(plane_distance(obj[-1], lo, hi, tool_y)
                                               for lo, hi in paths))
    copper_layers = {layer: closest([obj for obj in copper if layer in obj[2]], distance)
                     for layer in LAYERS}
    guide_box = (0, -gap-1, 90, -gap) if side == 0 else (0, 40+gap, 90, 40+gap+1)
    return {
        'offset': offset, 'rail_gap': gap, 'tool_y': tool_y, 'x_centerline_segments': paths,
        'guaranteed_uncut_tab_cores_x': tabs, 'tab_bridge_y': sorted([side, side+(gap if side else -gap)]),
        'minimum_radius_wall_remaining': max(0, offset-R_MIN),
        'rail_clearance': distance(('rail', guide_box))-R_MAX,
        'mounted_envelopes': [(ref, distance((ref, box))-R_MAX) for ref, box in bodies],
        'nearest_courtyard_bound_residual': closest(courtyards, lambda obj: distance(obj)-R_MAX),
        'nearest_hole_bound_residual': closest(holes, lambda obj: distance(obj)-R_MAX),
        'nearest_nonplane_copper_bound_by_layer': copper_layers,
        'nearest_filled_plane_exact': plane_min,
        'copper_margin_lower_bound': min(plane_min[0], *(v[0] for v in copper_layers.values()))-R_MAX,
    }


def main():
    manifest = json.loads(MANIFEST.read_text())
    source = CHECKPOINT / manifest['board']
    parent_manifest = json.loads((CHECKPOINT / manifest['parent_checkpoint']).read_text())
    assert digest(source) == manifest['sha256']
    assert digest(CHECKPOINT / parent_manifest['board']) == manifest['parent_sha256']
    envelopes = json.loads(ENVELOPES.read_text())
    assert envelopes['pcb_sha256'] == manifest['sha256']
    with TemporaryDirectory() as work:
        private = Path(work) / source.name
        shutil.copyfile(source, private)
        board = parse(private.read_text())
        assert digest(private) == manifest['sha256']
    outline = [sorted([xy(one(s, 'start')), xy(one(s, 'end'))]) for s in items(board, 'gr_line')
               if one(s, 'layer')[1] == 'Edge.Cuts']
    assert sorted(outline) == sorted([[(0, 0), (0, 40)], [(0, 0), (90, 0)],
                                      [(0, 40), (90, 40)], [(90, 0), (90, 40)]])
    assert not any(isinstance(n, list) and n[0].startswith('gr_') and n[0] != 'gr_line'
                   and one(n, 'layer', [None, None])[1] == 'Edge.Cuts' for n in board)
    copper, holes, courtyards, planes = collect(board, envelopes)
    bodies = [(ref, tuple(v for p in data['dimensional_high_at_fixed_datum_mm'] for v in p[:2]))
              for ref, data in envelopes['envelopes'].items()]
    report = {
        'manifest_sha256': digest(MANIFEST), 'board_sha256': digest(source),
        'parent_board_sha256': manifest['parent_sha256'], 'envelopes_sha256': digest(ENVELOPES),
        'edge_cuts': outline,
        'minimum_remaining_joins_before_after': [manifest['remaining_minimum_joins']]*2,
        'baseline_verified_layout_pairs': len(manifest['verified_pairs']),
        'project_minimum_copper_edge_clearance': json.loads(source.with_suffix('.kicad_pro').read_text())
            ['board']['design_settings']['rules']['min_copper_edge_clearance'],
        'counts_full_board': dict(zip(('copper_objects_excluding_planes', 'holes', 'courtyards', 'filled_planes'),
                                      map(len, (copper, holes, courtyards, planes)))),
        'sides': {},
    }
    for side in (0, 40):
        sign = 1 if side == 0 else -1
        strict_depth = R_MAX+COPPER_MARGIN-R_MIN-1e-6
        plane_spans = {
            layer: merge(span for a, b in edges(points)
                         if (span := clip(a, b, *sorted([side, side+sign*strict_depth]))) is not None)
            for _, layer, points in planes
        }
        trial_a = ((12, 15), (74, 77)) if side == 0 else ((15, 18), (70, 73))
        trial_b = ((23, 26), (62, 65)) if side == 0 else ((31, 34), (55, 58))
        trial_wide = tuple((lo-1.5, hi+1.5) for lo, hi in trial_b)
        report['sides'][side] = {
            'copper_bounds_in_3mm_strip': [obj for obj in copper if depth(obj[-1], side) <= 3],
            'drill_bounds_in_3mm_strip': [obj for obj in holes if depth(obj[-1], side) <= 3],
            'courtyard_bounds_in_3mm_strip': [obj for obj in courtyards if depth(obj[-1], side) <= 3],
            'requested_pads': [obj for obj in copper if obj[1].startswith('J3.') or
                               obj[1] in ('TP2.1', 'TP4.1', 'TP6.1')],
            'filled_plane_boundary_x_in_strictly_forbidden_strip': plane_spans,
            'union_mandatory_uncut_edge_x': merge(span for spans in plane_spans.values() for span in spans),
            'trials': [trial(offset, gap, tabs, side, copper, holes, courtyards, planes, bodies)
                       for offset, gap, tabs in ((.9, 2.1, trial_a), (.9, 2.4, trial_wide),
                                                 (1, 2.4, trial_b), (1.15, 2.5, trial_b))],
        }
    south = report['sides'][40]
    assert south['union_mandatory_uncut_edge_x'] == [[0.2505, 89.7495]]
    for side in report['sides'].values():
        first, wide, nominal, outside = side['trials']
        assert first['minimum_radius_wall_remaining'] == wide['minimum_radius_wall_remaining'] == 0
        assert first['copper_margin_lower_bound'] < COPPER_MARGIN
        assert wide['copper_margin_lower_bound'] < COPPER_MARGIN
        assert nominal['copper_margin_lower_bound'] < COPPER_MARGIN
        assert outside['copper_margin_lower_bound'] >= COPPER_MARGIN
        assert outside['minimum_radius_wall_remaining'] > 0
        assert outside['rail_clearance'] > 0
        assert min(margin for _, margin in outside['mounted_envelopes']) > 0
        assert outside['nearest_courtyard_bound_residual'][0] > 0
        assert outside['nearest_hole_bound_residual'][0] > 0
    assert digest(source) == manifest['sha256']
    output = Path(sys.argv[1])
    output.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')


if __name__ == '__main__':
    main()
