"""Drill quantisation and differential return aperture under radial displacement."""
import math
from collections import Counter
import json
from pathlib import Path
import re
import sys
import pcbnew as p

from coupons import BASE, DQS, F3, ROOT, save
from barrels import edge_distance
from verify import load, pads, plane, uid

def hits(directory):
    def commands(kind):
        rows = (directory / ('phy-joint-' + kind + '.drl')).read_text().splitlines()
        return [s for s in rows if not s.startswith(';')]
    return (commands('PTH'), commands('NPTH'))

prior = load(BASE)
(base_pth, base_npth) = hits(ROOT / 'parent-drill')
out = {}
for name in ('dogleg','moved','robust-pads'):
    board = load(ROOT / name / 'phy-joint.kicad_pcb')
    tracks = {uid(t): t for t in board.GetTracks()}
    parts = pads(board)
    (current, npth) = hits(ROOT / (name + '-drill'))
    assert npth == base_npth
    extra = list((Counter(current) - Counter(base_pth)).elements())
    removed = list((Counter(base_pth) - Counter(current)).elements())
    if name == 'dogleg':
        assert len(extra) == 1 and (not removed)
    else:assert len(extra)==2 and removed==['X27.6Y-5.1']
    unchanged = current.copy()
    for hit in extra:
        unchanged.remove(hit)
    old = base_pth.copy()
    for hit in removed:
        old.remove(hit)
    assert unchanged == old
    apertures = {}
    for ident in (DQS,F3):
        via = tracks[ident]
        centre = via.GetPosition()
        nominal = [x / 1000000.0 for x in centre]
        foreign=[(key,t) for key,t in parts.items() if t.GetNetname()!=via.GetNetname() and
                 t.IsOnLayer(p.F_Cu) and (t.GetPosition()-centre).EuclideanNorm()<1000000]
        if ident==F3 or name!='dogleg':
            h = min(extra, key=lambda hit: math.dist(nominal, [float(hit.split('Y')[0][1:]), -float(hit.split('Y')[1])]))
            (x, y) = re.fullmatch('X([\\d.]+)Y(-[\\d.]+)', h).groups()
            drill = p.VECTOR2I(p.FromMM(float(x)), p.FromMM(-float(y)))
            assert (drill - centre).EuclideanNorm() < 710
            tool = next((t for t in reversed(current[:current.index(h)]) if re.fullmatch('T\\d+', t)))
            assert tool + 'C0.200' in current
        else:drill=centre
        measures = {}
        for tag,point in [('cad',centre),('excellon',drill)]:
            distances = {}
            for pin,t in foreign:
                dist = edge_distance(t.GetEffectiveShape(p.F_Cu), point)
                if dist is not None:
                    distances[pin] = round((dist - 100000) / 1000, 3)
            weak = min(distances, key=distances.get)
            measures[tag]=dict(nearest=weak,nominal_gap_um=distances[weak],residual_at_25_um=round(distances[weak]-25,3))
            if ident==F3:
                g3 = distances['U2.G3']
                annulus = edge_distance(tracks[DQS].GetEffectiveShape(p.F_Cu), point) / 1000 - 100
                measures[tag].update(g3_gap_um=g3,g3_at_25_um=round(g3-25,3),
                                     dqs_annulus_um=round(annulus,3),dqs_annulus_at_25_um=round(annulus-25,3))
        apertures[ident] = measures
    # Translate only the local increment in the removed GND copper. This
    # scenario complements uniform erosion and does not model PCB fabrication.
    ref = plane(prior, p.In1_Cu)
    loss = p.SHAPE_POLY_SET(ref)
    loss.BooleanSubtract(plane(board, p.In1_Cu))
    if name=='dogleg':
        assert loss.OutlineCount() > 0
        centre = tracks[F3].GetPosition()
        directions = {}
        for pin in ('U2.G3','U2.F4'):
            pad = parts[pin]
            v = pad.GetPosition() - centre
            delta = p.VECTOR2I(*(round(n * 25000 / v.EuclideanNorm()) for n in v))
            applied = p.SHAPE_POLY_SET(loss)
            applied.Move(delta)
            applied.BooleanIntersection(ref)
            patch = p.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(patch, p.F_Cu, 0, 500, p.ERROR_OUTSIDE)
            applied.BooleanIntersection(patch)
            directions[pin] = dict(delta_nm=list(delta), lost_pad_reference_mm2=applied.Area() / 1000000000000.0)
    out[name] = dict(added_hits=sorted(extra), removed_hits=removed, npth_identical=True, apertures=apertures)
    if name == 'dogleg':
        out[name]['translated_In1_loss_at_25'] = directions

# Upper bound in the F3/F4/G3/G4 cell, on the standard 1 um metric drill grid.
# These constraints alone already limit the result. Other obstacles can only
# remove samples. Coordinates and diameters are taken from the reloaded board.
board = load(BASE)
pp = pads(board)
xy = lambda t: tuple((v / 1000 for v in t.GetPosition()))
centres = [xy(pp[k]) for k in ('U2.F3', 'U2.F4', 'U2.G3', 'U2.G4')]
assert all((tuple(pp[k].GetSize()) == (300000, 300000) for k in ('U2.F3', 'U2.F4', 'U2.G3', 'U2.G4')))
via = next((t for t in board.GetTracks() if uid(t) == DQS))
assert via.GetWidth(p.F_Cu) == 450000
best = (-math.inf, None)
dqs_xy = xy(via)
for x in range(int(centres[0][0]),int(centres[1][0])+1):
    for y in range(int(centres[0][1]),int(centres[2][1])+1):
        site = (x, y)
        if math.dist(site, centres[0]) < 375 or math.dist(site, dqs_xy) < 575:
            continue
        gap = min((math.dist(site, q) for q in centres[1:])) - 250
        if gap > best[0]:
            best = (gap, site)
out['metric_grid_upper_bound']=dict(gap_um=round(best[0],6),site_um=best[1],residual_at_25_um=round(best[0]-25,6))
save(ROOT / 'precision.json', out)
