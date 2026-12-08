"""Rebuild the reserved C1613 corridor with KiCad 10.0.7 in a private tree."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

ROOT = Path(sys.argv[1]).resolve()
HARDWARE = ROOT / "hardware/phoenix-g1"
EXPERIMENTS = HARDWARE / "migration-rk3562/experiments"
LAYOUT = EXPERIMENTS / "phy-power-parallel"
PARENT = LAYOUT / "runs/eth-cfg-ext-lcsc"
BOARD = "phy-joint.kicad_pcb"
SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
TAIL = "42e93018-f870-488f-a7b6-9c3fdad2048d"
MAC = "a683aaed-8833-4014-b8bb-21ad98c3b15c"
SELECTOR = EXPERIMENTS / "usb-current-selector"
sys.path.insert(0, str(SELECTOR))
from verify_layout_delta import records

POSES = {
    "nominale": (68.45, 13.20, 0.50, 0.60),
    "centrata": (68.40, 13.20, 0.50, 0.50),
    "limite-ovest": (68.325, 13.20, 0.50, 0.50),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def uid(item):
    return item.m_Uuid.AsString()


def point(x, y):
    return pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y))


def xy(position):
    return [pcb.ToMM(position.x), pcb.ToMM(position.y)]


def pad(board, ref, number):
    return board.FindFootprintByReference(ref).FindPadByNumber(number)


def group(board, item, kind=pcb.PAD):
    return {uid(other) for other in board.GetConnectivity().GetConnectedItems(item)
            if isinstance(other, kind)}


def drc(directory, refill=False):
    flags = ["--refill-zones", "--save-board"] if refill else []
    output = directory / ("refill.json" if refill else "drc.json")
    subprocess.run(["kicad-cli", "pcb", "drc", *flags, "--format", "json",
                    "-o", str(output), str(directory / BOARD)], check=True)
    return json.loads(output.read_text())


def build(name):
    x, y, positive, ground = POSES[name]
    source = PARENT / BOARD
    assert digest(source) == SHA
    before = source.read_text()
    board = pcb.LoadBoard(str(source))
    board.BuildConnectivity()
    cap = board.FindFootprintByReference("C1613")
    old_pad = cap.FindPadByNumber("2")
    tail, = [item for item in board.GetTracks() if uid(item) == TAIL]
    old_via, = [item for item in board.GetTracks()
                if isinstance(item, pcb.PCB_VIA) and item.GetPosition() == point(28.95, 32)]
    new_via, = [item for item in board.GetTracks()
                if isinstance(item, pcb.PCB_VIA) and item.GetPosition() == point(69.20, 14.15)]
    old_ground = group(board, old_via) - {uid(old_pad)}
    assert old_ground and group(board, old_pad) == old_ground | {uid(old_pad)}
    assert tail.GetLayer() == pcb.B_Cu and tail.GetNetname() == "GND"
    assert {tuple(xy(tail.GetStart())), tuple(xy(tail.GetEnd()))} == {
        tuple(xy(old_pad.GetPosition())), tuple(xy(old_via.GetPosition()))}
    assert not group(board, cap.FindPadByNumber("1")) - {uid(cap.FindPadByNumber("1"))}
    board.Remove(tail)
    board.BuildConnectivity()
    assert group(board, old_via) == old_ground
    assert not group(board, old_pad) - {uid(old_pad)}

    cap.Flip(cap.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
    cap.SetOrientationDegrees(-90)
    cap.SetPosition(point(x, y))
    cap.BuildCourtyardCaches()
    box = cap.GetCourtyard(pcb.F_Cu).BBox()
    left, top = xy(box.GetOrigin())
    right, bottom = xy(box.GetEnd())
    assert 67.30 <= left <= right <= 69.65 and 11.35 <= top <= bottom <= 15.10
    assert xy(cap.FindPadByNumber("1").GetPosition()) == [x, round(y - 0.95, 6)], xy(cap.FindPadByNumber("1").GetPosition())
    added = {}
    geometry = {}
    for number, net, end, width in (
        ("1", "VDD_LOGIC", point(68.40, 11.70), positive),
        ("2", "GND", new_via.GetPosition(), ground),
    ):
        terminal = cap.FindPadByNumber(number)
        assert terminal.GetNetname() == net
        track = pcb.PCB_TRACK(board)
        track.SetLayer(pcb.F_Cu)
        track.SetStart(terminal.GetPosition())
        track.SetEnd(end)
        track.SetWidth(pcb.FromMM(width))
        track.SetNetCode(terminal.GetNetCode())
        board.Add(track)
        stable = str(uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/C1613/{name}/{number}"))
        added[uid(track)] = stable
        geometry[number] = {"uuid": stable, "net": net, "start": xy(track.GetStart()),
                            "end": xy(end), "width_mm": width,
                            "length_mm": pcb.ToMM(track.GetLength())}

    directory = LAYOUT / "runs" / ("vdd-logic-" + name)
    directory.mkdir()
    for filename in ("phy-joint.kicad_pro", "phy-joint.kicad_dru", "fp-lib-table"):
        shutil.copyfile(PARENT / filename, directory / filename)
    target = directory / BOARD
    assert pcb.SaveBoard(str(target), board)
    original, emitted = records(before), records(target.read_text())
    output = before.replace(original[TAIL], "").replace(original[uid(cap)], emitted[uid(cap)])
    index = output.rindex(")")
    output = output[:index] + "".join(emitted[key].replace(key, stable)
                                      for key, stable in added.items()) + output[index:]
    target.write_text(output)
    drc(directory, refill=True)
    report = drc(directory)
    after = records(target.read_text())
    assert original.keys() - after.keys() == {TAIL}
    assert after.keys() - original.keys() == set(added.values())
    assert {key for key in original.keys() & after.keys()
            if original[key] != after[key]} == {uid(cap)}
    assert original[MAC] == after[MAC]
    return directory, report, geometry, old_ground, uid(old_via), uid(new_via)


def signatures(drc_report):
    return Counter((entry["type"], entry["severity"],
                    tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"])
                                 for i in entry["items"])))
                   for entry in drc_report["violations"])


def openings(drc_report):
    return Counter(re.search(r"\[([^]]+)\]", e["items"][0]["description"])[1]
                   for e in drc_report["unconnected_items"])


def ground_plane(board, layer):
    shape = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            shape.BooleanAdd(zone.GetFilledPolysList(layer))
    return shape


def shape_difference(a, b):
    difference = pcb.SHAPE_POLY_SET(a)
    difference.BooleanSubtract(b)
    return difference.Area() / 1e12


def courtyard(board, ref):
    fp = board.FindFootprintByReference(ref)
    fp.BuildCourtyardCaches()
    outline = fp.GetCourtyard(pcb.F_Cu).Outline(0)
    return [xy(outline.CPoint(i)) for i in range(outline.PointCount())]


def static_board(path):
    text = path.read_text()
    for record in records(text).values():
        text = text.replace(record, "", 1)
    fills = r"^\t\t\(filled_polygon\b[^\n]*\n.*?^\t\t\)\n"
    assert set(re.findall(r'\(filled_polygon\s+\(layer "([^"]+)"\)', text)) == {
        "In1.Cu", "In4.Cu"}
    return re.sub(fills, "", text, flags=re.M | re.S)


def audit(name, directory, report, geometry, old_ground, old_via_id, new_via_id):
    source, target = PARENT / BOARD, directory / BOARD
    assert static_board(source) == static_board(target)
    old, board = [pcb.LoadBoard(str(path)) for path in (source, target)]
    board.BuildConnectivity()
    old.BuildConnectivity()
    before = json.loads((PARENT / "drc.json").read_text())
    a, b = signatures(before), signatures(report)
    assert sum(a.values()) == 121 and not a - b
    assert openings(before) - openings(report) == {"VDD_LOGIC": 1}
    assert not openings(report) - openings(before)
    assert not any(e["type"] in {"shorting_items", "clearance"} for e in report["violations"])
    tracks = {uid(t): t for t in board.GetTracks()}
    gnd = pad(board, "C1613", "2")
    assert group(board, tracks[old_via_id]) - {uid(gnd)} == old_ground
    assert group(board, tracks[new_via_id]) == group(board, gnd)
    assert old_ground < group(board, gnd)

    manifest = json.loads((LAYOUT / "layout-eth-cfg-ext-lcsc.json").read_text())
    assert len(manifest["verified_pairs"]) == 917
    for first, second in manifest["verified_pairs"]:
        assert uid(pad(board, *second.split("."))) in group(board, pad(board, *first.split(".")))
    source_pairs = [["C1613.1", "L401.2"], ["C431.1", "L401.2"], ["C441.1", "L401.2"]]
    for first, second in source_pairs:
        assert uid(pad(board, *second.split("."))) in group(board, pad(board, *first.split(".")))
    ignored = {uid(pad(board, "C1613", n)) for n in ("1", "2")}
    for footprint in old.GetFootprints():
        for terminal in footprint.Pads():
            if uid(terminal) in ignored:
                continue
            current = board.FindFootprintByReference(footprint.GetReference())
            matching, = [p for p in current.Pads() if uid(p) == uid(terminal)]
            assert group(old, terminal) - ignored == group(board, matching) - ignored

    plane = {}
    route = pcb.SHAPE_POLY_SET()
    for number in ("1", "2"):
        shape = pcb.SHAPE_POLY_SET()
        track = tracks[geometry[number]["uuid"]]
        track.TransformShapeToPolygon(shape, pcb.F_Cu, 0, 500, pcb.ERROR_OUTSIDE)
        box = shape.BBox()
        left, top = xy(box.GetOrigin())
        right, bottom = xy(box.GetEnd())
        assert 67.30 <= left <= right <= 69.65 and 11.35 <= top <= bottom <= 15.10
        route.BooleanAdd(shape)
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        previous, current = [ground_plane(item, layer) for item in (old, board)]
        plane[board.GetLayerName(layer)] = {
            "gain_mm2": shape_difference(current, previous),
            "loss_mm2": shape_difference(previous, current),
            "new_tracks_uncovered_mm2": shape_difference(route, current),
        }

    cuts = {}
    for number, peer in (("1", pad(board, "L401", "2")), ("2", tracks[new_via_id])):
        broken = pcb.LoadBoard(str(target))
        segment, = [t for t in broken.GetTracks() if uid(t) == geometry[number]["uuid"]]
        broken.Remove(segment)
        broken.BuildConnectivity()
        terminal = pad(broken, "C1613", number)
        cuts[number] = {"target_still_connected":
                        uid(peer) in group(broken, terminal, pcb.BOARD_CONNECTED_ITEM)}
        other = "2" if number == "1" else "1"
        other_peer = tracks[new_via_id] if other == "2" else pad(board, "L401", "2")
        assert uid(other_peer) in group(broken, pad(broken, "C1613", other),
                                       pcb.BOARD_CONNECTED_ITEM)

    cap = courtyard(board, "C1613")
    jack = courtyard(board, "J2")
    jack_left = min(x for x, _ in jack)
    assert set(map(tuple, jack)) == {(x, y) for x in {x for x, _ in jack}
                                   for y in {y for _, y in jack}}
    assert min(y for _, y in jack) <= 11.35 and max(y for _, y in jack) >= 15.10
    assert max(x for x, _ in jack) >= 69.65
    minimum_width = min(max(p[i] for p in cap) - min(p[i] for p in cap) for i in (0, 1))
    available_width = jack_left - 67.30
    assert minimum_width > available_width

    checkpoint = LAYOUT / ("layout-vdd-logic-" + name + ".json")
    manifest.update(board=str(target.relative_to(LAYOUT)), sha256=digest(target),
                    remaining_minimum_joins=288)
    checkpoint.write_text(json.dumps(manifest))
    table = SELECTOR / "fp-lib-table"
    table.write_text(re.sub(r"/Users/[^/]+/Documents/Phoenix/hardware/",
                            str(ROOT / "hardware") + "/", table.read_text()))
    usb = directory / "usb.json"
    subprocess.run([sys.executable, str(SELECTOR / "verify_layout_delta.py"),
                    str(checkpoint), "--output", str(usb)], check=True)
    usb_report = json.loads(usb.read_text())
    return {
        "parent_sha256": SHA,
        "candidate_sha256": digest(target),
        "removed": TAIL,
        "moved": {"ref": "C1613", "uuid": uid(board.FindFootprintByReference("C1613")),
                  "from": {"layer": "B.Cu", "center_mm": [30.75, 31.50]},
                  "to": {"layer": "F.Cu", "center_mm": list(POSES[name][:2]),
                         "angle_deg": -90}},
        "individual_track_cuts": cuts,
        "added": geometry,
        "source_pairs": source_pairs,
        "ground_vias_preserved": {"old": old_via_id, "new": new_via_id},
        "old_ground_pads_preserved": len(old_ground),
        "new_ground_pads": len(group(board, gnd)),
        "previous_pad_groups_preserved": True,
        "open_joins": [len(before["unconnected_items"]), len(report["unconnected_items"])],
        "open_nets": [len(openings(before)), len(openings(report))],
        "drc_preserved_uuid_xy": sum((a & b).values()),
        "new_drc": list((b - a).elements()),
        "planes": plane,
        "C1613_courtyard_mm": cap,
        "J2_courtyard_mm": jack,
        "available_width_mm": round(available_width, 3),
        "minimum_courtyard_projection_mm": round(minimum_width, 3),
        "usb": {key: usb_report[key] for key in ("validated_layout_pairs",
                "validated_selector_pairs", "remaining_minimum_joins", "introduced_drc")},
        "eligible_net_closures": 0,
    }


if __name__ == "__main__":
    pose = sys.argv[2]
    result = audit(pose, *build(pose))
    (ROOT / ("verification-" + pose + ".json")).write_text(json.dumps(result, indent=2) + "\n")
