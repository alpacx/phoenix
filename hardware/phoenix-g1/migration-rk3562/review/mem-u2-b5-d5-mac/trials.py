"""Generate two independent front-copper trials from the accepted PCB."""
from pathlib import Path
import hashlib
import shutil
import sys
import pcbnew as pcb

source, output = map(Path, sys.argv[1:])
board_name = "phy-joint.kicad_pcb"
assert hashlib.sha256((source / board_name).read_bytes()).hexdigest() == "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"

for side, x in [("west", 28.33), ("east", 29.27)]:
    folder = output / side
    folder.mkdir(parents=True, exist_ok=True)
    for name in ["phy-joint.kicad_pro", "phy-joint.kicad_dru", "fp-lib-table"]:
        shutil.copyfile(source / name, folder / name)
    board = pcb.LoadBoard(str(source / board_name))
    footprint = board.FindFootprintByReference("U2")
    first, last = [footprint.FindPadByNumber(p) for p in ("B5", "D5")]
    assert first.GetNetname() == last.GetNetname() == "+1V1_LPDDR4"
    coords = [(28.8, 2.825), (x, 3.295), (x, 3.655), (28.8, 4.125)]
    points = [pcb.VECTOR2I(pcb.FromMM(a), pcb.FromMM(b)) for a, b in coords]
    assert points[0] == first.GetPosition() and points[-1] == last.GetPosition()
    for a, b in zip(points, points[1:]):
        track = pcb.PCB_TRACK(board)
        track.SetNet(first.GetNet())
        track.SetLayer(pcb.F_Cu)
        track.SetWidth(pcb.FromMM(.35))
        track.SetStart(a)
        track.SetEnd(b)
        board.Add(track)
    pcb.SaveBoard(str(folder / board_name), board)
    board = pcb.LoadBoard(str(folder / board_name))
    board.BuildConnectivity()
    footprint = board.FindFootprintByReference("U2")
    pads = board.GetConnectivity().GetConnectedPads(footprint.FindPadByNumber("B5"))
    print(side, "B5 reaches D5:", any(p.GetParentFootprint().GetReference() == "U2" and p.GetNumber() == "D5" for p in pads))
