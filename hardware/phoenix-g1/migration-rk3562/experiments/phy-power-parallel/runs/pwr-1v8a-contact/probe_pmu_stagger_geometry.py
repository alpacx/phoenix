"""Probe the closest-to-feasible staggered SYS and PMU through transitions."""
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

keys = {'076dd4f1', 'fc0ed385', '2af2c852', '0a51b4f5', 'd7ff79ee'}
removed = [track for track in board.GetTracks() if track.m_Uuid.AsString()[:8] in keys]
assert len(removed) == len(keys)
for track in removed:
    board.Remove(track)
sys_via = next(track for track in board.GetTracks() if track.m_Uuid.AsString().startswith('51fcd7f0'))
sys_via.SetPosition(point((61.225, 13.325)))
pmu = pcb.PCB_VIA(board)
pmu.SetPosition(point((61.8, 13.15)))
pmu.SetWidth(450000)
pmu.SetDrill(200000)
pmu.SetViaType(pcb.VIATYPE_THROUGH)
pmu.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
pmu.SetNetCode(board.GetNetcodeFromNetname('+3V3_PMU'))
board.Add(pmu)
route('+3V3_PMU', .2, [(61.75, 12.85), (61.8, 13.15)])
route('+3V3_SYS', .15, [(61.4, 12.41), (61.4, 12.96), (61.225, 13.10)])
route('+3V3_SYS', .3, [(61.225, 13.10), (61.225, 13.325)])
route('+3V3_SYS', .3, [(61.28, 12.10), (61.28, 13.0), (61.225, 13.325)], pcb.B_Cu)
route('+3V3_SYS', .6, [(61.225, 13.325), (61.4, 13.3), (62.35, 13.3)], pcb.In4_Cu)
route('+3V3_SYS', .6, [(61.225, 13.325), (61.4, 13.5)], pcb.In4_Cu)
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(destination), board)
