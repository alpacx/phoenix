"""Measure finished drill hits against the reloaded copper on every layer."""
import json
from pathlib import Path
import re
import sys
import pcbnew as p

from barrels import edge_distance
from coupons import BASE, ROOT, save
from screen import ALL_COPPER, uid
from verify import load

parent = load(BASE)
known = {uid(t) for t in parent.GetTracks()}
out = {}
for name in ('dogleg', 'k3', 'k3-lands', 'k3-shift', 'k3-registered', 'k3-combined', 'k3-cam'):
    board = load(ROOT / name / 'phy-joint.kicad_pcb')
    tracks = list(board.GetTracks())
    objects = tracks + list(board.GetPads())
    drill = (ROOT / (name + '-drill') / 'phy-joint-PTH.drl').read_text()
    hits = [p.VECTOR2I(p.FromMM(float(x)), p.FromMM(-float(y))) for x, y in
            re.findall(r'^X(-?[\d.]+)Y(-?[\d.]+)$', drill, flags=re.M)]
    rows = []
    for via in tracks:
        if uid(via) in known or not isinstance(via, p.PCB_VIA):
            continue
        centre = via.GetPosition()
        point = min(hits, key=lambda pt: (pt - centre).EuclideanNorm())
        assert (point - centre).EuclideanNorm() < 710
        radius = via.GetDrillValue() // 2
        nearby = []
        for obj in objects:
            if uid(obj) == uid(via):
                continue
            box = obj.GetBoundingBox()
            box.Inflate(1050000)
            if box.Contains(point):
                nearby.append(obj)
        holes = []
        for obj in nearby:
            if isinstance(obj, p.PCB_VIA) or isinstance(obj, p.PAD) and obj.HasHole():
                d = edge_distance(obj.GetEffectiveHoleShape(), point)
                if d is not None:
                    holes.append(((d - radius) / 1000, uid(obj)))
        layers = {}
        for layer in ALL_COPPER:
            values = {}
            def take(kind, obj, shape):
                distance = edge_distance(shape, point)
                if distance is not None:
                    values.setdefault(kind, []).append(((distance - radius) / 1000, uid(obj), obj.GetNetname()))
            for obj in nearby:
                if obj.GetNetCode() == via.GetNetCode() or not obj.IsOnLayer(layer):
                    continue
                is_pad = isinstance(obj, p.PAD)
                is_via = isinstance(obj, p.PCB_VIA)
                if (is_pad or is_via) and not obj.FlashLayer(layer):
                    continue
                take('pad' if is_pad else 'via_land' if is_via else 'track', obj, obj.GetEffectiveShape(layer))
            for zone in board.Zones():
                if zone.GetNetCode() != via.GetNetCode() and zone.HasFilledPolysForLayer(layer):
                    take('fill', zone, zone.GetFilledPolysList(layer))
            layers[board.GetLayerName(layer)] = {kind: min(samples) for kind, samples in values.items()}
        rows.append(dict(via=uid(via), nominal_xy_mm=[v/1e6 for v in centre],
                         drill_file_xy_mm=[v/1e6 for v in point], layers=layers,
                         nearest_other_nominal_hole_from_export_hit_um=min(holes) if holes else None,
                         ideal_ring_at_25_um=(via.GetWidth(p.F_Cu)-via.GetDrillValue())/2000-25,
                         exported_ring_at_additional_25_um=round((via.GetWidth(p.F_Cu)-via.GetDrillValue())/2000
                             -(point-centre).EuclideanNorm()/1000-25,6)))
    out[name] = sorted(rows, key=lambda row: row['via'])
save(ROOT / 'barrel-budget.json', out)
