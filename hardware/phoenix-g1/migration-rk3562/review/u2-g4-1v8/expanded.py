"""Look for G4 + DDR restoration after opening only the authorized masks."""
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as p

from joint import (F, WITNESS, available_dq3, read_without, smooth)
from replay import apply
from screen import (CLEARANCE, DDR_CLEARANCE, LAYOUT, NET, WINDOW, Grid, build, find_item,
                    geometry, island_cells, outside, point, route)

RAIL_UUID = 'f978a1c4-01c9-4f4c-9c67-69e8a257f7e1'
RAIL_NET = '+1V1_LPDDR4'
RAIL_ORIGIN = (25.775, 6.65)
RAIL_WIDTH = .35

def rail_route(board, step):
    grid = Grid(board, WINDOW, step)
    masks, vias, own = build(board, grid, RAIL_NET, RAIL_WIDTH, CLEARANCE, (F,), DDR_CLEARANCE)
    masks[F] |= outside(grid, RAIL_WIDTH/2)
    a, b = grid.cell(*RAIL_ORIGIN)
    assert grid.world(a, b) == RAIL_ORIGIN
    start = [(F, a, b)] if not masks[F][a, b] else []
    terminal = find_item(board, 'U2.G2')
    end = island_cells(grid, [terminal], masks, (F,), RAIL_WIDTH/2)
    trial, _ = route(masks, np.ones_like(vias), own, grid, start, end, 2, (F,))
    return {'step_mm': step, 'available_start_cells': len(start), 'available_target_cells': len(end),
            'route': geometry(grid, trial, board) if trial else None}

def main(front_report, rail_report, directory):
    directory.mkdir(parents=True, exist_ok=True)
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    old = p.LoadBoard(str(source))
    old.BuildConnectivity()
    WITNESS.FANOUT['DDR_1V1_track'] = RAIL_UUID
    masks = (
        ('DQ3_A_trace', 'DQ3_A_via', 'DQ4_A_trace', 'DQ4_A_via'),
        ('DQ3_A_trace', 'DQ3_A_via', 'DDR_1V1_track'),
        ('DQ3_A_trace', 'DQ3_A_via', 'DQ4_A_trace', 'DQ4_A_via', 'DDR_1V1_track'),
    )
    fixed_guide = json.loads(front_report.read_text())['front_only_profiles'][-1]
    relaxed_guide = json.loads(rail_report.read_text())[-1]
    assert fixed_guide['route'] and relaxed_guide['route']
    profiles = []
    for i, (mask, row) in enumerate(zip(masks, (fixed_guide, relaxed_guide, relaxed_guide))):
        keylist = [WITNESS.FANOUT[name] for name in mask]
        profile = {'mask': keylist, 'front_searches': [], 'restore_rail': [], 'restore_dq3': []}
        profile['front_searches'].append(row)
        if row['route']:
            base = directory / f'masked-{i}.kicad_pcb'
            read_without(source, base, keylist)
            board = p.LoadBoard(str(base))
            trace = smooth(board, row['route'], .127, NET)
            guide_path = directory / f'g4-draft-{i}.kicad_pcb'
            apply(base, guide_path, trace, .127)
            guide = p.LoadBoard(str(guide_path))
            if RAIL_UUID in keylist:
                profile['restore_rail'] = [rail_route(guide, step) for step in (.025, .0125)]
            for clearance in (.20, .0762):
                state = available_dq3(guide, .0125, clearance)
                profile['restore_dq3'].append({'clearance_mm': clearance, **state})
        profiles.append(profile)
    (directory / 'verification.json').write_text(json.dumps({'pcb_sha256': checkpoint['sha256'],
                                                           'profiles': profiles}, indent=2) + '\n')

if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]).resolve())
