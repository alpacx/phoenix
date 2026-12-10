"""Read-only inventory of the TX1 reopening window on the recorded parent."""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb

PARENT_SHA = '4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2'
NETS = {'MUX_TX1_N', 'MUX_TX1_P', 'USB_TX1_N', 'USB_TX1_P'}
TERMINALS = {'U6': {'16', '17'}, 'C601': {'1', '2'}, 'C602': {'1', '2'}}
X_MIN, Y_MIN, X_MAX, Y_MAX = 10.5, 15, 19.5, 19.5


def xy(point):
    return [point.x / 1e6, point.y / 1e6]


def uuid(item):
    return item.m_Uuid.AsString()


def bounds_size(item):
    box = item.GetBoundingBox()
    return xy(box.GetSize())


def intersects(item):
    box = item.GetBoundingBox()
    left, top = xy(box.GetOrigin())
    width, height = xy(box.GetSize())
    return left <= X_MAX and left + width >= X_MIN and top <= Y_MAX and top + height >= Y_MIN


source = Path(sys.argv[1])
digest = hashlib.sha256(source.read_bytes()).hexdigest()
if digest != PARENT_SHA:
    raise SystemExit(f'SHA-256 PCB inatteso: {digest}')
board = pcb.LoadBoard(str(source))

footprints = []
for footprint in board.GetFootprints():
    ref = footprint.GetReference()
    if ref not in TERMINALS:
        continue
    pads = [
        {'pad': pad.GetNumber(), 'uuid': uuid(pad), 'xy_mm': xy(pad.GetPosition()),
         'anchor_size_mm': xy(pad.GetSize()), 'bounds_mm': bounds_size(pad),
         'net': pad.GetNetname()}
        for pad in footprint.Pads()
        if pad.GetNumber() in TERMINALS[ref]
    ]
    footprints.append({
        'ref': ref, 'uuid': uuid(footprint), 'xy_mm': xy(footprint.GetPosition()),
        'layer': board.GetLayerName(footprint.GetLayer()),
        'angle_deg': footprint.GetOrientationDegrees(),
        'pads': sorted(pads, key=lambda pad: pad['pad']),
    })

tracks = []
for item in board.GetTracks():
    if not intersects(item):
        continue
    is_via = isinstance(item, pcb.PCB_VIA)
    row = {
        'uuid': uuid(item), 'net': item.GetNetname(), 'width_mm': (item.GetWidth(item.TopLayer()) if is_via else item.GetWidth()) / 1e6,
        'start_mm': xy(item.GetStart()), 'end_mm': xy(item.GetEnd()),
        'tx1_net': item.GetNetname() in NETS,
    }
    if is_via:
        row.update(drill_mm=item.GetDrillValue() / 1e6,
                   layers=[board.GetLayerName(item.TopLayer()),
                           board.GetLayerName(item.BottomLayer())])
    else:
        row['layer'] = board.GetLayerName(item.GetLayer())
    tracks.append(row)

print(json.dumps({
    'parent_pcb_sha256': digest,
    'window_mm': [X_MIN, Y_MIN, X_MAX, Y_MAX],
    'footprints': sorted(footprints, key=lambda item: item['ref']),
    'copper_bounding_boxes_intersecting_window': sorted(tracks, key=lambda item: item['uuid']),
}, indent=2))
