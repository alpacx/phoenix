"""Verify the frozen PMIC bypass and replay its copper with KiCad Python."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import pcbnew as pcb

RUN = Path(__file__).resolve().parent
LAYOUT = RUN.parents[1]
sys.path.insert(0, str(RUN.parents[4] / "tools"))

from audit_mount_component_reservations import screen
from drc_regression import signatures
from make_join_checkpoint import copper
from pcb_preservation import verify_preservation
from rebuild_eth_rxd2_local import CLI, apply_geometry, digest, identifier, open_counts, verify_pairs
from route_batch13_pmic_1v8d import loss, net_plane, pad


TARGET = ["U4.44", "C414.1"]
LOCAL = [
    ["C414.2", "U4.40"], ["C414.2", "U4.47"],
    ["U4.48", "C415.1"], ["C415.2", "U4.47"], ["U4.45", "C424.1"],
    ["L403.2", "C1646.1"],
]


def polygon(item, error):
    shape = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, pcb.F_Cu, 0, 200, error)
    return shape


def merged(items, error):
    shape = pcb.SHAPE_POLY_SET()
    for item in items:
        shape.BooleanAdd(polygon(item, error))
    return shape


def verify():
    geometry = json.loads((RUN / "geometry.json").read_text())
    parent_path = LAYOUT / geometry["parent_checkpoint"]
    parent = json.loads(parent_path.read_text())
    source = LAYOUT / parent["board"]
    target = RUN / source.name
    assert digest(source) == geometry["parent_sha256"] == parent["sha256"]
    before = json.loads((LAYOUT / parent["drc"]).read_text())
    native = json.loads((RUN / "drc.json").read_text())

    original = pcb.LoadBoard(str(source))
    saved = pcb.LoadBoard(str(target))
    replay = pcb.LoadBoard(str(source))
    removed_handles = apply_geometry(replay, geometry)
    assert len(removed_handles) == len(geometry["removed_copper"])
    pcb.ZONE_FILLER(replay).Fill(replay.Zones())
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        for extension in (".kicad_pro", ".kicad_dru"):
            shutil.copy2(target.with_suffix(extension), root / target.with_suffix(extension).name)
        libraries = (RUN / "fp-lib-table").read_text()
        (root / "fp-lib-table").write_text(libraries.replace("${KIPRJMOD}", str(RUN)))
        replay_path = root / target.name
        pcb.SaveBoard(str(replay_path), replay)
        replay_drc = root / "drc.json"
        subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o",
                        str(replay_drc), str(replay_path)], check=True)
        reproduced = pcb.LoadBoard(str(replay_path))
        replay_check = json.loads(replay_drc.read_text())
        assert signatures(before) == signatures(native) == signatures(replay_check)
        assert open_counts(native) == open_counts(replay_check)
        assert copper(reproduced) == copper(saved)
        verify_pairs(reproduced, parent["verified_pairs"] + [TARGET] + LOCAL)

    assert dict(open_counts(before) - open_counts(native)) == geometry["open_delta"]
    assert not open_counts(native) - open_counts(before)
    assert len(native["unconnected_items"]) == parent["remaining_minimum_joins"] - 1
    preservation = verify_preservation(original, saved, replaced_copper=geometry["removed_copper"])
    verify_pairs(saved, parent["verified_pairs"] + [TARGET] + LOCAL)
    collisions = lambda board: {(entry["reservation"], entry["ref"]) for entry in screen(board)}
    assert collisions(original) == collisions(saved)
    planes = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        old_plane, new_plane = net_plane(original, layer), net_plane(saved, layer)
        planes[saved.GetLayerName(layer)] = {
            "lost_mm2": loss(old_plane, new_plane), "gained_mm2": loss(new_plane, old_plane),
        }
    assert all(max(v.values()) < 1e-6 for v in planes.values())

    incoming = {identifier(t): t for t in original.GetTracks()}
    outgoing = {identifier(t): t for t in saved.GetTracks()}
    additions = [outgoing[row["uuid"]] for row in geometry["added_copper"]]
    removals = [incoming[key] for key in geometry["removed_copper"]]
    assert all(t.GetLayer() == pcb.F_Cu and not isinstance(t, pcb.PCB_VIA) for t in additions)
    overlap, uncovered, lengths = {}, {}, {}
    labels = {"PMIC_1V8A": TARGET, "PMIC_1V8D": ["U4.48", "C415.1"],
              "GND": ["U4.40", "C414.2", "C415.2"], "+3V3_SYS": ["U4.45", "C424.1"]}
    for net, terminals in labels.items():
        traces = [t for t in additions if t.GetNetname() == net]
        covered = merged(traces, pcb.ERROR_INSIDE)
        for label in terminals:
            land = polygon(pad(saved, label), pcb.ERROR_INSIDE)
            land.BooleanIntersection(covered)
            overlap[label] = land.Area() / 1e12
        uncovered[net] = loss(merged(traces, pcb.ERROR_OUTSIDE), net_plane(saved, pcb.In1_Cu))
        lengths[net] = sum(pcb.ToMM(t.GetLength()) for t in traces)
    assert all(area > 0 for area in overlap.values())
    assert max(uncovered.values()) < 1e-6

    def squares(tracks):
        return sum(t.GetLength() / t.GetWidth() for t in tracks if t.GetNetname() == "+3V3_SYS")

    def common_branch(tracks):
        junction_x = pcb.FromMM(64.55)
        return [t for t in tracks if max(t.GetStart().x, t.GetEnd().x) <= junction_x]

    l403_overlap = []
    for board in (original, saved):
        output = pad(board, "L403.2")
        traces = board.GetConnectivity().GetConnectedTracks(output)
        assert all(t.GetLayer() == pcb.F_Cu for t in traces)
        land = polygon(output, pcb.ERROR_INSIDE)
        land.BooleanIntersection(merged(traces, pcb.ERROR_INSIDE))
        l403_overlap.append(land.Area() / 1e12)
    assert min(l403_overlap) > 0
    launch = next(t for t in additions if t.GetNetname() == "PMIC_1V8A"
                  and t.GetStart().x == pcb.FromMM(63.842))
    sensitivity = {}
    for micrometers in (0, 5, 10, 12, 13, 15, 16, 17, 18, 19, 20):
        land = polygon(pad(saved, "U4.44"), pcb.ERROR_INSIDE)
        trace = polygon(launch, pcb.ERROR_INSIDE)
        if micrometers:
            for shape in (land, trace):
                shape.Deflate(micrometers * 1000, pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, 200)
        land.BooleanIntersection(trace)
        sensitivity[micrometers] = land.Area() / 1e12
    assert sensitivity[15] > 0 and sensitivity[20] == 0
    assert squares(common_branch(additions)) <= squares(common_branch(removals))
    electrical = {"land_and_trace_erosion_um_each_to_overlap_mm2": sensitivity,
                  "squares_to_c424_before_after": [squares(removals), squares(additions)],
                  "changed_common_branch_squares_before_after": [
                      squares(common_branch(removals)), squares(common_branch(additions))],
                  "l403_output_pad_overlap_mm2_before_after": l403_overlap,
                  "changed_front_length_mm_by_net": lengths,
                  "scope": "Geometria CAD. Servono verifiche di carico, transitori e fabbricazione."}
    report = {"sha256": digest(target), "parent_sha256": digest(source),
              "preservation": preservation, "layout_pairs": len(parent["verified_pairs"]) + 1,
              "native_drc_signatures_unchanged": True, "replay_copper_identical": True,
              "local_pairs": [TARGET] + LOCAL, "planes": planes,
              "new_track_projection_without_in1_mm2": uncovered,
              "conservative_land_overlap_mm2": overlap, "electrical_geometry": electrical}
    report_path = RUN / "verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    checkpoint = {
        "board": str(target.relative_to(LAYOUT)), "drc": str((RUN / "drc.json").relative_to(LAYOUT)),
        "verification": str(report_path.relative_to(LAYOUT)), "sha256": report["sha256"],
        "parent_checkpoint": parent_path.name, "parent_sha256": parent["sha256"],
        "remaining_minimum_joins": len(native["unconnected_items"]),
        "parent_remaining_minimum_joins": parent["remaining_minimum_joins"],
        "open_nets": len(open_counts(native)), "drc_counts": parent["drc_counts"],
        "new_drc": [], "assembly_ready": False,
        "closed_joins": [{"net": "PMIC_1V8A", "pads": TARGET, "width_mm": 0.2,
                          "length_mm": lengths["PMIC_1V8A"], "layers": ["F.Cu"]}],
        "verified_pairs": parent["verified_pairs"] + [TARGET],
    }
    (LAYOUT / "layout-pwr-1v8a-contact.json").write_text(json.dumps(checkpoint, indent=2) + "\n")


if __name__ == "__main__":
    verify()
