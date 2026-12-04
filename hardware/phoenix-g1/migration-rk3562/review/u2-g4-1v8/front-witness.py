"""Screen which fixed fanout obstructs a front-only G4 path, without saving a PCB."""
import argparse
import itertools
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as p

from screen import (CLEARANCE, DDR_CLEARANCE, FRONT_PAD, LAYOUT, NET, POWER_PAD,
                    SOURCE_PAD, WINDOW, Grid, build, find_item, geometry, identifier,
                    island, island_cells, outside, reach, route, point,
                    ORIGINAL_PAD_CLEARANCE, experimental_pad_clearance)
import route_open_join

# Only read-only masks are compared. These objects remain fixed on the LCSC PCB.
FANOUT = {
    'DQ3_A_trace': '56e35d49-820f-4fac-b715-5ea77a2bcbc5',
    'DQ3_A_via': '74317f14-1783-411f-a21e-62a1a2da173a',
    'DQ4_A_trace': 'b3cc0c4b-d712-460b-8729-b77915f1f058',
    'DQ4_A_via': 'c326dc36-c790-4cb1-be04-918f5ce42317',
}
PADS = ('U2.F2', 'U2.F3', 'U2.F4', 'U2.G2', 'U2.G3', 'U2.H3', 'U2.H4', FRONT_PAD, SOURCE_PAD)

class ObstacleView:
    def __init__(self, board, omitted):
        self.board = board
        self.excluded_ids = {FANOUT[name] for name in omitted}

    def GetTracks(self):
        return [track for track in self.board.GetTracks() if identifier(track) not in self.excluded_ids]

    def __getattr__(self, key):
        return getattr(self.board, key)

def bridge_clearance(board, view, xy, width, pad_rule):
    probe = p.PCB_TRACK(board)
    probe.SetLayer(p.F_Cu)
    probe.SetStart(point(xy[0]))
    probe.SetEnd(point(xy[1]))
    probe.SetWidth(p.FromMM(width))
    shape = probe.GetEffectiveShape(p.F_Cu)
    window = probe.GetBoundingBox()
    window.Inflate(p.FromMM(.25))
    objects = view.GetTracks() + [pad for fp in board.GetFootprints() for pad in fp.Pads()]
    hits = []
    for obj in objects:
        if obj.GetNetname() == NET or not obj.IsOnLayer(p.F_Cu) or not window.Intersects(obj.GetBoundingBox()):
            continue
        if isinstance(obj, p.PAD) and not obj.FlashLayer(p.F_Cu):
            continue
        required = (pad_rule(obj, CLEARANCE) if isinstance(obj, p.PAD)
                    else DDR_CLEARANCE if obj.GetNetname().startswith('LPDDR4_') else CLEARANCE)
        foreign = obj.GetEffectiveShape(p.F_Cu)
        if not shape.Collide(foreign, p.FromMM(required)):
            continue
        low, high = 0, p.FromMM(required)
        while low < high:
            mid = (low + high) // 2
            if shape.Collide(foreign, mid):
                high = mid
            else:
                low = mid + 1
        hits.append({'uuid': identifier(obj), 'net': obj.GetNetname(),
                     'label': (f'{obj.GetParentFootprint().GetReference()}.{obj.GetNumber()}'
                               if isinstance(obj, p.PAD) else identifier(obj)),
                     'gap_mm': p.ToMM(low), 'required_gap_mm': required})
    return sorted(hits, key=lambda row: row['uuid'])

def screen(board, omitted, use_ddr_pad_rule=False, grid_step=.025):
    view = ObstacleView(board, omitted)
    grid = Grid(board, WINDOW, grid_step)
    width = .127
    layers = (p.F_Cu,)
    pad_rule = experimental_pad_clearance if use_ddr_pad_rule else ORIGINAL_PAD_CLEARANCE
    route_open_join.pad_clearance = pad_rule
    obstacles, vias, own = build(view, grid, NET, width, CLEARANCE, layers, DDR_CLEARANCE)
    route_open_join.pad_clearance = ORIGINAL_PAD_CLEARANCE
    obstacles[p.F_Cu] |= outside(grid, width/2)
    starts = island_cells(grid, [find_item(board, SOURCE_PAD)], obstacles, layers, width/2)
    target_power = island(board, find_item(board, POWER_PAD))
    ends = island_cells(grid, target_power, obstacles, layers, width/2)
    reach_a = reach(grid, obstacles[p.F_Cu], starts)
    reach_b = reach(grid, obstacles[p.F_Cu], ends)
    path, _ = route(obstacles, np.ones_like(vias), own, grid, starts, ends, 2, layers)
    # Closest pair of sampled front-region cells, measured without a connecting assertion.
    end_points = np.array(sorted(reach_b))
    nearest = []
    for xy in sorted(reach_a):
        squared = ((end_points - xy) ** 2).sum(axis=1)
        j = int(squared.argmin())
        nearest.append((int(squared[j]), xy, tuple(map(int, end_points[j]))))
    near = min(nearest)
    xy = [grid.world(*cell) for cell in near[1:]]
    return {
        'experimental_ddr_pad_rule': use_ddr_pad_rule, 'grid_mm': grid_step,
        'virtually_omitted': list(omitted), 'front_cells': len(reach_a),
        'powered_front_cells': len(reach_b), 'nearest_cell_distance_mm': near[0]**.5 * grid.g,
        'nearest_cell_xy_mm': xy,
        'closest_bridge_copper_clearance_violations': bridge_clearance(board, view, xy, width, pad_rule),
        'route': (
            geometry(grid, path, board) if path else None),
    }

def main(destination, profile):
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    board = p.LoadBoard(str(source))
    board.BuildConnectivity()
    dq3_pair = ('DQ3_A_trace', 'DQ3_A_via')
    dq4_pair = ('DQ4_A_trace', 'DQ4_A_via')
    if profile == 'dq3-only':
        result = screen(board, dq3_pair, True, .00625)
        Path(destination).write_text(json.dumps(result, indent=2) + '\n')
        return
    if profile == 'rail':
        FANOUT['DDR_1V1_track'] = 'f978a1c4-01c9-4f4c-9c67-69e8a257f7e1'
        profiles = []
        for mask in (('DDR_1V1_track',), ('DDR_1V1_track', *dq4_pair), ('DDR_1V1_track', *dq3_pair)):
            for step in (.025, .0125, .00625):
                result = screen(board, mask, True, step)
                profiles.append(result)
                if result['route']:
                    break
        Path(destination).write_text(json.dumps(profiles, indent=2) + '\n')
        return
    wanted = {name: find_item(board, ref) for name, ref in FANOUT.items()}
    for ref in PADS:
        wanted[ref] = find_item(board, ref)
    objects = {
        label: {'uuid': identifier(obj), 'net': obj.GetNetname(),
                'position_start_mm': [p.ToMM(v) for v in obj.GetPosition()],
                'end_mm': [p.ToMM(v) for v in obj.GetEnd()] if isinstance(obj, p.PCB_TRACK) else None}
        for label, obj in wanted.items()
    }
    board.BuildConnectivity()
    details = []
    for count in range(len(FANOUT) + 1):
        for subset in itertools.combinations(FANOUT, count):
            details.append(screen(board, subset))
        if any(result['route'] for result in details):
            break
    for subset in (('DQ3_A_trace', 'DQ3_A_via'), tuple(FANOUT)):
        details.append(screen(board, subset, True))
    for step in (.0125, .00625):
        details.append(screen(board, tuple(FANOUT), True, step))
    Path(destination).write_text(json.dumps({'objects': objects, 'front_only_profiles': details}, indent=2) + '\n')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination')
    parser.add_argument('--profile', choices=('combinations', 'dq3-only', 'rail'), default='combinations')
    args = parser.parse_args()
    main(args.destination, args.profile)
