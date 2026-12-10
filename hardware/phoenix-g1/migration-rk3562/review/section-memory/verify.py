"""Audit reload, physical partitions, and reference polygons of rail coupons."""
from collections import Counter
from hashlib import sha256
import json
import re
from pathlib import Path
import sys

import pcbnew as p

from screen import uid

REF = {p.F_Cu: p.In1_Cu, p.In2_Cu: p.In1_Cu, p.In3_Cu: p.In4_Cu, p.B_Cu: p.In4_Cu}
PLANES = tuple(dict.fromkeys(REF.values()))


def read(path):
    return json.loads(path.read_text())


def signatures(report):
    return Counter((row["type"], row["severity"], tuple(sorted(
        (o["uuid"], o["pos"]["x"], o["pos"]["y"]) for o in row["items"])))
        for row in report["violations"])


def load(path):
    board = p.LoadBoard(str(path))
    board.BuildConnectivity()
    return board


def plane(board, layer):
    poly = p.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.IsOnLayer(layer):
            poly.BooleanAdd(zone.GetFilledPolysList(layer))
    return poly


def pads(board):
    return {f"{fp.GetReference()}.{q.GetNumber()}": q
            for fp in board.GetFootprints() for q in fp.Pads()}


def island(board, start):
    return {uid(start), *(uid(o) for o in board.GetConnectivity().GetConnectedItems(start))}


def geometry(track):
    layer = track.GetLayer()
    if isinstance(track, p.PCB_VIA):
        return (track.GetPosition(), track.GetWidth(layer), track.GetDrillValue(),
                track.TopLayer(), track.BottomLayer(), track.Padstack().UnconnectedLayerMode())
    middle = track.GetMid() if isinstance(track, p.PCB_ARC) else None
    return (layer, track.GetStart(), middle, track.GetEnd(), track.GetWidth())


def open_nets(drc):
    return Counter(re.search(r"\[([^]]+)\]", row["items"][0]["description"])[1]
                   for row in drc["unconnected_items"])


def inspect(parent, candidate, baseline, drc, manifest, targets):
    original, board = load(parent), load(candidate)
    old_pads, new_pads = pads(original), pads(board)
    old_tracks = {uid(t): t for t in original.GetTracks()}
    new_tracks = {uid(t): t for t in board.GetTracks()}
    assert old_tracks.keys() <= new_tracks.keys()
    for key, track in old_tracks.items():
        new = new_tracks[key]
        assert track.GetNetname() == new.GetNetname() and geometry(track) == geometry(new), key
    assert old_pads.keys() == new_pads.keys()
    for key, pad in old_pads.items():
        new = new_pads[key]
        assert (uid(pad), pad.GetPosition(), pad.GetNetname(), pad.GetLayer()) == (
            uid(new), new.GetPosition(), new.GetNetname(), new.GetLayer()), key

    old_planes = {l: plane(original, l) for l in PLANES}
    new_planes = {l: plane(board, l) for l in PLANES}
    lost_planes = {l: p.SHAPE_POLY_SET(old_planes[l]) for l in PLANES}
    for layer in PLANES:
        lost_planes[layer].BooleanSubtract(new_planes[layer])
    losses = []
    new_rail = []
    for key, track in new_tracks.items():
        if isinstance(track, p.PCB_VIA) or track.GetLayer() not in REF:
            continue
        layer = track.GetLayer()
        ref = REF[layer]
        footprint = p.SHAPE_POLY_SET()
        track.TransformShapeToPolygon(footprint, layer, 0, 500, p.ERROR_OUTSIDE)
        if key in old_tracks:
            footprint.BooleanIntersection(lost_planes[ref])
        else:
            footprint.BooleanSubtract(new_planes[ref])
        area = footprint.Area() / 1e12
        if key not in old_tracks:
            new_rail.append({"uuid": key, "layer": board.GetLayerName(layer),
                             "length_mm": p.ToMM(track.GetLength()), "no_reference_mm2": area})
        elif area > 0.000001:
            losses.append({"uuid": key, "net": track.GetNetname(),
                           "layer": board.GetLayerName(layer), "loss_mm2": area})
    new_islands = {}
    for left, right in manifest["verified_pairs"]:
        if left not in new_islands:
            new_islands[left] = island(board, new_pads[left])
        assert uid(new_pads[right]) in new_islands[left], (left, right)
    pending = set(old_pads)
    groups = 0
    by_id = {uid(pad): key for key, pad in old_pads.items()}
    while pending:
        first = min(pending)
        members = {by_id[k] for k in island(original, old_pads[first]) if k in by_id}
        assert {uid(new_pads[k]) for k in members} <= island(board, new_pads[first]), first
        pending.difference_update(members)
        groups += 1
    adjacent = [["U1.1M4", "U1.1K3"], ["C1638.2", "U4.69"], ["U2.T8", "U4.69"],
                ["U2.Y8", "U4.69"], ["U2.B5", "L403.2"], ["U2.G2", "L403.2"],
                ["U2.T2", "L403.2"], ["U2.R8", "L403.2"]]
    for first, last in adjacent:
        assert uid(new_pads[last]) in island(board, new_pads[first]), (first, last)
    source = new_pads["L403.2"]
    closed = {name: uid(new_pads[name]) in island(board, source) for name in targets}
    old_open, new_open = open_nets(baseline), open_nets(drc)
    barrels = [{"uuid": key, "xy_mm": [p.ToMM(v) for v in t.GetPosition()],
                "diameter_mm": p.ToMM(t.GetWidth(p.F_Cu)),
                "drill_mm": p.ToMM(t.GetDrillValue()),
                "unused_layer_mode": int(t.Padstack().UnconnectedLayerMode())}
               for key, t in new_tracks.items() if key not in old_tracks and isinstance(t, p.PCB_VIA)]
    return {"candidate_sha256": sha256(candidate.read_bytes()).hexdigest(),
            "old_open": len(baseline["unconnected_items"]), "new_open": len(drc["unconnected_items"]),
            "net_open_reduced": dict(old_open - new_open),
            "net_open_increased": dict(new_open - old_open),
            "preserved_drc": sum((signatures(baseline) & signatures(drc)).values()),
            "added_drc": list((signatures(drc) - signatures(baseline)).elements()),
            "lost_drc": list((signatures(baseline) - signatures(drc)).elements()),
            "prior_pairs": len(manifest["verified_pairs"]), "preserved_pad_groups": groups,
            "adjacent_pairs": adjacent, "closed_to_l403": closed,
            "new_barrels": barrels,
            "new_tracks": new_rail, "existing_tracks_losing_reference": losses}


if __name__ == "__main__":
    parent, candidate, base, drc, manifest = (Path(arg) for arg in sys.argv[1:6])
    print(json.dumps(inspect(parent, candidate, read(base), read(drc), read(manifest), sys.argv[6:]), indent=2))
