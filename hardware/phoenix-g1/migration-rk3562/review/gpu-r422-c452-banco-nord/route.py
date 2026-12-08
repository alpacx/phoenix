"""Rebuild both front-copper poses from the reserved checkpoint in a private tree."""
import hashlib
import json
from pathlib import Path
import shutil
import re
import sys
import uuid

import pcbnew as p

PARENT_SHA = '8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255'
TRUNK = 'b587ba7d-91f5-4aaa-8ab1-4cd392a63a49'
POSES = {'east': (73.68, 180), 'west': (73.72, 0)}
LAYOUT = Path('hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel')
BASE = 'eth-cfg-ext-lcsc'
WINDOW = (72.7, 4.65, 76.4, 7.25)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def uid(item):
    return item.m_Uuid.AsString()

def xy(pos):
    return p.ToMM(pos.x), p.ToMM(pos.y)

def point(x, y):
    return p.VECTOR2I(p.FromMM(x), p.FromMM(y))

def bounds(box):
    return (*xy(box.GetOrigin()), *xy(box.GetEnd()))

def in_window(box, window):
    a, b, c, d = box
    x, y, X, Y = window
    return x <= a <= c <= X and y <= b <= d <= Y

def polygon(item):
    shape = p.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, p.F_Cu, 0, 500, p.ERROR_OUTSIDE)
    return shape

def record(track, board):
    via = isinstance(track, p.PCB_VIA)
    return {'uuid': uid(track), 'net': track.GetNetname(),
            'layer': 'via' if via else board.GetLayerName(track.GetLayer()),
            'start_mm': xy(track.GetStart()), 'end_mm': xy(track.GetEnd()),
            'width_mm': p.ToMM(track.GetWidth(p.F_Cu) if via else track.GetWidth()),
            'length_mm': p.ToMM(track.GetLength()) if not via else 0,
            **({'drill_mm': p.ToMM(track.GetDrillValue())} if via else {})}

def build(layout, name):
    origin = layout / 'runs' / BASE
    source = origin / 'phy-joint.kicad_pcb'
    assert sha(source) == PARENT_SHA
    board = p.LoadBoard(str(source))
    board.BuildConnectivity()
    connect = board.GetConnectivity()
    res, cap = [board.FindFootprintByReference(ref) for ref in ('R422', 'C452')]
    removed = {}
    track_by_uuid = {uid(t): t for t in board.GetTracks()}
    for number, net, count in [('1', 'VDD_GPU', 13), ('2', 'VDD_GPU_COM', 24)]:
        pads = [f.FindPadByNumber(number) for f in (res, cap)]
        items = list(connect.GetConnectedItems(pads[0]))
        assert {uid(i) for i in items if isinstance(i, p.PAD)} == {uid(i) for i in pads}
        tracks = [track_by_uuid[uid(i)] for i in items if uid(i) in track_by_uuid]
        assert len(tracks) == count and sum(isinstance(i, p.PCB_VIA) for i in tracks) == 2, (net, len(tracks), [i.GetClass() for i in items])
        for item in tracks:
            assert item.GetNetname() == net
            assert in_window(bounds(item.GetBoundingBox()), (74.8, 29.3, 84.8, 32.6))
            assert item.GetLayer() in (p.F_Cu, p.B_Cu, p.In3_Cu)
            removed[uid(item)] = item
    inventory = {key: record(item, board) for key, item in sorted(removed.items())}
    assert not any(z.GetNetname() in ('VDD_GPU', 'VDD_GPU_COM') for z in board.Zones())
    for item in removed.values():
        board.Remove(item)
    x, angle = POSES[name]
    for footprint, y in [(res, 5.19), (cap, 6.37)]:
        assert footprint.GetLayer() == p.F_Cu
        footprint.SetOrientationDegrees(angle)
        footprint.SetPosition(point(x, y))
        footprint.BuildCourtyardCaches()
        assert in_window(bounds(footprint.GetCourtyard(p.F_Cu).BBox()), WINDOW)

    added = {}
    generated_ids = {}
    def join(label, start, end, net, width):
        track = p.PCB_TRACK(board)
        stable = str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix/GPU-R422-C452-BANCO-NORD/{name}/{label}'))
        track.SetLayer(p.F_Cu)
        track.SetStart(start)
        track.SetEnd(end)
        track.SetWidth(p.FromMM(width))
        track.SetNetCode(net)
        assert in_window(bounds(polygon(track).BBox()), WINDOW)
        board.Add(track)
        added[label] = record(track, board)
        generated_ids[uid(track)] = stable
        added[label]['uuid'] = stable

    for number in ('1', '2'):
        a, b = [f.FindPadByNumber(number) for f in (res, cap)]
        join('pair-' + number, a.GetPosition(), b.GetPosition(), a.GetNetCode(), 0.25)

    trunk, = [t for t in board.GetTracks() if uid(t) == TRUNK]
    pad = cap.FindPadByNumber('1')
    px, _ = xy(pad.GetPosition())
    assert xy(trunk.GetStart())[0] < px < xy(trunk.GetEnd())[0]
    assert xy(trunk.GetStart())[1] == xy(trunk.GetEnd())[1] == 6.65
    join('bank', pad.GetPosition(), point(px, 6.65), pad.GetNetCode(), 0.50)

    out = layout / 'runs' / ('gpu-nord-' + name)
    out.mkdir()
    for filename in ['phy-joint.kicad_pro', 'phy-joint.kicad_dru', 'fp-lib-table']:
        shutil.copyfile(origin / filename, out / filename)
    serialized = out / source.name
    assert p.SaveBoard(str(serialized), board)
    written = serialized.read_text()
    original = source.read_text()
    emitted = records(written)
    moved = {uid(res), uid(cap)}
    def replace(match):
        key = record_id(match.group())
        if key in removed:
            return ''
        return emitted[key] if key in moved else match.group()
    result = RECORD.sub(replace, original)
    tracks = ''.join(emitted[key].replace(key, stable) for key, stable in generated_ids.items())
    last = result.rindex(')')
    serialized.write_text(result[:last] + tracks + result[last:])
    (out / 'delta.json').write_text(json.dumps({'removed': inventory, 'added': added}, indent=2) + '\n')

RECORD = re.compile(r'^\t\((?:footprint|segment|arc|via)\b[^\n]*\n.*?^\t\)\n', re.M | re.S)

def record_id(text):
    return re.search(r'^\t\t\(uuid "([^"]+)"\)', text, re.M)[1]

def records(text):
    return {record_id(m.group()): m.group() for m in RECORD.finditer(text)}

if __name__ == '__main__':
    layout = Path(sys.argv[1]) / LAYOUT
    build(layout, sys.argv[2])
