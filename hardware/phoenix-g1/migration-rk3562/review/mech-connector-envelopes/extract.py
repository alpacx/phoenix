"""Extract datums from the read-only LCSC board and apply drawing dimensions in mm."""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as p

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parents[1]
LAYOUT = MIGRATION / 'experiments/phy-power-parallel'
REF_DIR = MIGRATION.parent / 'reference'
STACK = MIGRATION / 'experiments/stacked-expansion'
MOLEX_C4 = 'https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/201/201267/2012670005_sd.pdf'
HIROSE_2D = 'https://www.hirose.com/en/product/p/CL0684-4013-7-51/documents?path=/api/v1/products/CL0684-4013-7-51/documents/drawing_2d/content?lang%3DEN'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def mm(vector):
    return [p.ToMM(v) for v in vector]

def outer_polygon(board):
    poly = p.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(poly, False)
    assert poly.OutlineCount() == 1 and not poly.HoleCount(0)
    loop = poly.Outline(0)
    return [mm(loop.CPoint(n)) for n in range(loop.PointCount())]

def envelope(bounds):
    return [[round(value, 6) for value in point] for point in bounds]

def span_center(anchor, dimensions):
    x, y = anchor
    a, b, h = dimensions
    return envelope([[x-a/2, y-b/2, 0], [x+a/2, y+b/2, h]])

def front_x(front, yc, depth, width, height, direction):
    lo, hi = sorted((front, front+direction*depth))
    return envelope([[lo, yc-width/2, 0], [hi, yc+width/2, height]])

def main(output):
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    sha256 = digest(source)
    assert sha256 == checkpoint['sha256']
    board = p.LoadBoard(str(source))
    outline = outer_polygon(board)
    assert set(map(tuple, outline)) == {(0, 0), (90, 0), (90, 40), (0, 40)}
    thickness = p.ToMM(board.GetDesignSettings().GetBoardThickness())
    assert thickness == 1.6
    refs = {fp.GetReference(): fp for fp in board.GetFootprints()}
    drills = []
    anchors = {}
    for ref, footprint in sorted(refs.items()):
        for pad in footprint.Pads():
            if pad.HasHole():
                drills.append({'ref': ref, 'pad': pad.GetNumber(), 'uuid': pad.m_Uuid.AsString(),
                               'center_xy_mm': mm(pad.GetPosition()), 'size_xy_mm': mm(pad.GetDrillSize()),
                               'angle_kicad_deg': pad.GetOrientationDegrees(),
                               'plated': pad.GetAttribute() == p.PAD_ATTRIB_PTH})
        if ref in ('J1', 'J2', 'J3', 'H8101', 'H8102'):
            assert footprint.GetLayer() == p.F_Cu
            anchors[ref] = {
                'xy_mm': mm(footprint.GetPosition()), 'angle_kicad_deg': footprint.GetOrientationDegrees(),
                'uuid': footprint.m_Uuid.AsString(), 'value': footprint.GetValue(),
                'selected_pads': [{'pad': pad.GetNumber(), 'xy_mm': mm(pad.GetPosition())}
                                  for pad in footprint.Pads() if pad.GetNumber() in
                                  ('A1', 'B12', 'P1', 'P9', 'P10', '1', 'MP1', 'MP2', 'MP3', 'MP4')],
            }

    j1, j2, j3 = (anchors[name]['xy_mm'] for name in ('J1', 'J2', 'J3'))
    assert j1 == [7.13, 20.0] and j2 == [76.7, 20.0] and j3 == [67.5, 2.5]
    silk_j2 = [item for item in refs['J2'].GraphicalItems()
               if isinstance(item, p.PCB_SHAPE) and item.GetLayer() == p.F_SilkS]
    fascia = [p.ToMM(item.GetStart().x) for item in silk_j2
              if item.GetStart().x == item.GetEnd().x
              and abs(p.ToMM(item.GetEnd().y - item.GetStart().y)) > 15]
    j2_front = max(fascia)
    assert round(j2_front, 2) == 89.59

    # Body envelope boxes use the mounted seating face, not the model STEP substrate.
    j1_front = -.18
    cases = {
        'J1': {'mpn': 'Molex 2012670005', 'nominal_size_xyz_mm': [8.30, 9.39, 3.71],
               'dimension_tolerance_xyz_mm': [.25, .15, .15],
               'body_nominal_xyzxyzz_mm': front_x(j1_front, j1[1], 8.30, 9.39, 3.71, 1),
               'dimensional_high_at_fixed_datum_mm': front_x(j1_front, j1[1], 8.55, 9.54, 3.86, 1),
               'front_face_x_reference_mm': j1_front, 'through_tabs_depth_nominal_mm': 2.30,
               'through_tabs_depth_drawing_tolerance_mm': .25, 'source': 'Molex C4, sheets 1 and 2'},
        'J2': {'mpn': 'Hanrun HR911130A', 'nominal_size_xyz_mm': [21.30, 16.04, 13.50],
               'dimension_tolerance_xyz_mm': [.25, .25, .25],
               'body_nominal_xyzxyzz_mm': front_x(j2_front, j2[1], 21.30, 16.04, 13.50, -1),
               'dimensional_high_at_fixed_datum_mm': front_x(j2_front, j2[1], 21.55, 16.29, 13.75, -1),
               'front_face_x_reference_mm': j2_front, 'signal_lead_depth_minimum_mm': 3.05,
               'signal_lead_depth_maximum_mm': None, 'source': 'Hanrun rev. A, p. 2'},
        'J3': {'mpn': 'Hirose DF40C-40DP-0.4V(51)', 'nominal_size_xyz_mm': [9.52, 2.97, 1.14],
               'dimension_tolerance_xyz_mm': [.20, .20, .15],
               'body_nominal_xyzxyzz_mm': span_center(j3, [9.52, 2.97, 1.14]),
               'dimensional_high_at_fixed_datum_mm': span_center(j3, [9.72, 3.17, 1.29]),
               'source': 'Hirose catalog, p. 10; official 2D reference link'},
    }
    daughter_z = 3.50
    for model in cases.values():
        nominal = model['body_nominal_xyzxyzz_mm'][1][2]
        upper = model['dimensional_high_at_fixed_datum_mm'][1][2]
        model['body_top_minus_mating_plane_nominal_mm'] = round(nominal - daughter_z, 6)
        model['body_top_minus_mating_plane_dimensional_high_mm'] = round(upper - daughter_z, 6)

    section = {
        'connector_pair': ['DF40C-40DP-0.4V(51)', 'DF40HC(3.5)-40DS-0.4V(51)'],
        'daughter_underside_nominal_z_mm': daughter_z, 'stack_tolerance_mm': None,
        'daughter_outline_available': False,
        'mounting_axes_distance_mm': round((30**2+1**2)**.5, 6),
        'meaning': 'Reference plane only. No daughter footprint, thickness or placement beyond J3 is inferred.',
    }
    source_docs = {
        'molex_2012670005_c4': MOLEX_C4,
        'molex_local_rev_c_sha256': digest(REF_DIR / 'usb-C565324-sales-drawing-mirror.pdf'),
        'hanrun_rev_a_sha256': digest(REF_DIR / 'HR911130A.pdf'),
        'hirose_official_2d': HIROSE_2D,
        'hirose_catalog_sha256': digest(STACK / 'hirose-df40-catalog.pdf'),
    }
    doc = {'pcb_sha256': sha256, 'kicad_version': p.Version(),
           'pcb_outline_xy_mm': outline, 'pcb_z_bottom_top_mm': [-thickness, 0],
           'footprint_drills': drills, 'anchors': anchors, 'envelopes': cases,
           'daughterboard_reference': section, 'sources': source_docs}
    assert digest(source) == sha256
    Path(output).write_text(json.dumps(doc, indent=2) + '\n')

if __name__ == '__main__':
    main(sys.argv[1])
