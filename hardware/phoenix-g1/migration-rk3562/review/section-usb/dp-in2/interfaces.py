"""Measure the changed stroke against drills and test remaining launches on plotted copper."""

from zipfile import ZipFile
import json

import copper_plot as plot
from audit_u7 import pad
from coupon import key, xy
from route import B, BOX
from run import ROOT, load, write
from verify_tx2 import drill_shapes, hole_gap

board = load(B)
front = plot.parse(B/'gerber/phy-joint-F_Cu.gbr')
inner = plot.parse(B/'gerber/phy-joint-In2_Cu.gbr')
drills = drill_shapes(B)
sites = {(8.97,-19.68), (8.65,-16.05)}
path = [s for s in inner if s.kind=='track' and s.net=='USB_DP']
assert len(path)==8
holes = [hole_gap(s,drills,sites) for s in path]
clearance = min(holes,key=lambda row:row['gap_um'])
assert clearance['gap_um']>=250
def board_xy(vertex):
    return vertex[0],-vertex[1]
gaps = [plot.nearest(inner,'USB_DP',*(board_xy(p) for p in s.vertices),s.radius) for s in path]
probes = {}
for src, dst in [('J1.B6','J1.A6'), ('J1.B7','U9.2'), ('U7.1','C601.2'), ('U7.2','C602.2'),
                 ('U8.1','C603.2'), ('U8.2','C604.2'), ('J1.A11','U8.4'), ('J1.B11','U7.4')]:
    first,last = pad(board,src),pad(board,dst)
    assert first.GetNetname()==last.GetNetname()
    a,b = xy(first.GetPosition()), xy(last.GetPosition())
    probes[src+'–'+dst] = dict(net=first.GetNetname(),pads=[key(first),key(last)],centres_mm=[a,b],
        both_centres_inside=all(BOX[0]<=x<=BOX[2] and BOX[1]<=y<=BOX[3] for x,y in (a,b)),
        front_projection=plot.nearest(front,first.GetNetname(),a,b,.1))
with ZipFile(ROOT/'evidence.zip') as h:
    nets=json.loads(h.read('combined/usb.json'))
    opened=json.loads(h.read('combined/open-counts.json'))
reach={n:[{'pads':[p['pin'] for p in island['pads']], 'window_object_count':len(island['window_objects'])}
          for island in islands] for n,islands in nets.items() if n in opened}
assert len(reach)==23 and sum(opened[n] for n in nets if n in opened)==33
write(ROOT/'interfaces.json',dict(inside_window_by_island=reach,closed_nets=sorted(set(nets)-reach.keys()),front_projections=probes,
      closest_foreign_copper=min(gaps,key=lambda row:row['gap_um']),closest_other_drill=clearance))
