"""Probe front-side replacement of C421 by L402 and reconnect supply and return."""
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

keys = {'c39b8d9a','eff21042','1ca17eba','8a3e253c','dbd95bb7','2a89265f','32a444e6','ba99124c'}
removed = [track for track in board.GetTracks() if track.m_Uuid.AsString()[:8] in keys]
assert len(removed) == len(keys)
for track in removed:
    board.Remove(track)
feed = next(t for t in board.GetTracks() if t.m_Uuid.AsString().startswith('f078f46e'))
feed.SetPosition(point((55.65,11.0)))
l402 = board.FindFootprintByReference('L402')
l402.SetPosition(point((54.15,9.15)))
l402.SetOrientationDegrees(180)
board.FindFootprintByReference('C421').SetPosition(point((52.75,13.90)))

route('PMIC_SW2', .2, [(56.16,8.985),(55.86,8.985)])
route('PMIC_SW2', .5, [(55.86,8.985),(55.025,8.985),(54.85,9.15)])
route('+3V3_SYS', .127, [(56.59,9.35),(56.24,9.35),(56.01,9.58),(55.85,9.7)])
route('+3V3_SYS', .5, [(55.85,9.7),(55.65,9.55)])
route('+3V3_SYS', .5, [(55.65,11.0),(54.95,11.50),(54.46,12.2),(53.7,13.9)])
route('GND', .5, [(51.8,13.9),(51.8,10.8),(52.1,10.5)])
route('+3V3_SYS', .3, [(55.65,11.0),(55.0,10.35),(54.48,9.90)],pcb.B_Cu)
route('+3V3_SYS', .3, [(54.0,8.60),(55.65,10.25),(55.65,11.0)],pcb.In4_Cu)
route('+3V3_SYS', .6, [(55.65,11.0),(55.25,11.4),(54.0,12.0)],pcb.In4_Cu)
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(destination), board)
