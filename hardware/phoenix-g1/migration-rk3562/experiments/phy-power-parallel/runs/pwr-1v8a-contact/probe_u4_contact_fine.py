"""Measure and replay the 2.25 micrometer inward contact sensitivity probe."""
import json
from pathlib import Path
import sys
import pcbnew as pcb

source, destination = map(Path, sys.argv[1:])
board = pcb.LoadBoard(str(source))
u4 = board.FindFootprintByReference("U4")
pad = u4.FindPadByNumber("44")
track = next(t for t in board.GetTracks() if t.m_Uuid.AsString().startswith("3cf8e7ce"))
vector = pcb.VECTOR2I
box = pcb.BOX2I(vector(63200000, 7700000), vector(1500000, 1500000))
obstacles = [
    item.GetEffectiveShape(pcb.F_Cu)
    for item in (*board.GetTracks(), *u4.Pads())
    if item.GetNetCode() != track.GetNetCode() and item.IsOnLayer(pcb.F_Cu)
    and item.GetBoundingBox().Intersects(box)
]

def clearance():
    low, high = 0, 300000
    shape = track.GetEffectiveShape(pcb.F_Cu)
    while high - low > 1:
        middle = (low + high) // 2
        if any(shape.Collide(obstacle, middle) for obstacle in obstacles):
            high = middle
        else:
            low = middle
    return low

def erosion():
    areas = {}
    for micrometers in (0, 12, 18, 19, 20, 21):
        shapes = []
        for item in (pad, track):
            shape = pcb.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(shape, pcb.F_Cu, 0, 200, pcb.ERROR_INSIDE)
            if micrometers:
                shape.Deflate(micrometers * 1000, pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, 200)
            shapes.append(shape)
        shapes[0].BooleanIntersection(shapes[1])
        areas[micrometers] = shapes[0].Area() / 1e12
    return areas

def measurements():
    return {"start_nm": list(track.GetStart()), "clearance_nm": clearance(),
            "equal_contour_erosion_um_to_overlap_mm2": erosion()}

before = measurements()
track.SetStart(vector(63839750, 8650000))
after = measurements()
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(destination), board)
print(json.dumps({"contact": before, "probe": after}, indent=2))
