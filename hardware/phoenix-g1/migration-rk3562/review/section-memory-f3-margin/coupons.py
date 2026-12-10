"""Build independent F3 variants on the verified control, with pre-change records."""
import json
from hashlib import sha256
from pathlib import Path
import shutil
import sys

import pcbnew as p

from replay import vector, xy
from screen import uid, RESERVES
from verify import geometry, island, load, pads

ROOT = Path(sys.argv[1])
BASE = ROOT / 'phy-joint.kicad_pcb'
CONTROL = ROOT / 'F3/phy-joint.kicad_pcb'
assert sha256(BASE.read_bytes()).hexdigest() == '4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2'
assert sha256(CONTROL.read_bytes()).hexdigest() == '2376c702da0a756e5c397ba2f0ccbd1a75678740cee61992eadf53dc48379387'
DQS = '4150760d-d9ef-4212-aab7-4af319719a25'
FAN = '76701c5e-d40c-48c8-b71d-3df0d061169c'
F3 = 'a0f4cebf-f0a7-519c-94ad-1bc7c4b268ec'
# F3 PTH, DQS0N PTH/trace endpoint (original termination for fixed control).
CASES = {
    'dogleg': ((27.5362, 5.67155), (27.600, 5.100)),
    'robust-pads': ((27.526, 5.657), (27.600, 5.082)),
    'moved': ((27.531, 5.660), (27.600, 5.085)),
    'fixed': ((27.531, 5.660), (27.600, 5.100)),
    'tangent': ((27.5362, 5.67155), (27.600, 5.100)),
}

def record(board, item):
    rec = dict(uuid=uid(item), net=item.GetNetname(), kind=item.GetClass(),
               layer=board.GetLayerName(item.GetLayer()), xy_mm=xy(item.GetPosition()))
    if isinstance(item, p.PCB_VIA):
        rec.update(diameter_mm=p.ToMM(item.GetWidth(p.F_Cu)), drill_mm=p.ToMM(item.GetDrillValue()))
    elif isinstance(item, p.PCB_TRACK):
        rec.update(end_mm=xy(item.GetEnd()), width_mm=p.ToMM(item.GetWidth()))
    else:
        rec['pad'] = item.GetParentFootprint().GetReference() + '.' + item.GetNumber()
    return rec

def save(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')

def main(name):
    (via_xy, dqs_xy) = CASES[name]
    dest = ROOT / name
    dest.mkdir(exist_ok=True)
    for f in ('phy-joint.kicad_dru', 'phy-joint.kicad_pro', 'fp-lib-table'):
        shutil.copyfile(ROOT / f, dest / f)
    board = load(CONTROL)
    tracks = {uid(t): t for t in board.GetTracks()}
    # Include all affected copper with its radius, also the local plane cutouts.
    box = p.BOX2I(vector([25.45, 4.45]), vector([2.4, 2.25]))
    for x1,y1,x2,y2 in RESERVES.values():
        assert not box.Intersects(p.BOX2I(p.VECTOR2I(x1, y1), p.VECTOR2I(x2 - x1, y2 - y1)))
    old = vector((27.525, 5.675))
    a = vector(via_xy)
    knee = vector((27.2 + ((via_xy[0]-27.2)-(via_xy[1]-5.425))/2,
                   5.425 - ((via_xy[0]-27.2)-(via_xy[1]-5.425))/2))
    if name == 'dogleg':
        knee = vector((27.2 + via_xy[1] - 5.425, via_xy[1]))
    changes = {F3: {'xy': a}}
    if dqs_xy != (27.6,5.1):
        changes[DQS] = {'xy': vector(dqs_xy)}
        changes[FAN] = {'end': vector(dqs_xy)}
    for t in tracks.values():
        if isinstance(t, p.PCB_VIA) or t.GetNetname() != '+1V1_LPDDR4':
            continue
        vals = {}
        for attr, pos in [('start', t.GetStart()), ('end', t.GetEnd())]:
            if pos == old:
                vals[attr] = a
            elif pos == vector((27.2375,5.3875)):
                vals[attr] = knee
            elif pos == vector((27.075,6.125)):
                vals[attr] = vector((via_xy[0] - (6.125 - via_xy[1]), 6.125))
        if vals:
            changes[uid(t)] = vals
    before = sorted((record(board,t) for t in [*tracks.values(),*board.GetPads()]
                     if box.Intersects(t.GetBoundingBox())), key=lambda o:o['uuid'])
    assert set(changes) <= {o['uuid'] for o in before}
    save(dest/'delta.json', dict(control_sha256=sha256(CONTROL.read_bytes()).hexdigest(),
         box_mm=[[25.45,4.45],[27.85,6.7]], before=before,
         updates_mm={k:{attr:xy(v) for attr,v in opts.items()} for k,opts in changes.items()}))
    dqspad = pads(board)['U2.E3']
    assert dqspad.GetNetname() == 'LPDDR4_DQS0N_A' and DQS in island(board, dqspad)
    if FAN in changes:
        tr = tracks[FAN]
        board.Remove(tr)
        board.BuildConnectivity()
        cut = DQS not in island(board, dqspad)
        assert cut
        save(dest / 'cut.json', dict(pad=uid(dqspad), removed=FAN, disconnected_via=DQS))
        board.Add(tr)
    for ident, opts in changes.items():
        t = tracks[ident]
        for attr, pos in opts.items():
            {'xy': t.SetPosition, 'start': t.SetStart, 'end': t.SetEnd}[attr](pos)
    board.BuildConnectivity()
    assert DQS in island(board, dqspad)
    p.ZONE_FILLER(board).Fill(board.Zones())
    p.SaveBoard(str(dest / 'phy-joint.kicad_pcb'), board)

if __name__ == '__main__':
    for name in sys.argv[2:]:
        main(name)
