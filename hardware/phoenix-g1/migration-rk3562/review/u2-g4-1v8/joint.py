"""Plan and replay a front-only G4 path with a restored DQ3_A fanout."""
import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import pcbnew as p

from replay import apply, connected, drc, project_copy, records, signatures
from screen import (CLEARANCE, DDR_CLEARANCE, LAYOUT, NET, RADIUS, WINDOW, Grid, build,
                    experimental_pad_clearance, find_item, identifier, island_cells,
                    outside, point, reach)
from rebuild_eth_rxd2_local import digest, open_counts
import route_open_join

SPEC = importlib.util.spec_from_file_location('front_witness', Path(__file__).with_name('front-witness.py'))
WITNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WITNESS)
DQ3 = 'LPDDR4_DQ3_A'
PAD = 'U2.F2'
REMOVED = (WITNESS.FANOUT['DQ3_A_trace'], WITNESS.FANOUT['DQ3_A_via'])
WIDTH = .1
F = p.F_Cu

def read_without(source, target, keys):
    text = source.read_text()
    entries = records(text)
    for key in keys:
        text = text.replace(entries[key], '', 1)
    target.write_text(text)

def shell_clearance(board, obj, shape, trial, net, guard):
    if obj.GetNetname() == net or not trial.Intersects(obj.GetBoundingBox()):
        return True
    flash = obj.IsOnLayer(F) and (not isinstance(obj, p.PAD) or obj.FlashLayer(F))
    if flash and shape.Collide(obj.GetEffectiveShape(F), p.FromMM(guard(obj))):
        return False
    if isinstance(obj, p.PCB_VIA) or isinstance(obj, p.PAD) and obj.HasHole():
        if shape.Collide(obj.GetEffectiveHoleShape(), p.FromMM(.25)):
            return False
    return True

def smooth(board, raw, width, net):
    points = [raw['segments'][0][1], *(segment[2] for segment in raw['segments'])]
    segment = p.PCB_TRACK(board)
    segment.SetLayer(F)
    segment.SetWidth(p.FromMM(width))
    objects = [*board.GetTracks(), *(pad for fp in board.GetFootprints() for pad in fp.Pads())]
    guard = lambda obj: (experimental_pad_clearance(obj, CLEARANCE) if isinstance(obj, p.PAD)
                         else DDR_CLEARANCE if obj.GetNetname().startswith('LPDDR4_') else CLEARANCE)
    def clear(a, b):
        segment.SetStart(point(a))
        segment.SetEnd(point(b))
        limits = segment.GetBoundingBox()
        limits.Inflate(p.FromMM(.25))
        shape = segment.GetEffectiveShape()
        return all(shell_clearance(board, obj, shape, limits, net, guard) for obj in objects)
    kept = [points[0]]
    index = 0
    while index < len(points)-1:
        selected = next((i for i in range(len(points)-1, index, -1) if clear(points[index], points[i])), None)
        if selected is None:
            return raw
        kept.append(points[selected])
        index = selected
    return {'segments': [['F.Cu', a, b] for a, b in zip(kept, kept[1:])], 'vias_mm': []}

def available_dq3(board, step, clearance=CLEARANCE):
    grid = Grid(board, WINDOW, step)
    route_open_join.pad_clearance = experimental_pad_clearance
    obstacles, vias, _ = build(board, grid, DQ3, WIDTH, clearance, (F,), DDR_CLEARANCE)
    route_open_join.pad_clearance = WITNESS.ORIGINAL_PAD_CLEARANCE
    obstacles[F] |= outside(grid, WIDTH/2)
    vias |= outside(grid, RADIUS)
    starts = island_cells(grid, [find_item(board, PAD)], obstacles, (F,), WIDTH/2)
    frontier = reach(grid, obstacles[F], starts)
    sites = sum(not vias[a, b] for a, b in frontier)
    extents = [grid.world(*cell) for cell in frontier]
    via_cells = np.array(sorted(zip(*np.nonzero(~vias))))
    nearest = None
    if len(via_cells):
        choices = []
        for fr in sorted(frontier):
            distances = ((via_cells - fr) ** 2).sum(axis=1)
            i = int(distances.argmin())
            choices.append((int(distances[i]), fr, tuple(map(int, via_cells[i]))))
        best = min(choices)
        nearest = {'distance_mm': best[0]**.5 * step, 'lateral_launch_xy_mm': grid.world(*best[1]),
                   'ordinary_via_xy_mm': grid.world(*best[2])}
    return {'sites': sites, 'front_extent_mm':
                        [[float(f(values)) for values in zip(*extents)] for f in (min,max)],
                        'nearest_ordinary_via_to_reachable_front': nearest}


def main(front_report, directory):
    directory.mkdir(parents=True, exist_ok=True)
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    assert digest(source) == checkpoint['sha256']
    initial = json.loads(front_report.read_text())['route']
    assert initial
    preliminary = directory / 'masked-source.kicad_pcb'
    read_without(source, preliminary, REMOVED)
    guide_board = p.LoadBoard(str(preliminary))
    g4 = smooth(guide_board, initial, .127, NET)
    g4_path = directory / source.name
    apply(preliminary, g4_path, g4, .127)
    project_copy(source, g4_path)
    guide = p.LoadBoard(str(g4_path))
    baseline = json.loads(source.with_name('drc.json').read_text())
    current = drc(g4_path, directory / 'drc.json')
    old, new = signatures(baseline), signatures(current)
    report = {
        'source_sha256': digest(source), 'probe_sha256': digest(g4_path),
        'incomplete_probe_with_dq3_fanout_missing': True, 'g4_geometry': g4,
        'power': connected(guide), 'open_joins': len(current['unconnected_items']),
        'open_drop': dict(open_counts(baseline) - open_counts(current)),
        'added_drc': list((new-old).elements()), 'removed_drc': list((old-new).elements()),
        'dq3_via_screen': {
            'normal_non_ddr_clearance': available_dq3(guide, .0125),
            'all_copper_clearance_0p0762_mm': available_dq3(guide, .0125, DDR_CLEARANCE),
        },
    }
    (directory / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')

if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('front_only_guide', type=Path)
    arg.add_argument('destination', type=lambda path: Path(path).resolve())
    args = arg.parse_args()
    main(args.front_only_guide, args.destination)
