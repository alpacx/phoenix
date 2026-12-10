"""Verify the isolated F3 coupon, its USB variant and its fabrication budget."""
import json
import re
from pathlib import Path
import sys

import pcbnew as p

from verify import REF, load, open_nets, plane, read, signatures
from screen import uid

root = Path(sys.argv[1])
parent = root / 'phy-joint.kicad_pcb'
manifest = read(root / 'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel/layout-c1612-r1503.json')
result = read(root / 'F3/audit.json')
assert result['closed_to_l403'] == {'U2.F3': True, 'U2.U3': False}
assert result['old_open'] == 287 and result['new_open'] == 286
assert result['net_open_reduced'] == {'+1V1_LPDDR4': 1}
assert not result['net_open_increased']
assert result['preserved_drc'] == 121 and not (result['added_drc'] or result['lost_drc'])
assert not result['existing_tracks_losing_reference']
assert len(result['new_barrels']) == 1

usb = read(root / 'F3-usb/drc.json')
f3 = read(root / 'F3/drc.json')
assert signatures(usb) == signatures(f3)
assert open_nets(usb) == open_nets(f3) and len(open_nets(f3)) == 189

old = load(parent)
new = load(root / 'F3/phy-joint.kicad_pcb')
reference = {}
local_pad_losses = {}
for radius in (0, 15000, 25000):
    rows = []
    pad_rows = []
    for layer in sorted(set(REF.values())):
        before, after = plane(old, layer), plane(new, layer)
        if radius:
            for poly in (before, after):
                poly.Inflate(-radius, p.CORNER_STRATEGY_ROUND_ALL_CORNERS, 500)
        before.BooleanSubtract(after)
        for track in old.GetTracks():
            if isinstance(track, p.PCB_VIA) or REF.get(track.GetLayer()) != layer:
                continue
            patch = p.SHAPE_POLY_SET()
            track.TransformShapeToPolygon(patch, track.GetLayer(), 0, 500, p.ERROR_OUTSIDE)
            patch.BooleanIntersection(before)
            if patch.Area() > 1e6:
                rows.append({'uuid': uid(track), 'net': track.GetNetname(),
                             'layer': old.GetLayerName(layer), 'loss_mm2': patch.Area() / 1e12})
        for footprint in old.GetFootprints():
            for pad in footprint.Pads():
                x, y = map(p.ToMM, pad.GetPosition())
                if not (26 < x < 29 and 4 < y < 14):
                    continue
                for outer in (p.F_Cu, p.B_Cu):
                    if REF[outer] != layer or not pad.IsOnLayer(outer):
                        continue
                    patch = p.SHAPE_POLY_SET()
                    pad.TransformShapeToPolygon(patch, outer, 0, 500, p.ERROR_OUTSIDE)
                    patch.BooleanIntersection(before)
                    if patch.Area() > 1e6:
                        pad_rows.append({
                            'pad': f'{footprint.GetReference()}.{pad.GetNumber()}',
                            'uuid': uid(pad), 'net': pad.GetNetname(),
                            'reference_layer': old.GetLayerName(layer),
                            'loss_mm2': patch.Area() / 1e12,
                        })
    local_pad_losses[radius] = sorted(pad_rows, key=lambda row: row['pad'])
    assert not rows, (radius, rows)
    reference[radius] = rows

barrel, = read(root / 'barrels.json')
assert barrel['uuid'] == result['new_barrels'][0]['uuid']


def drill_commands(variant, kind):
    path = root / f'{variant}-drill/phy-joint-{kind}.drl'
    return [line for line in path.read_text().splitlines() if not line.startswith(';')]


assert drill_commands('parent', 'NPTH') == drill_commands('F3', 'NPTH')
parent_pth = drill_commands('parent', 'PTH')
candidate_pth = drill_commands('F3', 'PTH')
x, y = barrel['xy_mm']
hit = f'X{x:g}Y{-y:g}'
index = candidate_pth.index(hit)
tool = next(line for line in reversed(candidate_pth[:index]) if re.fullmatch(r'T\d+', line))
diameter, = [float(line.split('C')[1]) for line in candidate_pth if line.startswith(f'{tool}C')]
assert diameter == result['new_barrels'][0]['drill_mm']
assert candidate_pth[:index] + candidate_pth[index + 1:] == parent_pth

gap = round(barrel['nearest_foreign_pad_gap_mm'] * 1000, 3)
result.update({
    'open_nets': len(open_nets(f3)),
    'usb': {'open': len(usb['unconnected_items']), 'drc_signatures': sum(signatures(usb).values()),
            'prior_pairs': len(manifest['verified_pairs']), 'new_pairs': 1, 'selector_pairs': 4},
    'reference_track_losses_by_erosion_nm': reference,
    'local_pad_reference_losses_by_erosion_nm': local_pad_losses,
    'excellon': {'only_added_pth_hit': hit, 'diameter_mm': diameter, 'npth_unchanged': True},
    'hole_to_foreign_pad': barrel,
    'hole_to_foreign_pad_scenarios_um': {
        'nominal_minimum': 250,
        'nominal_gap': gap,
        'nominal_margin': round(gap - 250, 3),
        'residual_gap_by_radial_budget': {budget: round(gap - budget, 3) for budget in (15, 25, 50)},
        'nominal_annular_ring': 125,
        'annular_ring_at_25': 100,
    },
})
print(json.dumps(result, indent=2))
