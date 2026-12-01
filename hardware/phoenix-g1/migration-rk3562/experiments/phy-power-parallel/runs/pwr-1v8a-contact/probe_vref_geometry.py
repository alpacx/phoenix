"""Replay rejected VREF layouts without changing the source PCB."""
from pathlib import Path
import sys
import pcbnew as p

source, output = map(Path, sys.argv[2:])
case = sys.argv[1]
board = p.LoadBoard(str(source))

def point(xy):
    return p.VECTOR2I(*(round(n * 1e6) for n in xy))

def route(net, width, coords, layer=p.F_Cu):
    for a, z in zip(coords, coords[1:]):
        track = p.PCB_TRACK(board)
        track.SetStart(point(a))
        track.SetEnd(point(z))
        track.SetWidth(round(width * 1e6))
        track.SetLayer(layer)
        track.SetNetCode(board.GetNetcodeFromNetname(net))
        board.Add(track)

def move(ref, xy, angle=None):
    f = board.FindFootprintByReference(ref)
    f.SetPosition(point(xy))
    if angle is not None:
        f.SetOrientationDegrees(angle)

remove = {'daab658b','eb5f23b3','ffe27362','390d7407','d9b002d0','2db43995',
          '60fd3415','42613239','032c214e','3978b4e7','f248ad10','550524c4'}
removed = [t for t in board.GetTracks() if t.m_Uuid.AsString()[:8] in remove]
assert len(removed) == len(remove)
for t in removed:
    board.Remove(t)

if case == "front-shift":
    move("C413", (65.77, 7.00), 90)
    move("C424", (68.10, 6.76))
    route("+3V3_SYS", .127, [(63.41, 8.30), (63.76, 8.289), (63.89, 8.29)])
    route("+3V3_SYS", .20, [(63.89, 8.29), (64.23, 8.29)])
    route("+3V3_SYS", .50, [(64.23, 8.29), (65.05, 8.15)])
    route("+3V3_SYS", .44, [(65.05, 8.15), (66.10, 8.15), (66.10, 8.10)])
    route("+3V3_SYS", .66, [(66.10, 8.10), (66.40, 7.80), (67.15, 6.76)])
    route("PMIC_VREF", .20, [(63.86, 7.93), (64.13, 7.80), (64.55, 7.62), (65.28, 7.48), (65.77, 7.48)])
    route("GND", .20, [(65.77, 6.52), (65.77, 5.72), (65.30, 5.25)])
    route("GND", .50, [(69.05, 6.76), (68.55, 7.26), (68.29, 7.26), (67.85, 7.7), (67.45, 7.30), (67.45, 5.70)])
elif case == "front-rotation":
    move("C413", (65.77, 6.88), 90)
    move("C424", (67.36, 5.70), 90)
    route("+3V3_SYS", .127, [(63.41, 8.30), (63.76, 8.289), (63.96, 8.276)])
    route("+3V3_SYS", .19, [(63.96, 8.276), (64.43, 8.23)])
    route("+3V3_SYS", .50, [(64.43, 8.23), (65.05, 8.15)])
    route("+3V3_SYS", .44, [(65.05, 8.15), (66.10, 8.15), (66.10, 8.10)])
    route("+3V3_SYS", .66, [(66.10, 8.10), (66.63, 7.57), (67.36, 6.65)])
    route("PMIC_VREF", .20, [(63.875, 7.925), (64.13, 7.80), (64.55, 7.62), (65.28, 7.36), (65.77, 7.36)])
    route("GND", .20, [(65.77, 6.40), (65.77, 5.72), (65.30, 5.25)])
    route("GND", .50, [(67.36, 4.75), (67.45, 5.70)])
elif case == "back-rotation":
    move("C413", (65.77, 6.88), 90)
    c424 = board.FindFootprintByReference("C424")
    c424.Flip(c424.GetPosition(), p.FLIP_DIRECTION_LEFT_RIGHT)
    move("C424", (66.1, 6.50), 90)
    route("+3V3_SYS", .127, [(63.41, 8.30), (63.76, 8.289), (63.975, 8.27)])
    route("+3V3_SYS", .19, [(63.975, 8.27), (64.46, 8.27)])
    route("+3V3_SYS", .50, [(64.46, 8.27), (65.05, 8.15)])
    route("+3V3_SYS", .44, [(65.05, 8.15), (66.10, 8.15), (66.10, 8.10)])
    route("+3V3_SYS", .85, [(66.10, 8.10), (66.10, 7.45)], p.B_Cu)
    route("PMIC_VREF", .20, [(63.882, 7.918), (64.09, 7.74), (64.55, 7.62), (65.28, 7.36), (65.77, 7.36)])
    route("GND", .20, [(65.77, 6.40), (65.77, 5.72), (65.30, 5.25)])
    route("GND", .50, [(66.10, 5.55), (65.6, 5.55), (65.30, 5.25)], p.B_Cu)
else:
    raise SystemExit("Expected front-shift, front-rotation, or back-rotation")

p.ZONE_FILLER(board).Fill(board.Zones())
p.SaveBoard(str(output), board)
