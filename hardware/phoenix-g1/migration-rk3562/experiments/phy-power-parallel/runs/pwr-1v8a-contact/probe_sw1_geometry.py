"""Probe the SW1 U4 escape after exchanging L401 and the C422 placement."""
from pathlib import Path
import sys
import pcbnew as pcb

source, destination = map(Path, sys.argv[1:])
board = pcb.LoadBoard(str(source))

def point(xy):
    return pcb.VECTOR2I(*(round(n * 1e6) for n in xy))

def route(net, width, path):
    for start, end in zip(path, path[1:]):
        track = pcb.PCB_TRACK(board)
        track.SetLayer(pcb.F_Cu)
        track.SetStart(point(start))
        track.SetEnd(point(end))
        track.SetWidth(round(width * 1e6))
        track.SetNetCode(board.GetNetcodeFromNetname(net))
        board.Add(track)

keys = {'158a97d8','1437b505','c491cc54','8f75c6ae','d86c9b08'}
removed = [track for track in board.GetTracks() if track.m_Uuid.AsString()[:8] in keys]
assert len(removed) == len(keys)
for track in removed:
    board.Remove(track)
l401 = board.FindFootprintByReference('L401')
l401.SetPosition(point((54.15,11.50)))
l401.SetOrientationDegrees(180)
board.FindFootprintByReference('C422').SetPosition(point((52.85,13.70)))

route('PMIC_SW1', .2, [(56.16,10.06),(55.88,10.06)])
route('PMIC_SW1', .5, [(55.88,10.06),(55.25,10.69),(55.25,11.1),(54.85,11.50)])
route('+3V3_SYS', .127, [(56.59,9.7),(56.22,9.7),(56.02,9.52)])
route('+3V3_SYS', .5, [(56.02,9.52),(55.65,9.55)])
route('+3V3_SYS', .50, [(54.95,9.20),(54.03,9.76),(54.03,12.27),(53.8,13.70)])
route('GND', .5, [(51.90,13.70),(51.90,10.70),(52.10,10.50)])
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(destination), board)
