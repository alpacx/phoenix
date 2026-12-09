"""Screen C1607 placement in memory against a hash-verified KiCad 10 snapshot."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import time

import pcbnew as pcb

B = pcb.B_Cu
MM = 1_000_000
WINDOW = (54_500_000, 27_000_000, 57_500_000, 30_000_000)
SOURCE = "decd2621-ad18-4a23-aa33-46a4ade955a5"
OLD_RETURN = "a6711938-b2a7-4ec6-b877-f181262d45de"
BOARD_HASH = "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"


def uid(obj):
    return obj.m_Uuid.AsString()


def bounds(shape):
    box = shape.BBox()
    return box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom()


def intersects(a, b, margin=0):
    return (a[0] <= b[2] + margin and b[0] <= a[2] + margin
            and a[1] <= b[3] + margin and b[1] <= a[3] + margin)


def inside(inner, outer):
    return (outer[0] <= inner[0] <= inner[2] <= outer[2]
            and outer[1] <= inner[1] <= inner[3] <= outer[3])


def group(board, item):
    return {uid(obj) for obj in board.GetConnectivity().GetConnectedItems(item)} | {uid(item)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    args = parser.parse_args()
    start = time.monotonic()
    assert hashlib.sha256(args.board.read_bytes()).hexdigest() == BOARD_HASH
    board = pcb.LoadBoard(str(args.board))
    board.BuildConnectivity()
    cap = board.FindFootprintByReference("C1607")
    supply = cap.FindPadByNumber("1")
    ground = cap.FindPadByNumber("2")
    tracks = {uid(t): t for t in board.GetTracks()}
    via = tracks[SOURCE]
    regulator = board.FindFootprintByReference("L1001").FindPadByNumber("2")
    loads = [q for q in board.FindFootprintByReference("U1").Pads()
             if q.GetNetname() == "VDD_CPU"]
    source_group = group(board, regulator)
    ground_group = group(board, ground)
    assert SOURCE in source_group and uid(supply) not in source_group
    assert OLD_RETURN in ground_group
    original = {
        "supply_nm": tuple(supply.GetPosition()),
        "ground_nm": tuple(ground.GetPosition()),
        "ground_return_track_nm": [tuple(tracks[OLD_RETURN].GetStart()),
                                   tuple(tracks[OLD_RETURN].GetEnd())],
        "ground_vias_nm": [tuple(t.GetPosition()) for t in tracks.values()
                            if uid(t) in ground_group and isinstance(t, pcb.PCB_VIA)
                            and (t.GetPosition() - ground.GetPosition()).EuclideanNorm() < MM],
        "source_via_nm": tuple(via.GetPosition()),
        "L1001.2_nm": tuple(regulator.GetPosition()),
        "U1_VDD_CPU": {q.GetNumber(): {"xy_nm": tuple(q.GetPosition()),
                                      "connected_to_source": uid(q) in source_group}
                       for q in loads},
    }
    cap_courtyard = bounds(cap.GetCourtyard(B))
    original["courtyard_nm"] = cap_courtyard
    extended = (WINDOW[0] - 2*MM, WINDOW[1] - 2*MM,
                WINDOW[2] + 2*MM, WINDOW[3] + 2*MM)
    footprints = [f for f in board.GetFootprints() if uid(f) != uid(cap)]
    courtyards = {}
    for footprint in footprints:
        courtyard = footprint.GetCourtyard(B)
        if courtyard.OutlineCount() and intersects(bounds(courtyard), extended):
            courtyards[footprint.GetReference()] = courtyard

    counts = {}
    alternatives = {}
    for angle in (0, 45, 90, 135, 180, 225, 270, 315):
        stats = Counter()
        mechanical_blockers = Counter()
        outside_c2003 = Counter()
        for x in range(WINDOW[0], WINDOW[2]+1, 50_000):
            for y in range(WINDOW[1], WINDOW[3]+1, 50_000):
                stats["centers"] += 1
                cap.SetOrientationDegrees(angle)
                cap.SetPosition(pcb.VECTOR2I(x, y))
                cap.BuildCourtyardCaches()
                envelope = cap.GetCourtyard(B)
                fits = inside(bounds(envelope), WINDOW)
                stats["full_courtyard_in_window"] += fits
                collisions = [ref for ref, shape in courtyards.items()
                              if envelope.Collide(shape, 0)]
                mechanical_blockers.update(collisions)
                if "C2003" not in collisions:
                    outside_c2003.update(collisions)
                if collisions == ["C2003"]:
                    stats["only_C2003_blocks"] += 1
                    alternatives.setdefault(angle, [x, y])
                stats["courtyard_clear"] += not collisions
                stats["full_courtyard_clear"] += fits and not collisions
        counts[angle] = dict(counts=dict(stats),
                             courtyard_blockers=mechanical_blockers.most_common(),
                             blockers_where_C2003_is_clear=outside_c2003.most_common())
    print(json.dumps(dict(board_sha256=BOARD_HASH, original=original,
        center_window_nm=WINDOW, grid_step_nm=50_000,
        C2003_courtyard_nm=bounds(courtyards["C2003"]), poses=counts,
        examples_blocked_only_by_C2003_nm=alternatives, elapsed_seconds=round(time.monotonic()-start, 3)), indent=2))


if __name__ == "__main__":
    main()
