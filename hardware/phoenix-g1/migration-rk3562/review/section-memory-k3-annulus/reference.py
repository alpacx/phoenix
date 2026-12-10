"""Measure reference loss in µm² under whole track footprints, including the rerouted K4."""
import sys
import pcbnew as p
from coupons import ROOT, BASE, save
from verify import REF, load, plane, uid

base = load(BASE)
control = load(ROOT / 'control/phy-joint.kicad_pcb')
parent_ids = {uid(t) for t in base.GetTracks()}
branch, = [uid(t) for t in control.GetTracks() if t.GetNetname()=='GND' and uid(t) not in parent_ids]
k4 = '6aa45a94-8edb-42eb-8dbb-54c0d346876c'
assert k4 in parent_ids
def reference(board, layer, erosion):
    shape = plane(board, layer)
    if erosion:
        shape.Inflate(-erosion, p.CORNER_STRATEGY_ROUND_ALL_CORNERS, 500)
    return shape

for name in sys.argv[2:]:
    board = load(ROOT/name/'phy-joint.kicad_pcb')
    checks = {}
    for baseline, original in [('adopted',base),('isolated_K3',control)]:
        for erosion in (0,25000):
            lost = {}
            for layer in set(REF.values()):
                diff = reference(original,layer,erosion)
                diff.BooleanSubtract(reference(board,layer,erosion))
                lost[layer] = diff
            checks_by_track = []
            tracked = [t for t in control.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetLayer() in REF]
            for t in tracked:
                layer = t.GetLayer()
                patch = p.SHAPE_POLY_SET()
                if lost[REF[layer]].BBox().Intersects(t.GetBoundingBox()):
                    t.TransformShapeToPolygon(patch,layer,0,500,p.ERROR_OUTSIDE)
                    patch.BooleanIntersection(lost[REF[layer]])
                if patch.Area() or uid(t) in (branch,k4):
                    checks_by_track.append(dict(uuid=uid(t),net=t.GetNetname(),at_nm=list(t.GetStart()),
                        end_nm=list(t.GetEnd()),layer=board.GetLayerName(layer),loss_um2=patch.Area()/1e6,
                        preexisting_on_adopted=uid(t) in parent_ids))
            checks[f'{baseline}_{erosion//1000}um'] = dict(track_count=len(tracked),
                original_K4_uuid=k4, restored_J3_K4_uuid=branch,affected_or_K4=sorted(checks_by_track,key=lambda v:v['uuid']),
                worst_any_um2=max(r['loss_um2'] for r in checks_by_track),
                worst_surviving_adopted_um2=max((r['loss_um2'] for r in checks_by_track if r['preexisting_on_adopted']),default=0))
    save(ROOT/name/'reference.json',checks)
