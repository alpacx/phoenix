"""Generate one C1612 trial from the private checkpoint using KiCad Python."""
import argparse
import hashlib
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import pcbnew as pcb

PARENT = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
OLD_RETURN = "e088fe31-dfb0-41aa-8e4c-d70e9e3bc0b1"
GROUND_VIA = "9643c59d-5e34-48b7-8e07-37a356593197"
TRIALS = {
    "nominale": (53.05, 20.75, .20, False),
    "sud-ortogonale": (52.65, 21.95, .20, False),
    "sud-diagonale": (52.65, 21.95, .20, True),
    "sud-est-diagonale": (52.72, 22.05, .20, True),
    "candidato": (52.65, 21.95, .35, True),
}


def uid(item):
    return item.m_Uuid.AsString()


def point(x, y):
    return pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y))


def add_track(board, net, width, start, end, key):
    track = pcb.PCB_TRACK(board)
    track.SetLayer(pcb.B_Cu)
    track.SetWidth(pcb.FromMM(width))
    # Keep the entire stroke in the reserved rectangle.
    radius = track.GetWidth() / 2
    for end_point in (start, end):
        assert 49.50e6 + radius <= end_point.x <= 54.35e6 - radius
        assert 19.10e6 + radius <= end_point.y <= 23.75e6 - radius
    track.SetStart(start)
    track.SetEnd(end)
    track.SetNet(net)
    track.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL, "phoenix/VDD-LOGIC-C1612-RIPOSA-BCU/" + key))))
    board.Add(track)


def generate(source, destination, trial, access):
    assert source.resolve() != destination.resolve()
    assert hashlib.sha256(source.read_bytes()).hexdigest() == PARENT
    board = pcb.LoadBoard(str(source))
    cap = board.FindFootprintByReference("C1612")
    old_return = next(track for track in board.GetTracks() if uid(track) == OLD_RETURN)
    assert old_return.GetStart() == point(50.02, 22.15)
    assert old_return.GetEnd() == point(50.02, 23.70)
    board.Remove(old_return)
    x, y, width, diagonal = TRIALS[trial]
    cap.SetOrientationDegrees(-90)
    cap.SetPosition(point(x, y))
    positive = cap.FindPadByNumber("1")
    ground = cap.FindPadByNumber("2")
    assert positive.GetPosition().y < ground.GetPosition().y
    add_track(board, positive.GetNet(), width, positive.GetPosition(), point(53.32, 19.34), "logic")
    via = next(track for track in board.GetTracks() if uid(track) == GROUND_VIA)
    assert via.GetPosition() == point(54, 21.8) and via.GetNetname() == "GND"
    ground_position = ground.GetPosition()
    bend = (point(54 - (pcb.ToMM(ground_position.y) - 21.8), pcb.ToMM(ground_position.y))
            if diagonal else point(pcb.ToMM(ground_position.x), 21.8))
    add_track(board, ground.GetNet(), .30, ground_position, bend, "gnd-a")
    add_track(board, ground.GetNet(), .30, bend, via.GetPosition(), "gnd-b")
    if access:
        add_track(board, positive.GetNet(), .20, positive.GetPosition(), point(52.22, 20.95), "access")
    board.BuildConnectivity()
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    assert pcb.SaveBoard(str(destination), board)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--trial", choices=TRIALS, default="candidato")
    parser.add_argument("--access", action="store_true")
    args = parser.parse_args()
    generate(args.source, args.destination, args.trial, args.access)
