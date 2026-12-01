"""Classify tested termination pairs by rear-copper components with both footprints released."""
from collections import deque
import json
from pathlib import Path
import sys

import numpy as np
import pcbnew as pcb

from route_open_join import Grid, build, island_cells

board = pcb.LoadBoard(sys.argv[1])
r511 = board.FindFootprintByReference('R511')
r523 = board.FindFootprintByReference('R523')
released = [r511, r523]
for part in released:
    board.Remove(part)
layer = pcb.B_Cu
rail = [item for item in board.GetTracks() if item.m_Uuid.AsString().startswith(
    ('67c1723b','97d91e4a','117d7a59','d232bc24'))]
assert len(rail) == 4
for item in rail:
    board.Remove(item)
spec = json.loads(Path(sys.argv[2]).read_text().splitlines()[0])[0]
bend = tuple(spec['bend_nm'])
for start,end in [((61300000,31284000),bend),(bend,(64849999,33950000))]:
    trace = pcb.PCB_TRACK(board)
    trace.SetLayer(layer)
    trace.SetStart(pcb.VECTOR2I(*start))
    trace.SetEnd(pcb.VECTOR2I(*end))
    trace.SetWidth(1550000)
    trace.SetNetCode(board.GetNetcodeFromNetname('+1V0_PHY'))
    board.Add(trace)
r523.Flip(r523.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
grid = Grid(board, (58.5, 25.8, 69.0, 36.0), .025)
masks, _, _ = build(board, grid, 'PHY_RXDV_CRS', .2, .2, [layer], .2)
masks[layer] |= ((grid.X >= 61.7) & (grid.X <= 64.67)
                 & (grid.Y >= 26.45) & (grid.Y <= 27.83))
blocked = masks[layer]
components = np.zeros_like(blocked, dtype=np.int32)
count = 0
for i in range(grid.nx):
    for j in range(grid.ny):
        if blocked[i,j] or components[i,j]:
            continue
        count += 1
        components[i,j] = count
        queue = deque([(i,j)])
        while queue:
            x,y = queue.popleft()
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                a,b = x+dx,y+dy
                if not (0 <= a < grid.nx and 0 <= b < grid.ny):
                    continue
                if blocked[a,b] or components[a,b] or (dx and dy and (blocked[a,y] or blocked[x,b])):
                    continue
                components[a,b] = count
                queue.append((a,b))

def pose_labels(footprint, pad, pose):
    x,y,angle = pose
    footprint.SetPosition(pcb.VECTOR2I(x,y))
    footprint.SetOrientationDegrees(angle)
    return {int(components[i,j]) for _,i,j in island_cells(grid, [pad], masks, [layer], .1)}

pairs = spec['joint']
left = {tuple(a) for a,b in pairs}
right = {tuple(b) for a,b in pairs}
a_labels = {a: pose_labels(r511, r511.FindPadByNumber('2'), a) for a in sorted(left)}
b_labels = {b: pose_labels(r523, r523.FindPadByNumber('1'), b) for b in sorted(right)}
joined = [[a,b] for a,b in pairs if a_labels[tuple(a)] & b_labels[tuple(b)]]
print(json.dumps(dict(window_mm=[58.5,25.8,69.,36.], grid_mm=.025, components=count, tested=len(pairs),
                      same_component=len(joined), examples=joined[:30]
                      ),default=list),flush=True)
