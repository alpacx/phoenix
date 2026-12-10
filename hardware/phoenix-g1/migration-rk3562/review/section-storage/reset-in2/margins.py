"""Continuous barrier proof and plane projection on the private, reloaded coupons."""
import pcbnew as pcb

import coupon
import replay as cad


def point_pair(item):
    return [cad.xy(p) for p in (item.GetStart(), item.GetEnd())]


def intersection_x(a, b, y):
    return a[0] + (b[0]-a[0])*(y-a[1])/(b[1]-a[1])


def copper_projection(items):
    area = pcb.SHAPE_POLY_SET()
    for item in items:
        poly = pcb.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(poly, item.GetLayer(), 0, 100, pcb.ERROR_OUTSIDE)
        area.BooleanAdd(poly)
    return area


source = cad.load(cad.source)
b = source
items = {cad.uid(t): t for t in b.GetTracks()}
rail = items[coupon.rail]
pth = items[coupon.rail_via]
assert rail.GetNetname() == pth.GetNetname() == 'EMMC_3V3'
assert rail.GetLayer() == pcb.In2_Cu and pth.IsOnLayer(pcb.In2_Cu)
a, end = point_pair(rail)
assert end == cad.xy(pth.GetPosition()) and a[1] < 5.6 < end[1] < 8.2
y_max = end[1] + pth.GetWidth(pcb.In2_Cu)/2e6 + .100 + .200
x_top = intersection_x(a, end, 5.6)
# The obstacle is continuous from the upper boundary through the rail to the
# lower boundary via the disk around the plated hole. The two PTHs straddle it.
left, right = coupon.launch[0], coupon.routes['north'][-1]
assert y_max > 8.2 and left[0] < intersection_x(a, end, left[1])
assert right[0] > intersection_x(a, end, right[1])
data = {'barrier': {
    'In2_track': cad.geometry(b, rail), 'end_via': cad.geometry(b,pth),
    'crosses_y_5p6_at_x_mm': x_top, 'minimum_centre_y_to_pass_below_via_mm': y_max,
    'minimum_outer_track_y_to_pass_below_via_mm': round(y_max+.1, 6),
    'centreline_shortfall_even_allowing_axis_on_window_edge_mm': round(y_max-8.2, 6),
    'rail_connected_pads': sorted(cad.geometry(b, p)['pad'] for p in
                                     b.GetConnectivity().GetConnectedItems(rail) if isinstance(p,pcb.PAD)),
}, 'ground': {}, 'M6_virtual': {}}
for name in ('north-wide', 'south-wide'):
    b = cad.load(coupon.board_path(name))
    track = [t for t in b.GetTracks() if cad.uid(t) in coupon.path_ids(name)]
    footprint = copper_projection(track)
    footprint.BooleanSubtract(coupon.ground(b, pcb.In1_Cu))
    result = {'unreferenced_In1_mm2': round(footprint.Area()/1e12, 9)}
    for radius in (425000, 430000, 435000):
        outside = footprint.CloneDropTriangulation()
        for pos in (left, right):
            disk = pcb.SHAPE_POLY_SET()
            pcb.SHAPE_CIRCLE(cad.point(*pos),radius).TransformToPolygon(disk, 100, pcb.ERROR_OUTSIDE)
            outside.BooleanSubtract(disk)
        result[f'outside_both_terminal_disks_r{radius//1000}um_mm2'] = round(outside.Area()/1e12, 9)
    data['ground'][name] = result

# Use the saved M6 access vertices, with the initial overlap explicitly extended
# to the centre of M6. Evaluate this projection on the restored reference plane.
b = cad.load(coupon.board_path('rollback'))
screen = cad.read(cad.root / 'cmd-clock-fixed.json')
m6 = next(v for v in screen if v['pin'] == 'U8001.M6')
launch = next(v for v in m6['single_obstacle_candidates'] if v['via_nm'] == [37425000,7200000])
vertices = [tuple(cad.pad(b, 'U8001.M6').GetPosition()), *map(tuple, launch['path_nm'])]
virtual = []
for a, z in zip(vertices,vertices[1:]):
    trace = pcb.PCB_TRACK(b)
    trace.SetStart(pcb.VECTOR2I(*a))
    trace.SetEnd(pcb.VECTOR2I(*z))
    trace.SetLayer(pcb.B_Cu)
    trace.SetWidth(200000)
    virtual.append(trace)
hole = cad.point(*coupon.site)
projection = copper_projection(virtual)
area = projection.Area()
projection.BooleanSubtract(coupon.ground(b, pcb.In4_Cu))
data['M6_virtual'] = {
    'site_mm': coupon.site, 'drill_mm': .200, 'annulus_outer_diameter_mm': .450,
    'actual_drill_added': False, 'launch_B_Cu_vertices_nm': vertices,
    'launch_before_drilling_projected_mm2': round(area/1e12, 9),
    'launch_before_drilling_outside_In4_GND_mm2': round(projection.Area()/1e12, 9),
    'centre_over_existing_ground': {b.GetLayerName(layer): coupon.ground(b,layer).Contains(hole)
                                    for layer in (pcb.In1_Cu, pcb.In4_Cu)},
    'parent_reset_axis_distance_mm': round(coupon.project(coupon.site,*point_pair(items[coupon.removed[0]])),6)
}
cad.write(cad.root / 'margins.json', data)
