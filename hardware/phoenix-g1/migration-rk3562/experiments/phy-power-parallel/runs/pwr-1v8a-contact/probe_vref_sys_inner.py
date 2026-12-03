"""Probe moving the SYS capacitor feed to In4 without narrowing its trunk."""
from pathlib import Path
import sys
import pcbnew as pcb

source, destination = map(Path, sys.argv[1:])
board = pcb.LoadBoard(str(source))

def point(xy):
    return pcb.VECTOR2I(*(round(n * 1e6) for n in xy))

def route(net, width, path, layer=pcb.F_Cu):
    for start, end in zip(path, path[1:]):
        track = pcb.PCB_TRACK(board)
        track.SetLayer(layer)
        track.SetStart(point(start))
        track.SetEnd(point(end))
        track.SetWidth(round(width * 1e6))
        track.SetNetCode(board.GetNetcodeFromNetname(net))
        board.Add(track)

keys = {'eb5f23b3', 'ffe27362', '390d7407', 'd9b002d0', '2db43995', '60fd3415', '42613239', '032c214e', '3978b4e7'}
removed = [track for track in board.GetTracks() if track.m_Uuid.AsString()[:8] in keys]
assert len(removed) == len(keys)
for track in removed:
    board.Remove(track)
net = '+3V3_SYS'
for xy in ((64.15, 8.30), (65.45, 7.68)):
    via = pcb.PCB_VIA(board)
    via.SetPosition(point(xy))
    via.SetWidth(450000)
    via.SetDrill(200000)
    via.SetViaType(pcb.VIATYPE_THROUGH)
    via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
    via.SetNetCode(board.GetNetcodeFromNetname(net))
    board.Add(via)
route(net, .127, [(63.41, 8.30), (63.76, 8.289), (64.0, 8.28)])
route(net, .19, [(64.0, 8.28), (64.15, 8.30)])
route(net, .60, [(64.15, 8.30), (64.35, 8.10)], pcb.In4_Cu)
route(net, .60, [(65.45, 7.68), (65.45, 8.10)], pcb.In4_Cu)
route(net, .85, [(65.45, 7.68), (66.05, 6.76)])
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(destination), board)
