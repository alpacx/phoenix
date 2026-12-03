"""Find a SHIELD1 path forced east of the fixed C2008 footprint."""
import json
import math
import sys
import pcbnew as pcb

from route_open_join import Grid, build, find_item, island, island_cells, route

board=pcb.LoadBoard(sys.argv[1])
board.BuildConnectivity()
layer={'F':pcb.F_Cu,'B':pcb.B_Cu}[sys.argv[2]]
clearance=float(sys.argv[3])
step=float(sys.argv[4])
east=sys.argv[5]=='east'
window=(68.4,10.8,89.4,29.2)
grid=Grid(board,window,step)
tracks,vias,own=build(board,grid,'CHASSIS',.20,clearance,[layer],.20)
if east:
    # Entire centerline must pass to the east of the C2008 courtyard in this band.
    tracks[layer] |= (grid.Y>=21.25)&(grid.Y<=22.75)&(grid.X<=75.55)
start=island(board,find_item(board,'J2.SHIELD0'))
end=island(board,find_item(board,'J2.SHIELD1'))
sources=island_cells(grid,start,tracks,[layer],.1)
targets=island_cells(grid,end,tracks,[layer],.1)
path,cost=route(tracks,vias,own,grid,sources,targets,1.5,[layer])
result=dict(result='path' if path else 'no_path',
            layer=board.GetLayerName(layer),width=.2,clearance=clearance,grid_mm=step,
            window_mm=window,eastern_crossing_required=east,source_cells=len(sources),target_cells=len(targets))
if path:
    steps=[grid.world(i,j) for _,i,j in path]
    vertices=[steps[0]]
    previous=None
    for a,b in zip(steps,steps[1:]):
        direction=tuple(round((n-m)/step) for m,n in zip(a,b))
        if previous is not None and previous!=direction:
            vertices.append(a)
        previous=direction
    vertices.append(steps[-1])
    result.update(vias=[],segments=[[board.GetLayerName(layer),a,b] for a,b in zip(vertices,vertices[1:])],
                  length_mm=sum(math.dist(a,b) for a,b in zip(vertices,vertices[1:])))
print(json.dumps(result),flush=True)
