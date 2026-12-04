"""Read LCSC and historical base apertures, then create the isolated contour coupon."""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parents[1]
EXP = MIGRATION / 'experiments'
LAYOUT = EXP / 'phy-power-parallel'
PROPOSAL = [
    [49,1], [50,0], [86,0], [87,1], [87,9.5], [86,10.5],
    [67.5,10.5], [66.5,11.5], [66.5,21.5], [65.5,22.5], [54,22.5],
    [53,21.5], [53,10], [52.5,9.5], [50,9.5], [49,8.5],
]

def mm(point):
    return [pcb.ToMM(v) for v in point]

def point(xy):
    return pcb.VECTOR2I(*(pcb.FromMM(v) for v in xy))

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def outline(board):
    poly = pcb.SHAPE_POLY_SET()
    valid = board.GetBoardPolygonOutlines(poly, False)
    loops = [[mm(poly.Outline(n).CPoint(i)) for i in range(poly.Outline(n).PointCount())]
             for n in range(poly.OutlineCount())] if valid else []
    return loops, [poly.HoleCount(n) for n in range(poly.OutlineCount())] if valid else []

def board_bbox(loop):
    return [[f(axis) for axis in zip(*loop)] for f in (min, max)]

def native_candidate(destination, holes):
    board = pcb.BOARD()
    board.GetDesignSettings().SetBoardThickness(pcb.FromMM(1.0))
    for a, b in zip(PROPOSAL, PROPOSAL[1:] + PROPOSAL[:1]):
        shape = pcb.PCB_SHAPE(board)
        shape.SetShape(pcb.SHAPE_T_SEGMENT)
        shape.SetLayer(pcb.Edge_Cuts)
        shape.SetStart(point(a))
        shape.SetEnd(point(b))
        shape.SetWidth(pcb.FromMM(.05))
        board.Add(shape)
    for spec in holes.values():
        x, y = spec['xy_mm']
        shape = pcb.PCB_SHAPE(board)
        shape.SetShape(pcb.SHAPE_T_CIRCLE)
        shape.SetLayer(pcb.Edge_Cuts)
        shape.SetStart(point((x,y)))
        shape.SetEnd(point((x+spec['diameter_mm']/2,y)))
        shape.SetWidth(pcb.FromMM(.05))
        board.Add(shape)
    pcb.SaveBoard(str(destination), board)
    loaded = pcb.LoadBoard(str(destination))
    paths, hole_counts = outline(loaded)
    assert len(paths) == 1 and hole_counts == [2]
    assert set(map(tuple, paths[0])) == set(map(tuple, PROPOSAL))
    assert not list(loaded.GetTracks()) and not list(loaded.GetFootprints())
    return {'native_closed_outlines': 1, 'internal_holes': 2, 'bbox_xy_mm': board_bbox(paths[0])}

def main(output):
    output.mkdir(parents=True, exist_ok=True)
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    sha256 = digest(source)
    assert sha256 == checkpoint['sha256']
    board = pcb.LoadBoard(str(source))
    sources = [EXP / 'pmic-buck5/pcb/daughterboard-holes.kicad_pcb',
               *sorted((EXP / 'stacked-expansion').rglob('*.kicad_pcb'))]
    history = []
    for path in sources:
        prior = pcb.LoadBoard(str(path))
        footprints = {fp.GetReference() for fp in prior.GetFootprints()}
        edge, holes = outline(prior)
        history.append({'path': str(path.relative_to(MIGRATION)), 'sha256': digest(path),
                        'closed_outline_boxes_xy_mm': [board_bbox(loop) for loop in edge],
                        'holes_per_outline': holes, 'base_refs_present': sorted(footprints & {'U1','U2','J1','J2','J3'}),
                        'physical_footprints': len(footprints),
                        'n_tracks_and_vias': len(list(prior.GetTracks()))})
    native = {fp.GetReference(): fp for fp in board.GetFootprints()}
    named = {ref: {'xy_mm': mm(native[ref].GetPosition()), 'uuid': native[ref].m_Uuid.AsString(),
                   'value': native[ref].GetValue(), 'rotation_deg': native[ref].GetOrientationDegrees()}
             for ref in ('U1', 'U2', 'J1', 'J2', 'J3', 'H8101', 'H8102')}
    for ref, record in named.items():
        assert native[ref].GetLayer() == pcb.F_Cu
        if ref.startswith('H'):
            pad, = native[ref].Pads()
            assert pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH
            record['diameter_mm'] = mm(pad.GetDrillSize())[0]
    mounts = {k: named[k] for k in ('H8101', 'H8102')}
    front = {}
    for ref, footprint in native.items():
        if footprint.GetLayer() != pcb.F_Cu:
            continue
        courtyard = footprint.GetCourtyard(pcb.F_Cu)
        if courtyard.OutlineCount():
            box = courtyard.BBox()
            kind = 'courtyard'
        else:
            box = footprint.GetBoundingBox(False, False)
            kind = 'footprint_bbox_fallback'
        front[ref] = {'value': footprint.GetValue(), 'bounds_kind': kind,
                      'bbox_xyxy_mm': [pcb.ToMM(v) for v in
                                       (box.GetX(), box.GetY(), box.GetRight(), box.GetBottom())]}
    result = {'source_sha256': sha256, 'kicad_version': pcb.Version(), 'anchors': named,
              'base_outline_xy_mm': outline(board)[0][0], 'base_history': history,
              'front_xy_envelopes': dict(sorted(front.items())), 'proposal_edge_xy_mm': PROPOSAL,
              'proposal_mount_npth': mounts,
              'native_coupon': native_candidate(output/'daughter-proposal.kicad_pcb', mounts)}
    assert digest(source) == sha256
    (output/'board-evidence.json').write_text(json.dumps(result, indent=2)+'\n')

if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve())
