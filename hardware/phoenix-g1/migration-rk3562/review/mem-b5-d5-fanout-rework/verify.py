"""Verify the fixed-copper barrier and the unchanged parent with KiCad Python."""
import argparse
from collections import Counter
import hashlib
import json
from math import dist, sqrt
from pathlib import Path

import pcbnew as pcb

WIDTH = 0.20
CLEARANCE = 0.0762  # Optimistic even at the fixed GND and package obstacles.
LEFT, RIGHT = 27.9, 29.7
FANOUT = {
    "DQ6": ("bf243471-71ff-40c5-adf0-6396910af4d0",
            "a565e466-2d94-439a-b635-f4fa52044d2d", "C4"),
    "DQ7": ("47800494-6965-4ff0-bcae-71be21f2fcb4",
            "468f9b90-a47f-495a-a9f5-1ed06b7529c8", "B4"),
}
EAST = ("fc462761-7011-45b7-8b1f-17b700870164",
        "2b1b4e0d-c346-476c-a79a-c552911c0e69",
        "5b0c085d-c334-48f0-a764-1e63d830ee32",
        "281d4f37-007c-406e-8621-c6b44da85fee")


def uid(item):
    return item.m_Uuid.AsString()


def xy(point):
    return (pcb.ToMM(point.x), pcb.ToMM(point.y))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def signatures(rows):
    return Counter((row["type"], row["severity"],
                    tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"])
                                 for i in row["items"]))) for row in rows)


def track_data(item):
    return {"uuid": uid(item), "net": item.GetNetname(), "locked": item.IsLocked(),
            "start_mm": xy(item.GetStart()), "end_mm": xy(item.GetEnd()),
            "width_mm": pcb.ToMM(item.GetWidth())}


def verify(manifest_path, native_drc, usb_path):
    manifest = read(manifest_path)
    board_path = manifest_path.parent / manifest["board"]
    before = digest(board_path)
    assert before == manifest["sha256"]
    assert before == "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
    board = pcb.LoadBoard(str(board_path))
    board.BuildConnectivity()
    tracks = {uid(item): item for item in board.GetTracks()}
    pads = {f"{footprint.GetReference()}.{pad.GetNumber()}": pad
            for footprint in board.GetFootprints() for pad in footprint.Pads()}
    pad_names = {uid(pad): name for name, pad in pads.items()}
    connection = board.GetConnectivity()

    def group(name):
        pad = pads[name]
        return sorted({name} | {pad_names[uid(item)]
                                for item in connection.GetConnectedItems(pad)
                                if uid(item) in pad_names and item.GetNetname() == pad.GetNetname()})

    def circle(pad_name):
        pad = pads[pad_name]
        assert pad.GetShape() == pcb.PAD_SHAPE_CIRCLE and pad.IsOnLayer(pcb.F_Cu)
        width, height = xy(pad.GetSize())
        assert width == height
        return uid(pad), xy(pad.GetPosition()), width / 2

    def via_circle(via):
        assert isinstance(via, pcb.PCB_VIA) and via.IsOnLayer(pcb.F_Cu)
        return uid(via), xy(via.GetPosition()), pcb.ToMM(via.GetWidth(pcb.F_Cu)) / 2

    fanout = {}
    for signal, (segment_id, via_id, pad_no) in FANOUT.items():
        segment, via = tracks[segment_id], tracks[via_id]
        terminal = f"U2.{pad_no}"
        assert type(segment) is pcb.PCB_TRACK and segment.GetLayer() == pcb.F_Cu
        assert segment.GetNetname() == via.GetNetname() == pads[terminal].GetNetname()
        assert {xy(segment.GetStart()), xy(segment.GetEnd())} == {
            xy(pads[terminal].GetPosition()), xy(via.GetPosition())}
        assert via_id in {uid(item) for item in connection.GetConnectedItems(pads[terminal])}
        fanout[signal] = {"segment": track_data(segment), "fixed_via": via_circle(via),
                          "pad_group": group(terminal)}

    # West: grant either or both segments complete freedom, even omission.
    # Only the fixed lands and via copper contribute to this horizontal cut.
    c4, c5 = circle("U2.C4"), circle("U2.C5")
    cut_y = c4[1][1]
    assert cut_y == c5[1][1]
    circles = (c4, *(via_circle(tracks[via_id])
                     for _, via_id, _ in FANOUT.values()), c5)
    spans = []
    for key, (x, y), radius in circles:
        half = sqrt((radius + WIDTH / 2 + CLEARANCE) ** 2 - (cut_y - y) ** 2)
        spans.append((x - half, x + half, key))
    west = sorted(spans)
    right_edge = LEFT
    for start, end, _ in west:
        assert start < right_edge < end or start < end <= right_edge
        right_edge = max(right_edge, end)
    assert right_edge > 28.9

    # East: even when the DDR traces are both omitted, the C5 GND
    # copper makes the cut bend north and continue past the east boundary.
    diagonal, stub, horizontal, via = (tracks[key] for key in EAST)
    for segment in (diagonal, stub, horizontal):
        assert type(segment) is pcb.PCB_TRACK and segment.GetLayer() == pcb.F_Cu
        assert segment.GetNetname() == via.GetNetname() == "GND"
    elbow = xy(diagonal.GetEnd())
    assert xy(diagonal.GetStart()) == (28.9, cut_y)
    assert dist(xy(diagonal.GetStart()), c5[1]) < c5[2]
    assert elbow == xy(stub.GetStart()) == xy(horizontal.GetEnd())
    assert xy(stub.GetEnd()) == xy(via.GetPosition())
    assert xy(horizontal.GetStart())[0] > RIGHT and xy(horizontal.GetStart())[1] == elbow[1]

    # The cut is a continuous left-to-right graph. Both power land discs
    # are entirely on opposite sides, at x positions on its horizontal west leg.
    b5, d5 = circle("U2.B5"), circle("U2.D5")
    east_start_x = xy(diagonal.GetStart())[0]
    for _, (x, _), radius in (b5, d5):
        assert LEFT < x - radius < x + radius < elbow[0]
    slope = (elbow[1] - cut_y) / (elbow[0] - east_start_x)
    cut_at_b5_right = cut_y + slope * max(0, b5[1][0] + b5[2] - east_start_x)
    assert b5[1][1] + b5[2] < cut_at_b5_right
    assert cut_y < d5[1][1] - d5[2]

    rail_net = "+1V1_LPDDR4"
    source, = [name for name, pad in pads.items()
               if name.startswith("L40") and name.endswith(".2") and pad.GetNetname() == rail_net]
    b5_group, d5_group = group("U2.B5"), group("U2.D5")
    assert "U2.D5" not in b5_group
    assert all(pads[name].GetNetname() == rail_net for name in (*b5_group, *d5_group))

    baseline = read(manifest_path.parent / manifest["drc"])
    current = read(native_drc)
    reference = signatures(baseline["violations"])
    measured = signatures(current["violations"])
    assert measured == reference
    nets_by_uuid = {uid(item): item.GetNetname() for item in tracks.values()}
    nets_by_uuid.update({uid(pad): pad.GetNetname()
                         for footprint in board.GetFootprints() for pad in footprint.Pads()})
    nets_by_uuid.update({uid(zone): zone.GetNetname() for zone in board.Zones()})

    def opens_by_net(report):
        counts = Counter()
        for row in report["unconnected_items"]:
            net, = {nets_by_uuid[item["uuid"]] for item in row["items"]}
            counts[net] += 1
        return counts

    opens = opens_by_net(current)
    assert opens == opens_by_net(baseline)
    assert sum(opens.values()) == manifest["remaining_minimum_joins"]
    assert len(opens) == manifest["open_nets"]
    diff = {"violations": {"count": sum(measured.values()), "added": 0, "removed": 0},
            "remaining_joins": sum(opens.values()), "open_net_counts_match": True}
    usb = read(usb_path)
    assert usb["layout_sha256"] == before
    assert usb["validated_layout_pairs"] == len(manifest["verified_pairs"])
    assert usb["validated_selector_pairs"] == 4 and not usb["introduced_drc"]
    assert usb["remaining_minimum_joins"] == manifest["remaining_minimum_joins"]
    assert digest(board_path) == before

    via_radius = circles[1][2]
    via_y_spacing = abs(circles[1][1][1] - circles[2][1][1])
    assert circles[2][2] == via_radius and circles[1][1][0] == circles[2][1][0]
    via_gap = via_y_spacing - 2 * via_radius
    return {
        "kicad": pcb.Version(),
        "manifest_sha256": digest(manifest_path), "parent_pcb_sha256": before,
        "window_mm": [LEFT, 2.0, RIGHT, 4.8],
        "segments_excluded_from_barrier_model": [row[0] for row in FANOUT.values()],
        "both_fanouts_verified_on_reloaded_parent": True,
        "width_mm": WIDTH, "optimistic_clearance_mm": CLEARANCE,
        "fanout": fanout,
        "west_cut": {"y_mm": cut_y, "x_intervals_mm": west,
                     "fixed_via_copper_gap_mm": round(via_gap, 6),
                     "minimum_channel_mm": round(WIDTH + 2 * CLEARANCE, 6),
                     "channel_deficit_mm": round(WIDTH + 2 * CLEARANCE - via_gap, 6)},
        "east_cut": {"segments": [track_data(s) for s in (diagonal, stub, horizontal)],
                     "fixed_ground_via": via_circle(via), "clipped_east_x_mm": RIGHT},
        "power": {"source_pad": source, "B5_group": b5_group, "D5_group": d5_group,
                  "B5_to_source": source in b5_group, "D5_to_source": source in d5_group,
                  "B5_to_D5": False, "net_joins_closed": 0},
        "drc_reloaded_parent": diff, "open_nets": manifest["open_nets"], "usb": usb,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("manifest", "drc", "usb", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(verify(args.manifest, args.drc, args.usb), indent=2) + "\n")
