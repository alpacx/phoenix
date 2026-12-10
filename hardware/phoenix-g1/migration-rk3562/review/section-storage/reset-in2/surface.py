"""Optimistic B.Cu centreline domains and existing same-net targets near U8001."""
import pcbnew as pcb

import replay as cad

b = cad.load(cad.source)
layer = pcb.B_Cu
pitch = 100000  # radius of the 0.20 mm trace, in nm
pads = [p for f in b.GetFootprints() for p in f.Pads()]
objects = [i for i in [*pads, *b.GetTracks()] if i.IsOnLayer(layer)]
out = {}


def polygon(item, offset, rounding):
    shape = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, layer, offset, 100, rounding)
    return shape


def intersects(a, b):
    overlap = pcb.SHAPE_POLY_SET()
    overlap.BooleanIntersection(a, b)
    return overlap.Area() > 0


for number in ('M6', 'M5', 'C6', 'C2', 'C4', 'N2', 'N5', 'A3', 'A4', 'A5',
               'B2', 'B3', 'B4', 'B5', 'B6', 'H5'):
    pin = 'U8001.' + number
    pad = cad.pad(b, pin)
    x, y = tuple(pad.GetPosition())
    bounds = pcb.BOX2I(pcb.VECTOR2I(x-4000000, y-4000000), pcb.VECTOR2I(8000000, 8000000))
    outer = bounds.GetInflated(550000)
    group = {cad.uid(i) for i in b.GetConnectivity().GetConnectedItems(pad)} | {cad.uid(pad)}
    local = [i for i in objects if outer.Intersects(i.GetBoundingBox())]
    foreign = [i for i in local if i.GetNetCode() != pad.GetNetCode()]
    targets = [i for i in local if i.GetNetCode() == pad.GetNetCode() and cad.uid(i) not in group]
    reach = {}
    e7_stub = '4c50e1f7-d80e-4ced-8277-663f7ee12f3f'
    modes = ('fixed', 'without-E7-stub', 'lands-only') if number == 'C6' else ('fixed', 'lands-only')
    modes = list(modes)
    candidates = {}
    if number in ('C6', 'M5', 'M6'):
        for obj in foreign:
            if isinstance(obj, pcb.PAD) or not obj.GetBoundingBox().GetInflated(2100000).Contains(pad.GetPosition()):
                continue
            if cad.uid(obj) == e7_stub and number == 'C6':
                continue
            key = 'without-' + cad.uid(obj)
            modes.append(key)
            candidates[key] = cad.geometry(b, obj)
    for mode in modes:
        free = pcb.SHAPE_POLY_SET()
        free.NewOutline()
        for v in (bounds.GetOrigin(), pcb.VECTOR2I(bounds.GetRight(), bounds.GetTop()),
                  bounds.GetEnd(), pcb.VECTOR2I(bounds.GetLeft(), bounds.GetBottom())):
            free.Append(v)
        for obj in foreign:
            if mode in candidates and cad.uid(obj) == candidates[mode]['uuid']:
                continue
            if mode == 'without-E7-stub' and cad.uid(obj) == e7_stub:
                continue
            if mode == 'lands-only' and not isinstance(obj, pcb.PAD):
                continue
            slack = 76200 if obj.GetNetname().startswith('LPDDR4_') else 200000
            # Shrink the exclusion by one micrometre to admit nominal tangencies.
            free.BooleanSubtract(polygon(obj, pitch + slack - 1000, pcb.ERROR_INSIDE))
        domains = [free.UnitSet(k) for k in range(free.OutlineCount())]
        contacted = [d for d in domains if intersects(d, polygon(pad, pitch+1000, pcb.ERROR_OUTSIDE))]
        hits = sorted({cad.uid(t) for d in contacted for t in targets
                       if intersects(d, polygon(t, pitch+1000, pcb.ERROR_OUTSIDE))})
        boxes = [d.BBox() for d in contacted]
        reach[mode] = {'domain_boxes_mm': [[cad.xy(g.GetOrigin()), cad.xy(g.GetEnd())] for g in boxes],
                       'other_group_contacts': hits, 'touches_window_edge': any(
                           g.GetLeft() <= bounds.GetLeft() or g.GetRight() >= bounds.GetRight()
                           or g.GetTop() <= bounds.GetTop() or g.GetBottom() >= bounds.GetBottom()
                           for g in boxes)}
    out[pin] = {'source': cad.geometry(b,pad) | {'layer': b.GetLayerName(layer)}, 'extent_mm': 4, 'models': reach, 'single_object_model_omissions': candidates}
cad.write(cad.root / 'surface.json', out)
