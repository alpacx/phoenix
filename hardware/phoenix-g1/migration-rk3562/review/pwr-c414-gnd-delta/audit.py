"""Read saved KiCad 10.0.7 boards and inspect the C414 contacts without saving."""
import hashlib
import json
import math
import sys
import tempfile
from pathlib import Path
from shutil import copyfile

import pcbnew as pcb

PARENT = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
STUB = "796c1f27-8d96-4a3d-8194-b3edae7f89b1"
VIA = "e6bfce13-fa9b-4e8d-b20f-65e807a4083d"
CHAIN = [
    "bd5e0724-f825-43ed-adc9-53f9fcf66dde",
    "5f4dd49f-fefc-4247-b060-7b96e7ea8e33",
    "07519239-233d-4603-912d-c9badb0ec5f7",
]
LAUNCH = "3cf8e7ce-da80-469f-a5e3-9a38c2eeb5ff"


def uid(item):
    return item.m_Uuid.AsString()


def xy(point):
    return [point.x / 1e6, point.y / 1e6]


def polygon(item, layer=pcb.F_Cu):
    shape = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, layer, 0, 200, pcb.ERROR_INSIDE)
    return shape


def overlap(a, b, layer=pcb.F_Cu, erosion_um=0):
    first, second = polygon(a, layer), polygon(b, layer)
    if erosion_um:
        for shape in (first, second):
            shape.Deflate(erosion_um * 1000, pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, 200)
    first.BooleanIntersection(second)
    return round(first.Area() / 1e12, 12)


def record(item):
    if isinstance(item, pcb.PAD):
        return dict(uuid=uid(item), ref=item.GetParentFootprint().GetReference(),
                    pad=item.GetNumber(), at_mm=xy(item.GetPosition()),
                    size_mm=xy(item.GetSize()), net=item.GetNetname())
    if isinstance(item, pcb.PCB_VIA):
        return dict(uuid=uid(item), at_mm=xy(item.GetPosition()), net=item.GetNetname(),
                    diameter_mm=item.GetWidth(pcb.F_Cu) / 1e6, drill_mm=item.GetDrillValue() / 1e6)
    return dict(uuid=uid(item), start_mm=xy(item.GetStart()), end_mm=xy(item.GetEnd()),
                width_mm=item.GetWidth() / 1e6, net=item.GetNetname())


def audit(path):
    board = pcb.LoadBoard(str(path))
    board.BuildConnectivity()
    tracks = {uid(t): t for t in board.GetTracks()}
    pads = [p for f in board.GetFootprints() for p in f.Pads()]
    c1, c2, u40, u43, u44, u45 = [
        next(p for p in pads if p.GetParentFootprint().GetReference() == ref
             and p.GetNumber() == number)
        for ref, number in (("C414", "1"), ("C414", "2"), ("U4", "40"),
                            ("U4", "43"), ("U4", "44"), ("U4", "45"))
    ]
    via = tracks[VIA]
    old = tracks.get(STUB)
    def front_ground_neighbors(item):
        return sorted(
            (other for other in [*tracks.values(), *pads]
             if uid(other) != uid(item) and other.GetNetname() == "GND"
             and other.IsOnLayer(pcb.F_Cu) and overlap(item, other) > 0),
            key=uid,
        )

    stub_neighbors = front_ground_neighbors(old) if old else []
    via_planes = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        entries = {}
        for zone in board.Zones():
            if zone.GetIsRuleArea() or zone.GetNetname() != "GND" or not zone.IsOnLayer(layer):
                continue
            copper = polygon(via, layer)
            copper.BooleanIntersection(zone.GetFilledPolysList(layer))
            if copper.Area() > 0:
                entries[uid(zone)] = round(copper.Area() / 1e12, 9)
        via_planes[board.GetLayerName(layer)] = entries

    chain = [tracks.get(key) for key in CHAIN]
    contacts = None
    if all(chain):
        objects = [c2, *chain[:2], u40, chain[2]]
        contacts = [overlap(a, b) for a, b in zip(objects, objects[1:])]
        assert all(contacts), contacts
    launch = tracks.get(LAUNCH)
    def connected(a, b):
        return uid(b) in {uid(item) for item in board.GetConnectivity().GetConnectedItems(a)}

    return dict(
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        pads=[record(p) for p in (c1, c2, u40, u43, u44, u45)],
        u44_shape="oval" if u44.GetShape() == pcb.PAD_SHAPE_OVAL else "other",
        stub=record(old) if old else None, stub_front_gnd_neighbors=[uid(item) for item in stub_neighbors],
        via=record(via), via_gnd_plane_overlap_mm2=via_planes,
        local_chain=[record(t) for t in chain if t],
        local_chain_overlap_mm2=contacts,
        u40_inside_escape_neighbors=[record(item) for item in front_ground_neighbors(chain[2])],
        return_connected=connected(c2, u40), rail_connected=connected(c1, u44),
        launch=record(launch) if launch else None,
        launch_contact_mm2={um: overlap(u44, launch, erosion_um=um)
                            for um in (0, 19, 20, 25)} if launch else None,
    )


def main(inputs):
    project = json.loads(Path(inputs[0]).with_suffix(".kicad_pro").read_text())
    clearance = next(row["clearance"] for row in project["net_settings"]["classes"]
                     if row["name"] == "Default")
    assert clearance == 0.2
    with tempfile.TemporaryDirectory(prefix="c414-gnd-delta-") as directory:
        reports = {}
        for name, source in zip(("parent", "historical", "fine", "corridor"), inputs, strict=True):
            copy = Path(directory) / (name + ".kicad_pcb")
            copyfile(source, copy)
            reports[name] = audit(copy)
    parent, historical, fine, corridor = reports.values()
    assert parent["sha256"] == PARENT
    assert all(r["u44_shape"] == "oval" for r in reports.values())
    assert all(r["via_gnd_plane_overlap_mm2"] == parent["via_gnd_plane_overlap_mm2"]
               for r in reports.values())
    assert all(parent["via_gnd_plane_overlap_mm2"].values())
    assert parent["stub_front_gnd_neighbors"] == sorted([parent["pads"][1]["uuid"], VIA])
    assert corridor["stub_front_gnd_neighbors"] == [VIA]
    assert all(r["return_connected"] for r in reports.values())
    assert not parent["rail_connected"]
    assert all(r["rail_connected"] for r in (historical, fine, corridor))
    assert all(r["launch_contact_mm2"][25] == 0 for r in (historical, fine, corridor))
    assert all(r["local_chain_overlap_mm2"] for r in (historical, fine, corridor))
    assert historical["stub"] is None and fine["stub"] is None

    _, _, _, upper, target, lower = parent["pads"]
    x, y = target["at_mm"]
    upper_y, lower_y = sorted([upper["at_mm"][1], lower["at_mm"][1]])
    pitch = min(y - upper_y, lower_y - y)
    length, thickness = target["size_mm"]
    cap_x = x + (length - thickness) / 2
    radius = thickness / 2
    track_radius = historical["launch"]["width_mm"] / 2
    distance = math.sqrt((radius + track_radius + clearance)**2 - pitch**2)
    reports["east_round_launch"] = {
        "clearance_mm": clearance, "pitch_mm": round(pitch, 6),
        "east_cap_center_mm": [round(cap_x, 6), y],
        "earliest_endpoint_x_mm": round(cap_x + distance, 9),
        "latest_endpoint_x_at_25um_for_tangency_mm": round(cap_x + radius + track_radius - .050, 9),
        "shortfall_at_25um_mm": round(distance - radius - track_radius + .050, 9),
        "erosion_bound_um_per_contour": round(500 * (radius + track_radius - distance), 9),
    }
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
