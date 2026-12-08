"""Reconcile KiCad's DXF export against the closed native contour and hole datums."""
import hashlib
import json
from pathlib import Path
import sys

def norm(point):
    return tuple(round(v,5) for v in point)

def main(path):
    data = json.loads((path/'board-evidence.json').read_text())
    dxf = path/'daughter-proposal.dxf'
    doc = dxf.read_text().splitlines()
    tags = [(int(code.strip()), value.strip()) for code, value in zip(doc[::2],doc[1::2])]
    unit = tags.index((9,'$INSUNITS'))
    assert tags[unit+1] == (70,'4')
    active = None
    elements = []
    for code, value in tags:
        if code == 0:
            active = (value,{}) if value in {'LINE','CIRCLE'} else None
            if active:
                elements.append(active)
        elif active:
            active[1][code] = value
    lines, circles = [], []
    for kind, attrs in elements:
        def pt(a,b):
            return norm((float(attrs[a]),-float(attrs[b])))
        if kind == 'LINE':
            lines.append(tuple(sorted((pt(10,20),pt(11,21)))))
        else:
            circles.append((pt(10,20),round(float(attrs[40]),5)))
    loop = data['proposal_edge_xy_mm']
    expected = [tuple(sorted((norm(a),norm(b)))) for a,b in zip(loop,loop[1:]+loop[:1])]
    expected_holes = [(norm(row['xy_mm']),round(row['diameter_mm']/2,5))
                      for row in data['proposal_mount_npth'].values()]
    assert sorted(lines) == sorted(expected), (lines, expected)
    assert sorted(circles) == sorted(expected_holes)
    status = {'dxf_sha256': hashlib.sha256(dxf.read_bytes()).hexdigest(),
              'units': 'mm', 'dxf_y_is_negative_kicad_y': True,
              'external_closed_edges': len(lines), 'mounting_hole_circles': circles,
              'native_outline': data['native_coupon']}
    (path/'verification.json').write_text(json.dumps(status,indent=2)+'\n')

if __name__ == '__main__':
    main(Path(sys.argv[1]))
