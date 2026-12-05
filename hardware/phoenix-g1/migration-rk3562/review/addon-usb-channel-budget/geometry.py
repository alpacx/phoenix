"""Read the private LCSC copy with KiCad and screen the proposed corridor."""
import argparse
from collections import Counter
import hashlib
import json
import math
import re
from pathlib import Path

import pcbnew as k

SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
PINS = {"DP": ("AE27", "19"), "DM": ("AE26", "21")}
RING = ("AD25", "AD26", "AD27", "AE27", "AF27", "AF26", "AF25", "AE25")


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xy(item):
    pos = item.GetPosition()
    return (k.ToMM(pos.x), k.ToMM(pos.y))


def pad_record(pad):
    return dict(pad=f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}",
                xy_mm=xy(pad), net=pad.GetNetname(), uuid=pad.m_Uuid.AsString(),
                size_mm=[k.ToMM(pad.GetSize().x), k.ToMM(pad.GetSize().y)])


def signatures(records):
    return Counter((entry["type"], entry["severity"],
                    tuple(sorted((item["uuid"], item["pos"]["x"], item["pos"]["y"])
                                 for item in entry["items"]))) for entry in records)


def open_counts(report):
    return Counter(re.search(r"\[([^\]]+)\]", entry["items"][0]["description"])[1]
                   for entry in report["unconnected_items"])


def projection(board, path):
    samples = []
    for a, b in zip(path, path[1:]):
        n = math.ceil(math.dist(a, b) / .025)
        samples.extend((a[0] + (b[0] - a[0]) * i / n,
                        a[1] + (b[1] - a[1]) * i / n) for i in range(n))
    samples.append(path[-1])
    result = {}
    for layer in (k.In1_Cu, k.In4_Cu):
        fills = [z.GetFilledPolysList(layer) for z in board.Zones()
                 if z.GetNetname() == "GND" and z.GetLayerSet().Contains(layer)]
        assert fills
        missing = [point for point in samples if not any(
            fill.Contains(k.VECTOR2I(k.FromMM(point[0]), k.FromMM(point[1]))) for fill in fills)]
        result[board.GetLayerName(layer)] = dict(samples=len(samples), missing=len(missing),
                                                first_missing_mm=missing[0] if missing else None)
    return result


def launch_geometry(j3, tracks):
    pads = [j3.FindPadByNumber(str(n)) for n in (17, 19, 21, 23)]
    assert all(pad.GetShape() == k.PAD_SHAPE_RECT and pad.GetSize().x == k.FromMM(.23)
               for pad in pads)
    pitch = min(math.dist(xy(a), xy(b)) for a, b in zip(pads, pads[1:]))
    ground_vias = [t for t in tracks if isinstance(t, k.PCB_VIA) and t.GetNetname() == "GND"]
    nearest = {}
    for pad in pads[1:3]:
        via = min(ground_vias, key=lambda via: (math.dist(xy(pad), xy(via)), xy(via)))
        nearest[pad.GetNumber()] = dict(xy_mm=xy(via), uuid=via.m_Uuid.AsString(),
                                        distance_mm=math.dist(xy(pad), xy(via)))
    return dict(pitch_mm=pitch, centered_trace_max_mm=2 * (pitch - .23 / 2 - .17),
                centered_via_to_foreign_land_mm=pitch - .45 / 2 - .23 / 2,
                centered_via_pair_copper_gap_mm=pitch - .45,
                nearest_existing_ground_vias=nearest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("drc_replay", type=Path)
    parser.add_argument("selector_replay", type=Path)
    args = parser.parse_args()
    manifest = load(args.manifest)
    board_path = args.manifest.parent / manifest["board"]
    assert sha(board_path) == manifest["sha256"] == SHA
    archived, fresh = load(board_path.with_name("drc.json")), load(args.drc_replay)
    assert signatures(archived["violations"]) == signatures(fresh["violations"])
    assert open_counts(archived) == open_counts(fresh)
    usb = load(args.selector_replay)
    assert usb == load(board_path.with_name("usb.json"))
    board = k.LoadBoard(str(board_path))
    cpu, j3 = (board.FindFootprintByReference(ref) for ref in ("U1", "J3"))
    ring = [cpu.FindPadByNumber(number) for number in RING]
    assert all(pad.GetShape() == k.PAD_SHAPE_CIRCLE and
               pad.GetSize().x == k.FromMM(.25) and pad.IsOnLayer(k.F_Cu) for pad in ring)
    assert all(math.isclose(math.dist(xy(a), xy(b)), .5)
               for a, b in zip(ring, ring[1:] + ring[:1]))
    dogbone_limit = .5 - .25 - 2 * .0762
    assert dogbone_limit < .2
    # At radius r, a cardinal land is at most 45 degrees from the radial direction.
    r = .125
    max_distance = math.sqrt(.5**2 + r**2 - math.sqrt(2) * .5 * r)
    assert max_distance < .45 / 2 + .25 / 2 + .0762
    traces = list(board.GetTracks())
    output = {}
    for polarity, (src, dst) in PINS.items():
        a, b = cpu.FindPadByNumber(src), j3.FindPadByNumber(dst)
        net = "ADDON_USB_" + polarity
        assert a.GetNetname() == b.GetNetname() == net
        assert not any(t.GetNetname() == net for t in traces)
        ids = {p.m_Uuid.AsString() for p in (a, b)}
        assert any({item["uuid"] for item in entry["items"]} == ids
                   for entry in fresh["unconnected_items"])
        start, end = xy(a), xy(b)
        x_launch = 52.0 if polarity == "DP" else 51.0
        via_y = 0.65 if polarity == "DP" else 0.55
        # The probes give lengths and sample existing return planes. They are
        # geometric hypotheses and do not claim collision-free copper.
        straight = [start, end]
        east = [start, (x_launch, start[1]), (end[0], 9.0), end]
        internal = [start, (x_launch, start[1]), (end[0], via_y), end]
        output[polarity] = dict(pads=[pad_record(a), pad_record(b)],
            probes={name: dict(xy_mm=path, length_mm=math.fsum(map(math.dist, path, path[1:])),
                               reference=projection(board, path))
                    for name, path in (("chord", straight), ("front_east", east),
                                       ("internal_dogbone", internal))})
    assert sha(board_path) == SHA
    a, b = [cpu.FindPadByNumber(PINS[p][0]) for p in PINS]
    assert all(pad.GetNetname() != b.GetNetname() for pad in ring)
    assert xy(b) == (49.0, 25.5) and xy(a) == (49.5, 25.5)
    print(json.dumps(dict(pcb_sha256=SHA, kicad_version=fresh["kicad_version"],
                          drc_signatures=dict(Counter(v["type"] for v in fresh["violations"])),
                          open_joins=len(fresh["unconnected_items"]),
                          open_nets=len(open_counts(fresh)),
                          alternate_open_signatures=sum((signatures(fresh["unconnected_items"]) -
                                                         signatures(archived["unconnected_items"])).values()),
                          selector_pairs=usb["validated_selector_pairs"],
                          layout_pairs=usb["validated_layout_pairs"],
                          dm_ring=[pad_record(pad) for pad in ring],
                          dm_track_width_ceiling_mm=dogbone_limit,
                          dm_via_center_radius_upper_bound_mm=r,
                          j3_launch=launch_geometry(j3, traces),
                          j3_neighbors=[pad_record(j3.FindPadByNumber(str(n)))
                                        for n in range(17, 24)],
                          nets=output), indent=2))


if __name__ == "__main__":
    main()
