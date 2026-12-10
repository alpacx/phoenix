"""Refill with the K3 ordinary via lands retained and compare to its first coupon."""
import shutil
import sys
import pcbnew as p
from coupons import ROOT, record, save
from replay import vector
from screen import uid
from verify import load

for name in sys.argv[2:]:
    source, variant = name.rsplit('-', 1)
    assert variant in ('lands', 'shift', 'registered')
    dst = ROOT / name
    dst.mkdir(exist_ok=True)
    for name in ('phy-joint.kicad_pro', 'phy-joint.kicad_dru', 'fp-lib-table',
                 'plan.json', 'returns.json', 'stages.json'):
        shutil.copyfile(ROOT/source/name, dst/name)
    board = load(ROOT/source/'phy-joint.kicad_pcb')
    via, = [v for v in board.GetTracks() if uid(v) == '56799394-36fe-58ac-a2b1-992bf9d3c241']
    assert isinstance(via, p.PCB_VIA) and via.GetPosition() == vector([27.45,8.3125])
    box = via.GetBoundingBox()
    box.Inflate(350000)
    objects = sorted([record(board,o) for o in [*board.GetTracks(),*board.GetPads()]
                      if box.Intersects(o.GetBoundingBox())],key=lambda o:o['uuid'])
    prior = via.GetPosition()
    centre = {'lands': prior, 'shift': vector([27.4125,8.35]),
              'registered': vector([27.412,8.35])}[variant]
    updates = {}
    if centre != prior:
        for t in board.GetTracks():
            if isinstance(t,p.PCB_VIA) or t.GetNetname()!='+1V1_LPDDR4':
                continue
            for key,point in [('start',t.GetStart()),('end',t.GetEnd())]:
                if point == prior:
                    updates.setdefault(uid(t),{})[key]=list(centre)
        assert len(updates)==2
    save(dst/'land-delta.json', dict(via=uid(via), before_xy_nm=list(prior), after_xy_nm=list(centre),
         track_updates_nm=updates, objects_before=objects,
         previous_mode=int(via.Padstack().UnconnectedLayerMode()), new_mode=int(p.UNCONNECTED_LAYER_MODE_KEEP_ALL)))
    tracks = {uid(t):t for t in board.GetTracks()}
    for ident, endpoints in updates.items():
        for key, point in endpoints.items():
            (tracks[ident].SetStart if key=='start' else tracks[ident].SetEnd)(p.VECTOR2I(*point))
    via.SetPosition(centre)
    stack = via.Padstack()
    stack.SetUnconnectedLayerMode(p.UNCONNECTED_LAYER_MODE_KEEP_ALL)
    via.SetPadstack(stack)
    board.BuildConnectivity()
    p.ZONE_FILLER(board).Fill(board.Zones())
    p.SaveBoard(str(dst/'phy-joint.kicad_pcb'),board)
