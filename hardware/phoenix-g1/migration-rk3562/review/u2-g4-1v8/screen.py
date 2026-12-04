"""Measure reachable G4 launches, real supply connectivity and DDR projections."""
from collections import Counter
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as p

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parents[1]
LAYOUT = MIGRATION / 'experiments/phy-power-parallel'
sys.path.insert(0, str(MIGRATION.parent / 'tools'))
from rebuild_eth_rxd2_local import digest, identifier
from rebuild_eth_rxd2_strap import polygon
from route_batch13_pmic_1v8d import net_plane
import route_open_join
from route_open_join import Grid, build, find_item, island, island_cells, route

NET = '+1V8_SYS'
WINDOW = (24.2, 3.9, 31.1, 7.8)
MOVABLE = ('C2304', 'C2306', 'C2308')
SOURCE_PAD = 'U2.G4'
POWER_PAD = 'U4.59'
FRONT_PAD = 'U2.F1'
SIDES = (p.F_Cu, p.B_Cu)
REFERENCE_PAIRS = ((p.In1_Cu, (p.F_Cu, p.In2_Cu)), (p.In4_Cu, (p.B_Cu, p.In3_Cu)))
RADIUS = .225
DRILL = .20
CLEARANCE = .20
DDR_CLEARANCE = .0762
ANTIPAD_PROBE = .425
ORIGINAL_PAD_CLEARANCE = route_open_join.pad_clearance

def experimental_pad_clearance(pad, default):
    if pad.GetNetname().startswith('LPDDR4_'):
        return DDR_CLEARANCE
    return ORIGINAL_PAD_CLEARANCE(pad, default)

def point(xy):
    return p.VECTOR2I(*(p.FromMM(v) for v in xy))

def outside(grid, margin):
    return ((grid.X < WINDOW[0] + margin - 1e-8) | (grid.X > WINDOW[2] - margin + 1e-8)
            | (grid.Y < WINDOW[1] + margin - 1e-8) | (grid.Y > WINDOW[3] - margin + 1e-8))

def reach(grid, obstacles, starts):
    seen = {(x, y) for _, x, y in starts}
    pending = list(seen)
    for x, y in pending:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            a, b = x + dx, y + dy
            if (a, b) in seen or not (0 <= a < grid.nx and 0 <= b < grid.ny):
                continue
            if obstacles[a, b] or dx and dy and (obstacles[a, y] or obstacles[x, b]):
                continue
            seen.add((a, b))
            pending.append((a, b))
    return seen

def geometry(grid, path, board):
    segments, vias = [], []
    for (layer, x, y), (next_layer, a, b) in zip(path, path[1:]):
        if layer != next_layer:
            vias.append(grid.world(x, y))
            continue
        start, end = grid.world(x, y), grid.world(a, b)
        if segments and segments[-1][0] == layer and segments[-1][2] == start:
            _, origin, joint = segments[-1]
            first = (joint[0] - origin[0], joint[1] - origin[1])
            second = (end[0] - joint[0], end[1] - joint[1])
            if abs(first[0] * second[1] - first[1] * second[0]) < 1e-9:
                segments[-1] = (layer, origin, end)
                continue
        segments.append((layer, start, end))
    return {'segments': [[board.GetLayerName(layer), start, end] for layer, start, end in segments],
            'vias_mm': vias}

def ddr_projections(board):
    box = p.BOX2I(point(WINDOW[:2]), point((WINDOW[2]-WINDOW[0], WINDOW[3]-WINDOW[1])))
    box.Inflate(750000)
    objects = [*board.GetTracks(), *(pad for fp in board.GetFootprints() for pad in fp.Pads())]
    references = []
    for layer, sides in REFERENCE_PAIRS:
        ground = net_plane(board, layer)
        shapes = []
        for obj in objects:
            net = obj.GetNetname()
            if isinstance(obj, p.PCB_VIA) or not box.Intersects(obj.GetBoundingBox()):
                continue
            if not (net.startswith('LPDDR4_') or net == '+1V1_LPDDR4'):
                continue
            for side in sides:
                if not obj.IsOnLayer(side) or (isinstance(obj, p.PAD) and not obj.FlashLayer(side)):
                    continue
                coverage = polygon(obj, side, p.ERROR_INSIDE)
                coverage.BooleanIntersection(ground)
                if coverage.Area():
                    shapes.append((obj, side, coverage))
        references.append((layer, ground, shapes))
    return references

def projected_overlap(board, xy, references, radius=ANTIPAD_PROBE):
    probe = p.PCB_VIA(board)
    probe.SetWidth(p.FromMM(2 * radius))
    probe.SetPosition(point(xy))
    hits = []
    for layer, _, shapes in references:
        disc = polygon(probe, layer, p.ERROR_INSIDE)
        box = disc.BBox()
        for obj, side, coverage in shapes:
            if not coverage.BBox().Intersects(box):
                continue
            common = p.SHAPE_POLY_SET(coverage)
            common.BooleanIntersection(disc)
            if common.Area():
                hits.append({'uuid': identifier(obj), 'net': obj.GetNetname(),
                             'layer': board.GetLayerName(side), 'ref_layer': board.GetLayerName(layer),
                             'area_mm2': common.Area() / 1e12})
    return sorted(hits, key=lambda row: (row['uuid'], row['layer']))

def powered(board):
    start = find_item(board, POWER_PAD)
    group = island(board, start)
    assert start.GetNetname() == NET
    connected = {identifier(t) for t in group}
    assert all(identifier(find_item(board, ref)) in connected
               for ref in (FRONT_PAD, 'C2304.1', 'C2306.1', 'C2308.1'))
    return group

def search(board, step, phase, width, projections, released, use_ddr_pad_rule=False,
           mask_view=None, projection_radius=ANTIPAD_PROBE):
    grid = Grid(board, (WINDOW[0] + phase, WINDOW[1] + phase, *WINDOW[2:]), step)
    route_open_join.pad_clearance = experimental_pad_clearance if use_ddr_pad_rule else ORIGINAL_PAD_CLEARANCE
    track, via, own = build(mask_view if mask_view is not None else board, grid, NET, width, CLEARANCE, SIDES, DDR_CLEARANCE)
    route_open_join.pad_clearance = ORIGINAL_PAD_CLEARANCE
    for side in SIDES:
        track[side] |= outside(grid, width/2)
    via |= outside(grid, RADIUS)
    via |= track[p.F_Cu] | track[p.B_Cu]
    goal = island_cells(grid, powered(board) if not released else island(board, find_item(board, POWER_PAD)),
                        track, SIDES, width/2)
    starts = island_cells(grid, [find_item(board, SOURCE_PAD)], track, (p.F_Cu,), width/2)
    front = reach(grid, track[p.F_Cu], starts)
    rear = reach(grid, track[p.B_Cu], [cell for cell in goal if cell[0] == p.B_Cu])
    front_goal = reach(grid, track[p.F_Cu], [cell for cell in goal if cell[0] == p.F_Cu])
    sites = sorted((x, y) for x, y in front if not via[x, y])
    candidates = []
    for x, y in sites:
        xy = grid.world(x, y)
        hits = projected_overlap(board, xy, projections, projection_radius)
        candidates.append({'site_xy_mm': xy, 'rear_powered_reachable': (x, y) in rear,
                           'projected_ddr_loss_mm2_sum': sum(row['area_mm2'] for row in hits),
                           'projected_ddr_loss': hits})
    best = None
    options = sorted((r for r in candidates if r['rear_powered_reachable']),
                     key=lambda r: (r['projected_ddr_loss_mm2_sum'], r['site_xy_mm']))
    if options:
        mask = np.ones_like(via)
        row = options[0]
        mask[grid.cell(*row['site_xy_mm'])] = False
        path, _ = route(track, mask, own, grid, starts, goal, 2, SIDES)
        assert path
        best = {**row, 'route': geometry(grid, path, board)}
    path, _ = route(track, via, own, grid, starts, goal, 2, SIDES)
    to_mm = lambda cells: [tuple(min(v) for v in zip(*(grid.world(*xy) for xy in cells))),
                           tuple(max(v) for v in zip(*(grid.world(*xy) for xy in cells)))]
    result = {
        'step_mm': step, 'phase_mm': phase, 'width_mm': width,
        'cap_pads_virtually_relocated_outside_window': released,
        'experimental_ddr_pad_rule': use_ddr_pad_rule,
        'front_cells': len(front), 'front_extent_mm': to_mm(front), 'front_powered_contacts': len(front & front_goal),
        'reachable_via_count': len(sites),
        'reachable_vias_with_no_predicted_ddr_loss': sum(not row['projected_ddr_loss'] for row in candidates),
        'via_sites': candidates, 'minimum_projected_ddr_loss_route': best,
        'shortest_route': geometry(grid, path, board) if path else None,
    }
    return result

def main(destination):
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    assert digest(source) == checkpoint['sha256']
    original = p.LoadBoard(str(source))
    original.BuildConnectivity()
    rail = powered(original)
    assert len(island(original, find_item(original, SOURCE_PAD))) == 1
    assert any(identifier(item) == 'ad7f54af-9864-4a45-86fe-c632f47fefa8' for item in rail)
    projections = ddr_projections(original)
    virtual = p.LoadBoard(str(source))
    original_centers = {}
    for i, ref in enumerate(MOVABLE):
        fp = virtual.FindFootprintByReference(ref)
        original_centers[ref] = [p.ToMM(v) for v in fp.GetPosition()]
        # Optimistic relaxation, never serialized or used as a PCB candidate.
        fp.SetPosition(point((75+i, 45)))
    virtual.BuildConnectivity()
    rows = []
    for step, phase in ((.025, 0), (.0125, 0), (.0125, .00625)):
        for width in (.20, .127):
            rows.append(search(original, step, phase, width, projections, False))
            rows.append(search(virtual, step, phase, width, projections, True))
            rows.append(search(original, step, phase, width, projections, False, True))
    report = {
        'sha256': digest(source), 'kicad_version': p.Version(), 'window_mm': WINDOW,
        'supply_witness': POWER_PAD, 'powered_front_pad': FRONT_PAD,
        'powered_island_counts': dict(sorted(Counter(type(obj).__name__ for obj in rail).items())),
        'ordinary_via_diameter_drill_mm': [.45, .20],
        'nominal_projection_radius_mm': ANTIPAD_PROBE,
        'virtual_relocation_footprint_positions_mm_before': original_centers,
        'trials': rows,
    }
    Path(destination).write_text(json.dumps(report, indent=2) + '\n')

if __name__ == '__main__':
    main(sys.argv[1])
