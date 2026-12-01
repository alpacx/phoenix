"""Rebuild the VCCQ copper delta and verify native DRC, continuity and return planes."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
TOOLS = REVIEW.parents[2] / "tools"
sys.path.insert(0, str(REVIEW.parent / "storage-radio-io-rxd2"))
sys.path.insert(0, str(TOOLS))

from check_changed_via_returns import compare
from drc_regression import signatures
from launch_screen import RECORD, UUID, without
from make_join_checkpoint import island_pads, pad_of
from pcb_preservation import verify_preservation

CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
REFERENCES = {pcb.F_Cu: pcb.In1_Cu, pcb.In2_Cu: pcb.In1_Cu,
              pcb.B_Cu: pcb.In4_Cu, pcb.In3_Cu: pcb.In4_Cu}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def uid(item):
    return item.m_Uuid.AsString()


def rebuild(source, dest, removed, added):
    text = without(source, set(removed))
    end = text.rindex(")")
    dest.write_text(text[:end] + "".join(added.values()) + text[end:])


def run_drc(board, output, refill=False):
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(output),
                    *(["--refill-zones", "--save-board"] if refill else []), str(board)],
                   check=True, capture_output=True)
    return read(output)


def plane(board, layer):
    shape = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            shape.BooleanAdd(zone.GetFilledPolysList(layer))
    return shape


def shape(item, layer):
    polygon = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(polygon, layer, 0, 500, pcb.ERROR_OUTSIDE)
    return polygon


def loss_report(old, new, removed):
    lost_planes, fresh_planes, stats = {}, {}, {}
    for layer in set(REFERENCES.values()):
        old_plane, new_plane = plane(old, layer), plane(new, layer)
        lost = pcb.SHAPE_POLY_SET(old_plane)
        lost.BooleanSubtract(new_plane)
        gained = pcb.SHAPE_POLY_SET(new_plane)
        gained.BooleanSubtract(old_plane)
        assert old_plane.OutlineCount() == new_plane.OutlineCount() == 1
        lost_planes[layer] = lost
        fresh_planes[layer] = new_plane
        stats[old.GetLayerName(layer)] = {
            "old_outlines": old_plane.OutlineCount(), "new_outlines": new_plane.OutlineCount(),
            "lost_mm2": lost.Area() / 1e12, "gained_mm2": gained.Area() / 1e12,
        }
    unchanged = [(track, track.GetLayer()) for track in old.GetTracks()
                 if uid(track) not in removed and track.GetNetname() != "GND"
                 and not isinstance(track, pcb.PCB_VIA)]
    unchanged += [(pad, layer) for footprint in old.GetFootprints() for pad in footprint.Pads()
                  if pad.GetNetname() not in ("", "GND")
                  for layer in REFERENCES if pad.IsOnLayer(layer) and pad.FlashLayer(layer)]
    overlap = []
    for item, layer in unchanged:
        reference = lost_planes.get(REFERENCES.get(layer))
        if reference is None or not reference.BBox().Intersects(item.GetBoundingBox()):
            continue
        polygon = shape(item, layer)
        polygon.BooleanIntersection(reference)
        if polygon.Area() > 1e6:
            overlap.append({"net": item.GetNetname(), "uuid": uid(item),
                            "layer": old.GetLayerName(layer), "area_mm2": polygon.Area() / 1e12})
    old_ids = {uid(t) for t in old.GetTracks()}
    route_totals = {}
    for track in new.GetTracks():
        if uid(track) in old_ids or isinstance(track, pcb.PCB_VIA):
            continue
        layer = track.GetLayer()
        row = route_totals.setdefault((track.GetNetname(), layer), pcb.SHAPE_POLY_SET())
        row.BooleanAdd(shape(track, layer))
    paths = []
    for (net, layer), copper in route_totals.items():
        area = copper.Area() / 1e12
        copper.BooleanSubtract(fresh_planes[REFERENCES[layer]])
        paths.append({"net": net, "layer": old.GetLayerName(layer), "copper_mm2": area,
                      "outside_adjacent_reference_mm2": copper.Area() / 1e12})
    return {"planes": stats, "preexisting_reference_loss_over_1um2": overlap,
            "new_route_coverage": paths}


def main():
    parent_path = Path(sys.argv[1]).resolve()
    run = Path(sys.argv[2]).resolve()
    delta = read(REVIEW / "copper-delta.json")
    parent = read(parent_path)
    source = parent_path.parent / parent["board"]
    assert sha(source) == parent["sha256"] == delta["parent_sha256"]
    run.mkdir(parents=True, exist_ok=True)
    for name in (source.with_suffix(".kicad_pro").name, source.with_suffix(".kicad_dru").name, "fp-lib-table"):
        shutil.copy2(source.parent / name, run / name)
    dest = run / source.name
    rebuild(source, dest, delta["replaced"], delta["added"])
    temp_report = run / "drc.json"
    run_drc(dest, temp_report, refill=True)
    native = run_drc(dest, temp_report)
    baseline = read(parent_path.parent / parent["drc"])
    assert signatures(native) == signatures(baseline)
    assert len(native["unconnected_items"]) == parent["remaining_minimum_joins"] - 1
    old, new = pcb.LoadBoard(str(source)), pcb.LoadBoard(str(dest))
    old.BuildConnectivity()
    new.BuildConnectivity()
    pairs = [*parent["verified_pairs"], delta["closed_pair"]]
    for a, b in pairs:
        assert b in island_pads(new, pad_of(new, a)), (a, b)
    preservation = verify_preservation(old, new, replaced_copper=delta["replaced"])
    exact = loss_report(old, new, delta["replaced"])
    assert all(row["net"] == "EMMC_RESET_N" for row in exact["preexisting_reference_loss_over_1um2"])
    sampled = compare(old, new)
    for name, row in sampled["samples_by_net_and_layer"].items():
        if row["lost"]:
            assert name.startswith("EMMC_RESET_N ") and row["lost"] == row["lost_in_same_rail_antipad"]
    with tempfile.TemporaryDirectory() as directory:
        cut_dir = Path(directory)
        for name in (dest.with_suffix(".kicad_pro").name, dest.with_suffix(".kicad_dru").name):
            shutil.copy2(run / name, cut_dir / name)
        (cut_dir / "fp-lib-table").write_text((run / "fp-lib-table").read_text()
                                             .replace("${KIPRJMOD}", str(run)))
        cut = cut_dir / dest.name
        cut.write_text(without(dest, set(delta["proof_remove"])))
        cut_native = run_drc(cut, cut_dir / "drc.json", refill=True)
        assert signatures(cut_native) == signatures(baseline)
        assert len(cut_native["unconnected_items"]) == parent["remaining_minimum_joins"]
        opened = pcb.LoadBoard(str(cut))
        for a, b in parent["verified_pairs"]:
            assert b in island_pads(opened, pad_of(opened, a))
        a, b = delta["closed_pair"]
        assert b not in island_pads(opened, pad_of(opened, a))
    verification = {
        "parent_sha256": parent["sha256"], "board_sha256": sha(dest),
        "previous_pairs": len(parent["verified_pairs"]), "new_pair": delta["closed_pair"],
        "drc_counts": dict(Counter(item["type"] for item in native["violations"])),
        "remaining_minimum_joins": len(native["unconnected_items"]),
        "cut_on_copy_restores_open_joins": len(cut_native["unconnected_items"]),
        "preservation": preservation, "sampled_returns": sampled, "plane_projection": exact,
    }
    (run / "verification.json").write_text(json.dumps(verification, indent=2) + "\n")


if __name__ == "__main__":
    main()
