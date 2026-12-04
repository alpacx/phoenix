"""Read-only lookahead for a possible future DQ4_A coordination agreement."""
import importlib.util
import json
from pathlib import Path
import sys

import pcbnew as p

from screen import LAYOUT, ddr_projections, identifier, search

spec = importlib.util.spec_from_file_location('front_witness', Path(__file__).with_name('front-witness.py'))
witness = importlib.util.module_from_spec(spec)
spec.loader.exec_module(witness)

def main(destination):
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    board = p.LoadBoard(str(LAYOUT / checkpoint['board']))
    board.BuildConnectivity()
    area = .8067555872125
    radii = (.425, round((area / 3.141592653589793)**.5, 6))
    masked = ('DQ4_A_trace', 'DQ4_A_via')
    view = witness.ObstacleView(board, masked)
    original = ddr_projections(board)
    fixed = [(layer, ground, [(obj, side, poly) for obj, side, poly in shapes
                              if identifier(obj) not in view.excluded_ids])
             for layer, ground, shapes in original]
    details = []
    for radius in radii:
        for phase in (0, .00625):
            row = search(board, .0125, phase, .127, fixed, False, True,
                         mask_view=view, projection_radius=radius)
            details.append({'screen_radius_mm': radius, 'screen': row})
    report = {
        'method': 'old DQ4_A track and via omitted only from masks; fixed pad projections retained',
        'virtually_masked_uuids': [witness.FANOUT[key] for key in masked],
        'nominal_and_measured_plane_loss_equivalent_radii_mm': radii,
        'trials': details,
    }
    Path(destination).write_text(json.dumps(report, indent=2) + '\n')

if __name__ == '__main__':
    main(sys.argv[1])
