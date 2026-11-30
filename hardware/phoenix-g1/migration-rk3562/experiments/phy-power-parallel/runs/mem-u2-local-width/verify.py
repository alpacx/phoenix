from collections import Counter
from pathlib import Path
from hashlib import sha256
import json
import re
import sys
import pcbnew as p

root = Path(__file__).resolve().parent if len(sys.argv) < 2 else Path(sys.argv[1]).resolve()
project = root.parent.parent
sys.path.insert(0, str(project.parents[2] / 'tools'))
from drc_regression import signatures
from pcb_preservation import verify_preservation
from pcb_bounds import inflated_box

src = project / 'runs/batch13'
parent_path = src / 'phy-joint.kicad_pcb'
candidate_path = root / parent_path.name
parent_cp = json.loads((project / 'layout-batch13.json').read_text())
def digest(path):
    return sha256(path.read_bytes()).hexdigest()
assert digest(parent_path) == parent_cp['sha256']
for filename in ('phy-joint.kicad_pro', 'phy-joint.kicad_dru', 'fp-lib-table'):
    assert digest(src / filename) == digest(root / filename)
old, current = map(lambda path: p.LoadBoard(str(path)), (parent_path, candidate_path))
old.BuildConnectivity()
current.BuildConnectivity()
uid = lambda obj: obj.m_Uuid.AsString()
tracks = lambda board: {uid(t): t for t in board.GetTracks()}
before, after = tracks(old), tracks(current)
geometry = json.loads((root / 'geometry.json').read_text())
assert set(after) == set(before) | {k for row in geometry.values() for k in row['uuids']}
def segment_records(path):
    return {re.search(r'\(uuid "([^"]+)"\)', m[0])[1]: m[0]
            for m in re.finditer(r'^\t\(segment\b[^\n]*\n.*?^\t\)\n', path.read_text(), re.M | re.S)}
allowed = {k for row in geometry.values() for k in row['uuids']}
def untouched(path):
    text = path.read_text()
    for k, record in segment_records(path).items():
        if k in allowed:
            text = text.replace(record, '', 1)
    return text
assert untouched(parent_path) == untouched(candidate_path), 'Unexpected textual/zone delta'
baseline = json.loads((src / 'drc.json').read_text())
report = json.loads((root / 'drc.json').read_text())
assert signatures(baseline) == signatures(report)
def object_report(violations):
    return sorted(json.dumps(v, sort_keys=True) for v in violations)
open_net = lambda row: re.search(r'\[([^]]+)\]',row['items'][0]['description'])[1]
assert Counter(map(open_net,baseline['unconnected_items'])) == Counter(map(open_net,report['unconnected_items']))
for field in ('violations', 'schematic_parity'):
    assert object_report(baseline.get(field, [])) == object_report(report.get(field, [])), field

net = '+1V1_LPDDR4'
def pads_group(board, key):
    ref, number = key.split('.')
    pad = board.FindFootprintByReference(ref).FindPadByNumber(number)
    return {f'{obj.GetParentFootprint().GetReference()}.{obj.GetNumber()}'
            for obj in board.GetConnectivity().GetConnectedItems(pad)
            if isinstance(obj, p.PAD) and obj.GetNetname() == pad.GetNetname()}
feed = 'L403.2'
fed_group = pads_group(old, feed)
assert pads_group(current, feed) == fed_group
for pad in old.FindFootprintByReference('U2').Pads():
    key = f'U2.{pad.GetNumber()}'
    if pad.GetNetname() == net:
        assert pads_group(old, key) == pads_group(current, key)
def polygon(obj, layer, error):
    result = p.SHAPE_POLY_SET()
    obj.TransformShapeToPolygon(result, layer, 0, 100, error)
    return result
def ground(board, layer):
    result = p.SHAPE_POLY_SET()
    for zone in board.Zones():
        if not zone.GetIsRuleArea() and zone.GetNetname() == 'GND' and zone.HasFilledPolysForLayer(layer):
            result.BooleanAdd(zone.GetFilledPolysList(layer))
    return result
def distance(shape, obstacles):
    lo, hi = 0, 1_000_000
    while hi - lo > 100:
        mid = (hi + lo) // 2
        if any(shape.Collide(other, mid) for other in obstacles):
            hi = mid
        else:
            lo = mid
    return lo / 1e6
refs = {p.F_Cu: p.In1_Cu, p.In2_Cu: p.In1_Cu}
plane = ground(current, p.In1_Cu)
objects = list(current.GetTracks()) + [pad for fp in current.GetFootprints() for pad in fp.Pads()]
roles = {}
for key, row in geometry.items():
    original = before[key]
    pieces = [after[k] for k in row['uuids']]
    layer = original.GetLayer()
    assert original.GetNetname() == net and layer in refs
    assert tuple(original.GetStart()) == tuple(pieces[0].GetStart())
    assert tuple(original.GetEnd()) == tuple(pieces[-1].GetEnd())
    assert all(a.GetEnd() == z.GetStart() for a, z in zip(pieces, pieces[1:]))
    expected = [[list(t.GetStart()), list(t.GetEnd()), t.GetWidth()] for t in pieces]
    assert expected == row['pieces'], (expected, row['pieces'])
    assert all(t.GetLayer() == layer and t.GetNetname() == net and t.GetWidth() >= original.GetWidth()
               for t in pieces)
    merged = p.SHAPE_POLY_SET()
    widened = p.SHAPE_POLY_SET()
    clearance = []
    drill = []
    broadside = []
    for t in pieces:
        poly = polygon(t, layer, p.ERROR_OUTSIDE)
        merged.BooleanAdd(poly)
        bb = t.GetBoundingBox()
        assert (25_200_000 <= bb.GetX() <= bb.GetRight() <= 34_800_000 and
                1_250_000 <= bb.GetY() <= bb.GetBottom() <= 16_250_000)
        if t.GetWidth() == original.GetWidth():
            continue
        widened.BooleanAdd(poly)
        nearby = [o for o in objects if o.GetNetname() != net and inflated_box(t, 1_100_000).Intersects(o.GetBoundingBox())]
        shape = t.GetEffectiveShape(layer)
        clearance.append(distance(shape, [o.GetEffectiveShape(layer) for o in nearby if o.IsOnLayer(layer) and
                                          (not hasattr(o, 'FlashLayer') or o.FlashLayer(layer))]))
        drill.append(distance(shape, [o.GetEffectiveHoleShape() for o in nearby if
                                     isinstance(o, p.PCB_VIA) or isinstance(o, p.PAD) and o.HasHole()]))
        if layer == p.In2_Cu:
            broadside.append(distance(shape, [o.GetEffectiveShape(p.In3_Cu) for o in nearby
                                              if o.IsOnLayer(p.In3_Cu) and o.GetNetname().startswith('LPDDR4_')
                                              and (not hasattr(o, 'FlashLayer') or o.FlashLayer(p.In3_Cu))]))
    lost = polygon(original, layer, p.ERROR_INSIDE)
    lost.BooleanSubtract(merged)
    assert lost.Area() / 1e12 < .0001
    increment = p.SHAPE_POLY_SET(widened)
    increment.BooleanSubtract(polygon(original, layer, p.ERROR_INSIDE))
    increment.BooleanSubtract(plane)
    assert increment.Area() / 1e12 < .00001
    assert min(clearance) >= .202 and min(drill) >= .252 and all(d >= .35 for d in broadside)
    cut = p.LoadBoard(str(candidate_path))
    cut_tracks = tracks(cut)
    for k in row['uuids']:
        cut.Remove(cut_tracks[k])
    cut.BuildConnectivity()
    missing = sorted(fed_group - pads_group(cut, feed))
    assert missing and all(k.startswith('U2.') for k in missing)
    before_squares = original.GetLength() / original.GetWidth()
    after_squares = sum(t.GetLength() / t.GetWidth() for t in pieces)
    thickness = 35 if layer == p.F_Cu else 15.2
    roles[key] = dict(separated_with_cut=missing, layer=row['layer'],
                      before_squares=before_squares, after_squares=after_squares,
                      assumed_copper_um=thickness,
                      before_milliohms_20c=before_squares * 17.24 / thickness,
                      after_milliohms_20c=after_squares * 17.24 / thickness,
                      min_foreign_copper_mm_lower_bound=min(clearance), min_foreign_hole_mm_lower_bound=min(drill),
                      min_opposite_lpddr_copper_mm_lower_bound=min(broadside) if broadside else None,
                      additional_projection_outside_in1_mm2=increment.Area()/1e12,
                      original_copper_lost_mm2=lost.Area()/1e12)
preservation = verify_preservation(old, current, replaced_copper=set(geometry))
for a, z in parent_cp['verified_pairs']:
    assert z in pads_group(current, a), (a, z)
verification = dict(board_sha256=digest(candidate_path), parent_sha256=parent_cp['sha256'],
                    within_u2_mm=[25.2,1.25,34.8,16.25], drc_identical_objects=121,
                    prior_pairs_verified=len(parent_cp['verified_pairs']), open_joins=295, open_nets=192,
                    saved_zones_identical=True, l403_fed_pads=len(fed_group),
                    local_track_sections=roles, preservation=preservation)
(root / 'verification.json').write_text(json.dumps(verification,indent=2) + '\n')
checkpoint = dict(board=str(candidate_path.relative_to(project)), sha256=verification['board_sha256'],
                  drc=str((root/'drc.json').relative_to(project)), verification=str((root/'verification.json').relative_to(project)),
                  geometry=str((root/'geometry.json').relative_to(project)), parent_checkpoint='layout-batch13.json', parent_sha256=parent_cp['sha256'],
                  remaining_minimum_joins=295, parent_remaining_minimum_joins=295, open_nets=192,
                  verified_pairs=parent_cp['verified_pairs'], drc_counts=dict(Counter(v['type'] for v in report['violations'])),
                  usb=str((root/'usb.json').relative_to(project)), closed_joins=[], assembly_ready=False)
(project / 'layout-mem-u2-local-width.json').write_text(json.dumps(checkpoint,indent=2) + '\n')
print(json.dumps(verification,indent=2))
