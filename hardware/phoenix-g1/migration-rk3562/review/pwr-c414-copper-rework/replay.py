"""Replay and verify the C414 delta on private KiCad 10 project copies."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pcbnew as pcb

GND_STUB = "796c1f27-8d96-4a3d-8194-b3edae7f89b1"
GND_VIA = "e6bfce13-fa9b-4e8d-b20f-65e807a4083d"
POWER = [["C414.1", "U4.44"]]
LOCAL = [["C414.2", "U4.40"], ["C414.2", "U4.47"], ["U4.45", "C424.1"],
         ["U4.48", "C415.1"], ["C415.2", "U4.47"]]


def load(path):
    return json.loads(path.read_text())


def polygon(item):
    result = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(result, pcb.F_Cu, 0, 100, pcb.ERROR_INSIDE)
    return result


def overlap(a, b, erosion):
    first, second = polygon(a), polygon(b)
    if erosion:
        for shape in (first, second):
            shape.Deflate(erosion * 1000, pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, 100)
    first.BooleanIntersection(second)
    return first.Area() / 1e12


def fingerprint(report, field):
    return Counter(
        (row["type"], row["severity"],
         tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in row["items"])))
        for row in report[field]
    )


def drc(path):
    output = path.with_suffix(".json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o",
                    str(output), str(path)], check=True, stdout=sys.stderr)
    return load(output)


def project_files(source, dest):
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(source.with_suffix(suffix), dest.with_suffix(suffix))
    table = source.with_name("fp-lib-table")
    dest.with_name(table.name).write_text(
        table.read_text().replace("${KIPRJMOD}", str(source.parent)))


def save(board, path):
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    assert pcb.SaveBoard(str(path), board)
    return pcb.LoadBoard(str(path))


def apply(board, delta, apply_geometry):
    apply_geometry(board, delta)
    extension = delta["land_extension"]
    shape = pcb.SHAPE_POLY_SET()
    shape.NewOutline()
    for x, y in extension["outline_mm"]:
        shape.Append(round(x * 1e6), round(y * 1e6))
    copper = pcb.PCB_SHAPE(board)
    copper.SetShape(pcb.SHAPE_T_POLY)
    copper.SetPolyShape(shape)
    copper.SetFilled(True)
    copper.SetWidth(0)
    copper.SetLayer(pcb.F_Cu)
    copper.SetNetCode(board.GetNetcodeFromNetname(extension["net"]))
    copper.SetUuid(pcb.KIID(extension["uuid"]))
    board.Add(copper)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, help="new directory for private copies")
    parser.add_argument("--hardware", type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir(parents=True)
    hardware = (args.hardware or Path(__file__).resolve().parents[3]).resolve()
    experiments = hardware / "migration-rk3562/experiments"
    layout = experiments / "phy-power-parallel"
    selector = experiments / "usb-current-selector"
    sys.path[:0] = [str(hardware / "tools"), str(selector)]

    from audit_mount_component_reservations import screen
    from rebuild_eth_rxd2_local import digest, identifier, open_counts, verify_pairs, apply_geometry
    from route_batch13_pmic_1v8d import loss, net_plane, pad
    from verify_layout_delta import check_connectivity, write_combined_layout

    delta = load(Path(__file__).with_name("delta.json"))
    manifest = load(layout / "layout-eth-cfg-ext-lcsc.json")
    source = layout / manifest["board"]
    assert digest(source) == manifest["sha256"] == delta["parent_sha256"]
    baseline = load(layout / manifest["drc"])
    pairs = manifest["verified_pairs"]
    parent = pcb.LoadBoard(str(source))
    old = {identifier(t): t for t in parent.GetTracks()}
    for key in delta["removed_copper"]:
        track = old[key]
        assert track.GetLayer() == pcb.F_Cu and not isinstance(track, pcb.PCB_VIA)
        if key == GND_STUB:
            assert track.GetNetname() == "GND"
            assert tuple(track.GetStart()) == (87980000, 33000000)
            continue
        assert track.GetNetname() == "+3V3_SYS"
        radius = track.GetWidth() / 2
        for x, y in (track.GetStart(), track.GetEnd()):
            assert 60e6 + radius <= x <= 66e6 - radius
            assert 7e6 + radius <= y <= 12e6 - radius

    candidate = work / source.name
    project_files(source, candidate)
    shutil.copyfile(source, candidate)
    board = pcb.LoadBoard(str(candidate))
    apply(board, delta, apply_geometry)
    board = save(board, candidate)
    tracks = {identifier(t): t for t in board.GetTracks()}
    added = [tracks[t["uuid"]] for t in delta["added_copper"]]
    removed = [old[key] for key in delta["removed_copper"]]
    assert set(tracks) == set(old).difference(delta["removed_copper"]).union(map(identifier, added))
    assert tracks[GND_VIA].GetPosition() == old[GND_VIA].GetPosition()
    for track in added:
        radius = track.GetWidth() / 2
        assert track.GetLayer() == pcb.F_Cu
        for x, y in (track.GetStart(), track.GetEnd()):
            assert 60e6 + radius <= x <= 66e6 - radius
            assert 7e6 + radius <= y <= 12e6 - radius

    verify_pairs(board, pairs + POWER + LOCAL)
    native = drc(candidate)
    assert fingerprint(native, "violations") == fingerprint(baseline, "violations")
    assert len(baseline["unconnected_items"]) == 289
    assert len(native["unconnected_items"]) == 288
    assert open_counts(baseline) - open_counts(native) == {"PMIC_1V8A": 1}
    assert not (open_counts(native) - open_counts(baseline))

    patch = next(s for s in board.GetDrawings() if identifier(s) == delta["land_extension"]["uuid"])
    launch = tracks["3cf8e7ce-da80-469f-a5e3-9a38c2eeb5ff"]
    ground = tracks["5f4dd49f-fefc-4247-b060-7b96e7ea8e33"]
    power_tail = tracks["680cf7b8-37f5-4f14-927e-ef2ce8fc1190"]
    power_main = tracks["ef88112c-0b7b-4ff7-afc2-61d4a92dc99b"]
    ground_neck = tracks["62d78ced-8f66-45a9-aeeb-0f8800db3658"]
    ground_tail = tracks["bd5e0724-f825-43ed-adc9-53f9fcf66dde"]
    chains = {
        "PMIC_1V8A": [pad(board, "U4.44"), patch, launch, power_main,
                      power_tail, pad(board, "C414.1")],
        "GND": [pad(board, "U4.40"), ground_neck, ground, ground_tail, pad(board, "C414.2")],
    }
    contacts = {net: {
        erosion: [overlap(a, b, erosion) for a, b in zip(items, items[1:])]
        for erosion in (0, 20, 25)} for net, items in chains.items()}
    assert all(value > 0 for net in contacts.values() for row in net.values() for value in row)

    planes = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        before, after = net_plane(parent, layer), net_plane(board, layer)
        planes[board.GetLayerName(layer)] = {
            "lost_mm2": loss(before, after), "gained_mm2": loss(after, before)}
    assert all(value == 0 for row in planes.values() for value in row.values())
    reservations = lambda b: {(row["reservation"], row["ref"]) for row in screen(b)}
    new_mechanical = sorted(reservations(board) - reservations(parent))
    assert not new_mechanical

    squares = lambda items: sum(t.GetLength() / t.GetWidth() for t in items
                                if t.GetNetname() == "+3V3_SYS")
    # Include the common section through the unchanged tee at (64.55, 7.90).
    common = lambda items: [t for t in items if max(t.GetStart().x, t.GetEnd().x) <= 64550000]
    sys_squares = [squares(common(items)) for items in (removed, added)]

    usb_manifest = load(selector / "verification.json")
    usb_parent = load(layout / "layout-pmic-image-c468.json")
    shared = layout / usb_parent["board"]
    selector_board = selector / source.name
    assert digest(shared) == usb_parent["sha256"] == usb_manifest["parent"]
    assert digest(selector_board) == usb_manifest["pcb_sha256"]
    usb = work / "usb" / source.name
    usb.parent.mkdir()
    project_files(source, usb)
    write_combined_layout(shared, source, selector_board, usb)
    combined = pcb.LoadBoard(str(usb))
    apply(combined, delta, apply_geometry)
    combined = save(combined, usb)
    check_connectivity(combined, pairs + POWER + LOCAL)
    usb_drc = drc(usb)
    assert fingerprint(usb_drc, "violations") == fingerprint(baseline, "violations")
    assert len(usb_drc["unconnected_items"]) == 288
    assert digest(source) == delta["parent_sha256"]

    cut_board = pcb.LoadBoard(str(candidate))
    cut_patch = next(s for s in cut_board.GetDrawings() if identifier(s) == identifier(patch))
    cut_board.Remove(cut_patch)
    verify_pairs(cut_board, pairs + LOCAL)
    try:
        verify_pairs(cut_board, POWER)
    except AssertionError:
        pass
    else:
        raise AssertionError("Removing the extension must open C414.1–U4.44")

    print(json.dumps({
        "kicad": pcb.Version(),
        "parent_sha256": digest(source),
        "candidate_sha256": digest(candidate),
        "usb_sha256": digest(usb),
        "opens_parent_candidate_usb": [289, 288, 288],
        "drc_equal_by_uuid_and_position": len(baseline["violations"]),
        "inherited_layout_pairs": len(pairs),
        "target_pairs": POWER,
        "local_pairs": LOCAL,
        "usb_pairs": 4,
        "cut_reopens_target": True,
        "contact_overlap_mm2": contacts,
        "plane_delta": planes,
        "in1_uncovered_mm2": {identifier(t): loss(polygon(t), net_plane(board, pcb.In1_Cu))
                             for t in [*added, patch]},
        "sys_common_squares_before_after": sys_squares,
        "sys_common_milliohms_35um_20C_before_after": [v * (17.24 / 35) for v in sys_squares],
        "new_mechanical_reservations": new_mechanical,
    }, indent=2))


if __name__ == "__main__":
    main()
