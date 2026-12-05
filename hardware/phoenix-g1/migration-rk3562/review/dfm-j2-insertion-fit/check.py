"""Audit the immutable LCSC checkpoint and evaluate rigid J2 poses in mm."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import tempfile

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parents[1]
LAYOUT = MIGRATION / 'experiments/phy-power-parallel'
MANIFEST_SHA = 'f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe'
DRAWING_SHA = 'b54a098fdd21c20b07ef95727b6872a9f20308cd3804dd975182b6c7e2eb87e6'
DATUM = (76.7, 20.0)

# Drawing p. 2, local footprint axes, centered on the axis between pegs.
# Retain the explicit 0.64 offset on the even row. Mirror at the axis for
# the odd row as drawn. Use the same dimensions for both sides of each peg pair.
DRAWING = {
    **{f'P{2*i+1}': (5.72-2.54*i, 6.89, 'signal') for i in range(5)},
    **{f'P{2*i+2}': (4.44-2.54*i, 4.35, 'signal') for i in range(5)},
    '11': (6.625, -6.90, 'LED'), '12': (4.085, -6.90, 'LED'),
    '13': (-4.085, -6.90, 'LED'), '14': (-6.625, -6.90, 'LED'),
    'SHIELD0': (-7.745, 1.05, 'shield'), 'SHIELD1': (7.745, 1.05, 'shield'),
    'NPTH-y14.290': (-5.715, -2.0, 'peg'), 'NPTH-y25.720': (5.715, -2.0, 'peg'),
}
RECOMMENDED = dict(signal=.89, LED=1.02, shield=1.63, peg=3.25)
# Illustrative maximum cross sections. Bounding circles contain every corner.
ILLUSTRATIVE = dict(signal=math.hypot(.50, .50), LED=math.hypot(.50, .50),
                    shield=math.hypot(1.20, .50), peg=3.00)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def field(block, name):
    return re.search(r'\(' + name + r' ([^()]+)\)', block)[1]


def points(block, name):
    return tuple(map(float, field(block, name).split()))


def inventory(text, saved):
    board_edges = [block for block in re.findall(r'(?ms)^\t\(gr_line\n.*?^\t\)', text)
                   if field(block, 'layer') == '"Edge.Cuts"']
    outline = [points(block, 'start') for block in board_edges]
    assert len(board_edges) == 4 and set(outline) == set(map(tuple, saved['pcb_outline_xy_mm']))
    assert set(outline) == {(0, 0), (90, 0), (0, 40), (90, 40)}
    pattern = r'(?ms)^\t\(footprint "Phoenix_Reviewed:RJ45-TH_HR911130A".*?^\t\)'
    jack, = [item for item in re.findall(pattern, text) if '(property "Reference" "J2"' in item]
    assert points(jack, 'at') == (*DATUM, -90) and field(jack, 'layer') == '"F.Cu"'
    drills = {row['uuid']: row for row in saved['footprint_drills'] if row['ref'] == 'J2'}
    holes = {}
    for match in re.finditer(r'(?ms)^\t\t\(pad "(.*?)" (\S+) (\S+).*?^\t\t\)', jack):
        block = match[0]
        name, kind, shape = match.groups()
        u, v, _ = points(block, 'at')
        xy = (round(DATUM[0]-v, 6), round(DATUM[1]+u, 6))
        assert 68 <= xy[0] <= 90 and 10 <= xy[1] <= 30
        name = name or f'NPTH-y{xy[1]:.3f}'
        uuid = json.loads(field(block, 'uuid'))
        diameter, = points(block, 'drill')
        archived = drills.pop(uuid)
        plated = kind == 'thru_hole'
        assert archived['center_xy_mm'] == list(xy)
        assert archived['size_xy_mm'] == [diameter, diameter]
        assert archived['plated'] == plated
        assert shape in ('circle', 'rect') and kind in ('thru_hole', 'np_thru_hole')
        assert field(block, 'layers') == '"*.Cu" "*.Mask"'
        if plated:
            assert field(block, 'remove_unused_layers') == 'no'
        w, h = points(block, 'size')
        du, dv, group = DRAWING[name]
        holes[name] = dict(uuid=uuid, center=xy, terminal=(-dv, du), group=group,
                           plated=plated, hole=diameter, shape=shape,
                           land=min(w, h) if plated else None,
                           edge_distance=min(xy[0], xy[1], 90-xy[0], 40-xy[1]))
    assert set(holes) == set(DRAWING) and not drills
    return holes


def offsets(holes, pose):
    tx, ty, angle = pose
    cos, sin = math.cos(angle), math.sin(angle)
    return {
        name: math.hypot(DATUM[0]+tx+cos*x-sin*y-hole['center'][0],
                         DATUM[1]+ty+sin*x+cos*y-hole['center'][1])
        for name, hole in holes.items() for x, y in (hole['terminal'],)
    }


def improve(holes, available):
    """Find a witness. Independent upper bounds quantify its optimality gap."""
    def score(pose):
        return min(available[name]-value for name, value in offsets(holes, pose).items())

    pose = (0., 0., 0.)
    for step in (.01, .003, .001, .0003, .0001, .00003, .00001):
        directions = tuple(itertools.product((-1, 0, 1), repeat=3))
        while True:
            candidates = [(pose[0]+x*step, pose[1]+y*step, pose[2]+a*step/10)
                          for x, y, a in directions]
            best = max(candidates, key=score)
            if score(best) <= score(pose)+1e-12:
                break
            pose = best
    return pose


def scenario(holes, envelope, pth_loss, npth_loss, drill_position, terminal_position,
             pth_growth=0., npth_growth=0.):
    finished = {name: hole['hole']-(pth_loss if hole['plated'] else npth_loss)
                for name, hole in holes.items()}
    tolerance = drill_position+terminal_position
    available = {name: (finished[name]-envelope[hole['group']])/2-tolerance
                 for name, hole in holes.items()}
    pose = improve(holes, available)
    displacements = offsets(holes, pose)
    rows = {}
    for name, hole in holes.items():
        displacement = displacements[name]
        diameter = envelope[hole['group']]
        required = diameter+2*(tolerance+displacement)
        growth = pth_growth if hole['plated'] else npth_growth
        loss = pth_loss if hole['plated'] else npth_loss
        land = hole['land']

        def annulus(finished_max):
            if land is None:
                return None
            return (land-finished_max)/2-drill_position

        increased_target = max(hole['hole'], required+loss)
        rows[name] = dict(finished_min=finished[name], terminal_envelope=diameter,
                          nominal_center_offset=displacement,
                          radial_margin=available[name]-displacement,
                          required_finished_min=required,
                          pose_independent_required_finished_min=diameter+2*tolerance,
                          supplier_max_envelope=finished[name]-2*(tolerance+displacement),
                          annulus_at_existing_finished_max_each_face=annulus(hole['hole']+growth),
                          annulus_at_required_finished_min_each_face=annulus(required),
                          annulus_at_increased_target_finished_max_each_face=annulus(increased_target+growth),
                          edge_web_at_increased_target_finished_max=hole['edge_distance']-
                          (increased_target+growth)/2-drill_position)
    limiting = min(rows, key=lambda name: rows[name]['radial_margin'])
    margin = rows[limiting]['radial_margin']
    # Pair-distance contradiction for an admissible adverse realization,
    # even if the assembler may choose a new pose for that individual part.
    pair_bounds = []
    for a, b in itertools.combinations(holes, 2):
        board_span = math.dist(holes[a]['center'], holes[b]['center'])
        terminal_span = math.dist(holes[a]['terminal'], holes[b]['terminal'])
        discrepancy = abs(board_span-terminal_span)+2*tolerance
        room = sum((finished[n]-envelope[holes[n]['group']])/2 for n in (a, b))
        pair_bounds.append((discrepancy-room, a, b))
    deficit, a, b = max(pair_bounds)
    return dict(pose_xy_mm_and_deg=[*pose[:2], math.degrees(pose[2])],
                center_radial_tolerances=[drill_position, terminal_position],
                diametral_losses_pth_npth=[pth_loss, npth_loss],
                diametral_growth_pth_npth=[pth_growth, npth_growth],
                limiting=limiting, minimum_radial_margin=margin,
                best_possible_margin_upper_bound=min(available.values()),
                inscribed_pose_box_xy_mm_and_deg=[max(0., margin)/4]*2+
                [math.degrees(max(0., margin)/40)],
                adverse_pair=[a, b], adverse_pair_span_excess=deficit, holes=rows)


def main():
    manifest = LAYOUT / 'layout-eth-cfg-ext-lcsc.json'
    drawing = MIGRATION.parent / 'reference/HR911130A.pdf'
    assert digest(manifest) == MANIFEST_SHA and digest(drawing) == DRAWING_SHA
    meta = json.loads(manifest.read_text())
    source = LAYOUT / meta['board']
    saved = json.loads((REVIEW.parent / 'mech-connector-envelopes/envelopes.json').read_text())
    assert digest(source) == meta['sha256'] == saved['pcb_sha256']
    with tempfile.TemporaryDirectory(prefix='phoenix-j2-') as tmp:
        private = Path(tmp) / source.name
        shutil.copyfile(source, private)
        holes = inventory(private.read_text(), saved)
        assert digest(private) == digest(source) == meta['sha256']
    assert all(math.hypot(*hole['terminal']) < 10 for hole in holes.values())
    verification = json.loads((LAYOUT / meta['verification']).read_text())
    usb = json.loads((LAYOUT / meta['usb']).read_text())
    drc = json.loads((LAYOUT / meta['drc']).read_text())
    assert verification['pcb_sha256'] == usb['layout_sha256'] == meta['sha256']
    assert len(drc['unconnected_items']) == meta['remaining_minimum_joins'] == 289
    assert len(drc['violations']) == 121 and all(v['type'] == 'via_dangling' for v in drc['violations'])
    assert len(meta['verified_pairs']) == usb['validated_layout_pairs'] == 917
    assert usb['validated_selector_pairs'] == 4
    cases = {
        'drawing_hole_proxy_nominal': scenario(holes, RECOMMENDED, 0, 0, 0, 0),
        'illustrative_tight_process': scenario(holes, ILLUSTRATIVE, .08, .05, .025, .025, .13, .05),
        'illustrative_fabrication_only': scenario(holes, ILLUSTRATIVE, .08, .05, .075, 0, .13, .05),
        'illustrative_drawing_tolerance_stress': scenario(holes, ILLUSTRATIVE, .08, .05, .075, .25, .13, .05),
    }
    assert cases['illustrative_tight_process']['minimum_radial_margin'] > 0
    assert cases['illustrative_fabrication_only']['best_possible_margin_upper_bound'] < 0
    assert cases['illustrative_drawing_tolerance_stress']['adverse_pair_span_excess'] > 0
    result = dict(manifest_sha256=MANIFEST_SHA, board_sha256=meta['sha256'], drawing_sha256=DRAWING_SHA,
                  datum=DATUM, outline=saved['pcb_outline_xy_mm'], holes=holes, scenarios=cases,
                  archived_drc_signatures=121, archived_layout_pairs=917, archived_usb_pairs=4,
                  open_joins_before_after=[289, 289], net_closures=0)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
