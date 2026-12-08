"""Replay the private C1616 copper coupons with KiCad native tools."""
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

layout = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, digest, records, write_combined_layout

manifest = json.loads((layout / "layout-eth-cfg-ext-lcsc.json").read_text())
source = layout / manifest["board"]
out = Path(sys.argv[1]).resolve()
out.mkdir()
assert digest(source) == manifest["sha256"]


def project(name):
    folder = out / name
    folder.mkdir()
    for ext in (".kicad_pro", ".kicad_dru"):
        key = source.with_suffix(ext)
        shutil.copyfile(key, folder / key.name)
    table = (source.parent / "fp-lib-table").read_text()
    (folder / "fp-lib-table").write_text(table.replace("${KIPRJMOD}", str(source.parent)))
    return folder / source.name


def measure(path, refill=False):
    report = path.parent / "drc.json"
    options = ["--refill-zones", "--save-board"] if refill else []
    subprocess.run([CLI, "pcb", "drc", *options, "--format", "json", "-o", report, path], check=True)
    data = json.loads(report.read_text())
    violations = Counter(
        (marker["type"], marker["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in marker["items"]
        ))) for marker in data["violations"]
    )
    openings = Counter(
        re.search(r"\[([^]]+)\]", marker["items"][0]["description"])[1]
        for marker in data["unconnected_items"]
    )
    return violations, openings


ROUTES = {
    "front-direct": (pcb.F_Cu, 0.25, [(49.020, 16.000), (46.250, 18.700)]),
    "front-south": (pcb.F_Cu, 0.25, [(49.020, 16.000), (49.020, 17.000), (47.320, 18.700), (46.250, 18.700)]),
    "back-direct": (pcb.B_Cu, 0.30, [(49.020, 16.000), (44.825, 19.025)]),
    "back-dogleg": (pcb.B_Cu, 0.30, [(49.020, 16.000), (48.200, 16.000), (45.175, 19.025), (44.825, 19.025)]),
}
shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
parent = project("parent")
pcb.SaveBoard(str(parent), pcb.LoadBoard(str(source)))
parent_refill = project("parent-refill")
shutil.copyfile(parent, parent_refill)
base = measure(parent)
assert base == measure(parent_refill, refill=True)
assert sum(base[0].values()) == 121 and sum(base[1].values()) == 289
evidence = {"checkpoint_sha256": digest(source), "baseline_drc": 121, "baseline_openings": 289, "routes": {}}

for name, (layer, width, points) in ROUTES.items():
    candidate = project(name)
    board = pcb.LoadBoard(str(parent))
    pad = board.FindFootprintByReference("C1616").FindPadByNumber("1")
    assert pad.GetNetname() == "VDD_GPU" and pad.IsOnLayer(pcb.B_Cu)
    copper_ids = []
    generated_ids = []
    length = 0.0
    for index, (start, end) in enumerate(zip(points, points[1:])):
        track = pcb.PCB_TRACK(board)
        track.SetStart(pcb.VECTOR2I(*map(pcb.FromMM, start)))
        track.SetEnd(pcb.VECTOR2I(*map(pcb.FromMM, end)))
        track.SetWidth(pcb.FromMM(width))
        track.SetLayer(layer)
        track.SetNetCode(pad.GetNetCode())
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/GPU-C1616-TRUNK-MAC/{name}/{index}"))
        generated_ids.append(track.m_Uuid.AsString())
        copper_ids.append(key)
        board.Add(track)
        length += pcb.ToMM(track.GetLength())
    pcb.SaveBoard(str(candidate), board)
    native = candidate.read_text()
    for generated, stable in zip(generated_ids, copper_ids):
        assert native.count(generated) == 1
        native = native.replace(generated, stable)
    candidate.write_text(native)
    pcb.SaveBoard(str(candidate), pcb.LoadBoard(str(candidate)))
    reloaded = measure(candidate)
    refill = project(name + "-refill")
    shutil.copyfile(candidate, refill)
    updated = measure(refill, refill=True)
    before = records(parent_refill.read_text())
    after = records(refill.read_text())
    assert after.keys() - before.keys() == set(copper_ids)
    assert before.keys() <= after.keys()
    changed = [key for key, block in before.items() if after[key] != block]
    assert not changed, changed
    normalized = refill.read_text()
    for key in copper_ids:
        normalized = normalized.replace(after[key], "", 1)
    assert normalized == parent_refill.read_text()
    board = pcb.LoadBoard(str(refill))
    board.BuildConnectivity()
    footprint = board.FindFootprintByReference
    pad = footprint("C1616").FindPadByNumber("1")
    island = {item.m_Uuid.AsString() for item in board.GetConnectivity().GetConnectedItems(pad)}
    reference_layer = pcb.In1_Cu if layer == pcb.F_Cu else pcb.In4_Cu
    ground = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(reference_layer):
            ground.BooleanAdd(zone.GetFilledPolysList(reference_layer))
    projection = pcb.SHAPE_POLY_SET()
    for track in board.GetTracks():
        if track.m_Uuid.AsString() in copper_ids:
            segment = pcb.SHAPE_POLY_SET()
            track.TransformShapeToPolygon(segment, layer, 0, 500, pcb.ERROR_OUTSIDE)
            projection.BooleanAdd(segment)
    route_area = projection.Area() / 1e12
    projection.BooleanSubtract(ground)
    unsupported_area = projection.Area() / 1e12
    combined = out / (name + "-usb")
    combined.mkdir()
    combined /= source.name
    write_combined_layout(shared, refill, selector / source.name, combined)
    check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])
    evidence["routes"][name] = {
        "layer": board.GetLayerName(layer), "width_mm": width, "points_mm": points, "length_mm": round(length, 6),
        "estimated_strip_mohm_35um_20C": round(0.01724 * length / (width * 0.035), 6),
        "added_track_uuids": copper_ids, "changed_zone_uuids": sorted(changed),
        "reference_layer": board.GetLayerName(reference_layer),
        "copper_projection_mm2": round(route_area, 6),
        "projection_without_ground_mm2": round(unsupported_area, 6),
        "tracks_connected_to_c1616": sorted(set(copper_ids) & island),
        "trunk_connected": "bb0b1994-8ff5-4377-83c9-99bc4f3bc387" in island,
        "l402_connected": footprint("L402").FindPadByNumber("2").m_Uuid.AsString() in island,
        "new_drc_reload": sorted((reloaded[0] - base[0]).elements()),
        "lost_drc_reload": sorted((base[0] - reloaded[0]).elements()),
        "new_drc_refill": sorted((updated[0] - base[0]).elements()),
        "lost_drc_refill": sorted((base[0] - updated[0]).elements()),
        "openings_after_refill": sum(updated[1].values()),
        "open_nets_after_refill": len(updated[1]),
        "verified_layout_pairs": len(manifest["verified_pairs"]), "verified_usb_pairs": 4,
        "reloaded_sha256": digest(candidate), "refilled_sha256": digest(refill),
    }

(out / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
