"""Screen bounded surface routes from U2.T4/U2.U1 to the powered rear island."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as p

HERE = Path(__file__).resolve().parent
MIGRATION = HERE.parents[1]
LAYOUT = MIGRATION / 'experiments/phy-power-parallel'
sys.path.insert(0, str(MIGRATION.parent / 'tools'))

from rebuild_eth_rxd2_local import identifier
from route_batch13_pmic_1v8d import net_plane
from route_open_join import Grid, build, find_item, island, island_cells, route

screen_source = LAYOUT / 'runs/mem-u2-local-width/screen-power-front.py'
spec = importlib.util.spec_from_file_location('mem_front_reach', screen_source)
memory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(memory)

WINDOW = (25.10, 10.80, 28.40, 13.20)
NET = '+1V8_SYS'
TARGETS = ('U2.T4', 'U2.U1')
RAIL = '6b993be1-70fb-4fe8-acea-bb8c3071043a'
OTHER_RAIL = '70483ef5-0f58-4c31-9330-b378314ff209'
SIDES = (p.F_Cu, p.B_Cu)
REFERENCE_PLANES = (p.In1_Cu, p.In4_Cu)
VIA_RADIUS = 0.225
DEFAULT_CLEARANCE = 0.2
VIA_DRILL_MM = 0.2
REFERENCE_GUARD = VIA_RADIUS + DEFAULT_CLEARANCE

def outside(grid, margin):
    return ((grid.X < WINDOW[0] + margin - 1e-8) | (grid.X > WINDOW[2] - margin + 1e-8)
            | (grid.Y < WINDOW[1] + margin - 1e-8) | (grid.Y > WINDOW[3] - margin + 1e-8))

def dry_geometry(grid, trail, board):
    segments = []
    vias = []
    for (layer, x, y), (next_layer, a, b) in zip(trail, trail[1:]):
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

def projected_loss(board, planes, xy):
    probe = p.PCB_VIA(board)
    probe.SetWidth(p.FromMM(2 * REFERENCE_GUARD))
    probe.SetPosition(p.VECTOR2I(*(p.FromMM(v) for v in xy)))
    losses = []
    for layer, plane in zip(REFERENCE_PLANES, planes):
        disc = p.SHAPE_POLY_SET()
        probe.TransformShapeToPolygon(disc, layer, 0, 200, p.ERROR_INSIDE)
        disc.BooleanIntersection(plane)
        losses.append(disc.Area() / 1e12)
    return losses

def bridge_witness(board, distance, barrel, frontier, width):
    bridge = p.PCB_TRACK(board)
    bridge.SetLayer(p.F_Cu)
    bridge.SetStart(p.VECTOR2I(*(p.FromMM(v) for v in frontier)))
    bridge.SetEnd(p.VECTOR2I(*(p.FromMM(v) for v in barrel)))
    bridge.SetWidth(p.FromMM(width))
    shape = bridge.GetEffectiveShape()
    hits = []
    objects = list(board.GetTracks())
    objects.extend(pad for footprint in board.GetFootprints() for pad in footprint.Pads())
    for item in objects:
        if item.GetNetname() == NET or not item.IsOnLayer(p.F_Cu):
            continue
        if isinstance(item, p.PAD) and not item.FlashLayer(p.F_Cu):
            continue
        if shape.Collide(item.GetEffectiveShape(p.F_Cu), 0):
            hits.append({'uuid': identifier(item), 'kind': type(item).__name__, 'net': item.GetNetname()})
    return {'width_mm': width, 'distance_mm': distance, 'frontier_mm': frontier,
            'via_site_mm': barrel, 'copper_intersections': sorted(hits, key=lambda hit: hit['uuid'])}

def screen(checkpoint):
    source = LAYOUT / checkpoint['board']
    sha256 = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha256 == checkpoint['sha256']
    board = p.LoadBoard(str(source))
    board.BuildConnectivity()
    rail = island(board, find_item(board, RAIL))
    assert OTHER_RAIL in {identifier(item) for item in rail}
    planes = [net_plane(board, layer) for layer in REFERENCE_PLANES]
    targets = {ref: island(board, find_item(board, ref)) for ref in TARGETS}
    assert all(len(items) == 1 for items in targets.values())
    results = []
    for step, phase in ((.025, 0), (.0125, 0), (.0125, .00625)):
        grid = Grid(board, (WINDOW[0] + phase, WINDOW[1] + phase, *WINDOW[2:]), step)
        for width in (.25, .20, .127):
            track, via, own = build(board, grid, NET, width, DEFAULT_CLEARANCE, SIDES, .0762)
            for layer in SIDES:
                track[layer] |= outside(grid, width / 2)
            via |= outside(grid, VIA_RADIUS)
            via |= track[p.F_Cu] | track[p.B_Cu]
            native_sites = [tuple(map(int, cell)) for cell in zip(*np.nonzero(~via))]
            safe = via.copy()
            for a, b in native_sites:
                point = p.VECTOR2I(*(p.FromMM(v) for v in grid.world(a, b)))
                if any(plane.Collide(point, p.FromMM(REFERENCE_GUARD) - 1) for plane in planes):
                    safe[a, b] = True
            rail_cells = island_cells(grid, rail, track, SIDES, width / 2)
            row = {
                'step_mm': step, 'phase_mm': phase, 'width_mm': width,
                'ordinary_via_sites': len(native_sites), 'plane_clear_via_sites': int((~safe).sum()),
                'rail_cells_by_layer': {board.GetLayerName(layer): sum(c[0] == layer for c in rail_cells)
                                        for layer in SIDES}, 'targets': {},
            }
            front_by_target = {}
            for ref, target in targets.items():
                starts = island_cells(grid, target, track, (p.F_Cu,), width / 2)
                reachable = memory.reachable(grid, track[p.F_Cu], starts)
                front_by_target[ref] = reachable
                surface = set(rail_cells) & {(p.F_Cu, x, y) for x, y in reachable}
                open_vias = [grid.world(x, y) for x, y in native_sites if (x, y) in reachable]
                surface_path, _ = route(track, np.ones_like(via), own, grid, starts, rail_cells, 2, SIDES)
                ordinary, _ = route(track, via, own, grid, starts, rail_cells, 2, SIDES)
                guarded, _ = route(track, safe, own, grid, starts, rail_cells, 2, SIDES)
                if reachable and native_sites:
                    nearest = min(
                        (float(np.hypot(*(np.subtract(grid.world(a, b), grid.world(x, y))))),
                         grid.world(a, b), grid.world(x, y))
                        for a, b in native_sites for x, y in reachable
                    )
                else:
                    nearest = None
                best = None
                if ref == 'U2.T4' and width == .127:
                    ordered = sorted((sum(scores), tuple(site), scores) for site in open_vias
                                     for scores in [projected_loss(board, planes, site)])
                    for _, xy, scores in ordered:
                        only_site = np.ones_like(via)
                        only_site[grid.cell(*xy)] = False
                        candidate, _ = route(track, only_site, own, grid, starts, rail_cells, 2, SIDES)
                        if candidate:
                            best = {'via_xy_mm': xy, 'projected_plane_overlap_mm2': scores,
                                    'path': dry_geometry(grid, candidate, board)}
                            break
                row['targets'][ref] = {
                    'start_cells': len(starts), 'front_reachable_cells': len(reachable),
                    'front_rail_contacts': len(surface), 'ordinary_via_sites_reachable': len(open_vias),
                    'plane_clear_via_sites_reachable': sum(not safe[x, y] for x, y in reachable),
                    'nearest_ordinary_site_to_front_reach_mm': nearest,
                    'minimum_projected_overlap_route': best,
                    'surface_path': dry_geometry(grid, surface_path, board) if surface_path else None,
                    'ordinary_path': dry_geometry(grid, ordinary, board) if ordinary else None,
                    'plane_clear_path': dry_geometry(grid, guarded, board) if guarded else None,
                }
            row['target_front_reaches_intersect_cells'] = len(set.intersection(*front_by_target.values()))
            results.append(row)
    closest = min(row['targets']['U2.U1']['nearest_ordinary_site_to_front_reach_mm']
                  for row in results if row['width_mm'] == .127)
    witness = bridge_witness(board, *closest, .127)
    return {'sha256': sha256, 'kicad_version': p.Version(), 'window_mm': WINDOW,
            'widths_mm': [.25, .20, .127], 'via_diameter_mm': 2 * VIA_RADIUS,
            'via_drill_mm': VIA_DRILL_MM, 'reference_plane_exclusion_radius_mm': REFERENCE_GUARD,
            'rail_uuid': RAIL, 'rail_other_witness_uuid': OTHER_RAIL,
            'closest_u1_bridge_witness': witness, 'trials': results}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    parent = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    args.output.write_text(json.dumps(screen(parent), indent=2) + '\n')
