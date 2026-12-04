"""Reproduce the C414 scope and contact checks in a disposable KiCad project."""
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pcbnew as pcb

ROOT = Path(__file__).resolve().parents[5]
HW = ROOT / "hardware/phoenix-g1"
EXP = HW / "migration-rk3562/experiments"
LAYOUT = EXP / "phy-power-parallel"
sys.path.insert(0, str(HW / "tools"))
sys.path.insert(0, str(EXP / "usb-current-selector"))

from drc_regression import introduced, signatures
from rebuild_eth_rxd2_local import apply_geometry, digest, identifier, open_counts, verify_pairs
from route_batch13_pmic_1v8d import loss, net_plane, pad
from verify_layout_delta import check_connectivity, write_combined_layout

SOURCE = "3d71e24cdecfc3f93868930e4fc7d41afb718144"
SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
TARGET = ["C414.1", "U4.44"]
RETURN = [["C414.2", "U4.40"], ["C414.2", "U4.47"]]
LOCAL = RETURN + [["U4.48", "C415.1"], ["C415.2", "U4.47"],
                  ["U4.45", "C424.1"], ["L403.2", "C1646.1"]]


def load(path):
    return json.loads(path.read_text())


def polygon(item, error=pcb.ERROR_INSIDE):
    shape = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, pcb.F_Cu, 0, 200, error)
    return shape


def contact(board, line):
    result = {}
    for um in (0, 18, 19, 20, 25):
        land, track = polygon(pad(board, "U4.44")), polygon(line)
        if um:
            for shape in (land, track):
                shape.Deflate(um * 1000, pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, 200)
        land.BooleanIntersection(track)
        result[um] = land.Area() / 1e12
    return result


def contained(start, end, width):
    radius = width / 2
    return all(60e6 + radius <= x <= 66e6 - radius and
               7e6 + radius <= y <= 12e6 - radius for x, y in (start, end))


def in_scope(track):
    return (track.GetLayer() == pcb.F_Cu and not isinstance(track, pcb.PCB_VIA)
            and contained(track.GetStart(), track.GetEnd(), track.GetWidth()))


def project_files(source, dest):
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(source.with_suffix(suffix), dest.with_suffix(suffix))
    table = source.with_name("fp-lib-table")
    dest.with_name(table.name).write_text(
        table.read_text().replace("${KIPRJMOD}", str(source.parent)))


def drc(path):
    report = path.with_suffix(".json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o",
                    str(report), str(path)], check=True, stdout=sys.stderr)
    return load(report)


def squares(tracks):
    return sum(t.GetLength() / t.GetWidth() for t in tracks if t.GetNetname() == "+3V3_SYS")


def audit(directory, historical):
    cp = load(LAYOUT / "layout-eth-cfg-ext-lcsc.json")
    source = LAYOUT / cp["board"]
    assert digest(source) == cp["sha256"] == SHA
    parent = pcb.LoadBoard(str(source))
    old = {identifier(t): t for t in parent.GetTracks()}
    parent_drc = load(LAYOUT / cp["drc"])
    pairs = cp["verified_pairs"]
    verify_pairs(parent, pairs)
    report = {"parent_sha256": SHA, "parent_layout_pairs": len(pairs),
              "parent_open": len(parent_drc["unconnected_items"]),
              "parent_drc_signatures": sum(signatures(parent_drc).values()), "probes": {}}
    launch_id = next(r["uuid"] for r in historical["added_copper"]
                     if r["start_nm"] == [63842000, 8650000])
    for name in ("historical", "fine", "corridor"):
        geometry = historical.copy()
        if name == "corridor":
            geometry["component_placements"] = [
                r for r in historical["component_placements"] if r["reference"] == "C414"]
            geometry["removed_copper"] = [
                key for key in historical["removed_copper"]
                if old[key].GetNetname() == "+3V3_SYS" and in_scope(old[key])]
            geometry["added_copper"] = [
                r for r in historical["added_copper"]
                if contained(r["start_nm"], r["end_nm"], r["width_nm"])
                and r["net"] != "PMIC_1V8D"]
        board = pcb.LoadBoard(str(source))
        apply_geometry(board, geometry)
        if name == "fine":
            launch = next(t for t in board.GetTracks() if identifier(t) == launch_id)
            launch.SetStart(pcb.VECTOR2I(63839750, 8650000))
        candidate = directory / (name + ".kicad_pcb")
        project_files(source, candidate)
        pcb.ZONE_FILLER(board).Fill(board.Zones())
        pcb.SaveBoard(str(candidate), board)
        board = pcb.LoadBoard(str(candidate))
        tracks = {identifier(t): t for t in board.GetTracks()}
        verify_pairs(board, pairs + [TARGET] + LOCAL)
        native = drc(candidate)
        removals = [old[key] for key in geometry["removed_copper"]]
        additions = [tracks[r["uuid"]] for r in geometry["added_copper"]]
        common = lambda t: max(t.GetStart().x, t.GetEnd().x) <= 64550000
        in1 = net_plane(board, pcb.In1_Cu)
        result = {
            "layout_pairs": len(pairs) + 1,
            "local_pairs": LOCAL,
            "remaining_joins": len(native["unconnected_items"]),
            "removed_open_by_net": dict(open_counts(parent_drc) - open_counts(native)),
            "new_open_by_net": dict(open_counts(native) - open_counts(parent_drc)),
            "new_drc": introduced(parent_drc, native),
            "missing_drc": introduced(native, parent_drc),
            "outside_corridor_removed": sorted(identifier(t) for t in removals if not in_scope(t)),
            "outside_corridor_added": sorted(identifier(t) for t in additions if not in_scope(t)),
            "moved_footprints": [r["reference"] for r in geometry["component_placements"]],
            "overlap_mm2": contact(board, tracks[launch_id]),
            "common_sys_squares_before_after": [
                squares(filter(common, removals)), squares(filter(common, additions))],
            "common_sys_milliohms_at_35um_20C_before_after": [
                squares(filter(common, group)) * 0.4925714285714286
                for group in (removals, additions)],
            "in1_uncovered_added_track_mm2": sum(
                loss(polygon(t, pcb.ERROR_OUTSIDE), in1) for t in additions),
            "planes": {},
        }
        for layer in (pcb.In1_Cu, pcb.In4_Cu):
            before, after = net_plane(parent, layer), net_plane(board, layer)
            result["planes"][board.GetLayerName(layer)] = {
                "lost_mm2": loss(before, after), "gained_mm2": loss(after, before)}
        selector = EXP / "usb-current-selector/phy-joint.kicad_pcb"
        shared = load(LAYOUT / "layout-pmic-image-c468.json")
        shared_path = LAYOUT / shared["board"]
        assert digest(shared_path) == shared["sha256"]
        assert digest(selector) == load(EXP / "usb-current-selector/verification.json")["pcb_sha256"]
        combined = directory / "usb" / candidate.name
        combined.parent.mkdir(exist_ok=True)
        project_files(source, combined)
        write_combined_layout(shared_path, candidate, selector, combined)
        check_connectivity(pcb.LoadBoard(str(combined)), pairs + [TARGET])
        result["usb_pairs"] = 4
        usb_drc = drc(combined)
        result["usb_remaining_joins"] = len(usb_drc["unconnected_items"])
        result["usb_new_drc_vs_parent"] = introduced(parent_drc, usb_drc)
        report["probes"][name] = result

    # Best aligned point on the centerline between the neighboring oval pads.
    # A wider round track increases the minimum endpoint X faster than its radius.
    radius, pad_radius, clearance, pitch = 0.100, 0.075, 0.200, 0.350
    nearest_center = math.sqrt((radius + pad_radius + clearance)**2 - pitch**2)
    report["aligned_round_launch_bound_um_per_contour"] = (
        (pad_radius + radius - nearest_center) * 500)
    return report


if __name__ == "__main__":
    if len(sys.argv) > 1:
        historical = load(Path(sys.argv[1]))
    else:
        path = (LAYOUT / "runs/pwr-1v8a-contact/geometry.json").relative_to(ROOT)
        historical = json.loads(subprocess.check_output(
            ["git", "-C", str(ROOT), "show", f"{SOURCE}:{path}"]))
    with tempfile.TemporaryDirectory(prefix="phoenix-c414-") as directory:
        print(json.dumps(audit(Path(directory), historical), indent=2))
