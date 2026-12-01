"""Rejected west SW3 coupon. The relocated output remains open."""
from pathlib import Path
import sys
import pcbnew as p

source, destination = map(Path, sys.argv[1:])
board = p.LoadBoard(str(source))

def point(xy):
    return p.VECTOR2I(*(round(n * 1e6) for n in xy))

def route(net, width, path):
    for start, end in zip(path, path[1:]):
        track = p.PCB_TRACK(board)
        track.SetLayer(p.F_Cu)
        track.SetStart(point(start))
        track.SetEnd(point(end))
        track.SetWidth(round(width * 1e6))
        track.SetNetCode(board.GetNetcodeFromNetname(net))
        board.Add(track)

keys = {'15d30107', 'bedda20a', '9551b983', '6e8de26e'}
removed = [t for t in board.GetTracks() if t.m_Uuid.AsString()[:8] in keys]
assert len(removed) == len(keys)
for item in removed:
    board.Remove(item)
l403 = board.FindFootprintByReference('L403')
l403.SetPosition(point((57.20, 14.56)))
l403.SetOrientationDegrees(-90)
board.FindFootprintByReference('C423').SetPosition(point((54.95, 17.0)))
route('+3V3_SYS', .127, [(59.3, 12.41), (59.3, 12.81), (59.08, 13.07), (58.64, 13.07)])
route('+3V3_SYS', .5, [(58.64, 13.07), (57.7, 13.35), (54.95, 16.05)])
route('GND', .5, [(54.95, 17.95), (58.0, 17.95)])
route('PMIC_SW3', .2, [(59.65, 12.85), (59.65, 13.47), (59.57, 13.55), (58.65, 13.55)])
route('PMIC_SW3', .35, [(58.65, 13.55), (58.35, 13.85), (57.20, 13.86)])
p.ZONE_FILLER(board).Fill(board.Zones())
p.SaveBoard(str(destination), board)
