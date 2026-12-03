"""Probe two contiguous C413 poses while only relocating C414 as a neighbor."""
import hashlib
from pathlib import Path
import sys
import pcbnew as pcb

case, source, destination = sys.argv[1:]
source = Path(source)
assert hashlib.sha256(source.read_bytes()).hexdigest() == "1afb68a2c683cd364cc7046079fc671257d8911779725a60b1c1ac4c3c24de1b"
assert source.resolve() != Path(destination).resolve()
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

keys = {'ef88112c', '680cf7b8', '5f4dd49f', 'bd5e0724', 'daab658b'}
removed = [track for track in board.GetTracks() if track.m_Uuid.AsString()[:8] in keys]
assert len(removed) == len(keys)
for track in removed:
    board.Remove(track)

if case == "ref-north":
    placement, angle, analog_y = (64.63, 8.11), -90, 10.04
    route("PMIC_VREF", .2, [(63.865, 7.93), (64.12, 7.72), (64.45, 7.63), (64.63, 7.63)])
    route("GND", .2, [(64.63, 8.59), (64.42, 8.80), (64.42, 9.02), (63.90, 9.54), (63.90, 10.05)])
elif case == "ref-south":
    placement, angle, analog_y = (64.64, 8.15), 90, 10.09
    route("PMIC_VREF", .2, [(63.865, 7.93), (64.12, 8.15), (64.12, 8.44), (64.31, 8.63), (64.64, 8.63)])
    route("GND", .2, [(64.64, 7.67), (64.40, 7.67), (64.33, 7.60), (63.85, 7.60)])
else:
    raise SystemExit("Expected ref-north or ref-south")
c413 = board.FindFootprintByReference("C413")
c413.SetPosition(point(placement))
c413.SetOrientationDegrees(angle)
board.FindFootprintByReference("C414").SetPosition(point((64.625, analog_y)))
route("PMIC_1V8A", .2, [(64.05, 8.71), (64.05, 9.09), (64.40, analog_y - .48), (64.625, analog_y - .48)])
route("GND", .2, [(63.85, 10.05), (64.16, 10.05), (64.625, analog_y + .48)])
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(destination, board)
