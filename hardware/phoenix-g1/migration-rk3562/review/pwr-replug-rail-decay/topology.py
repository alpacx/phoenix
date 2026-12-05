#!/usr/bin/env python3
"""Summarize the pinned six-layer audit and verify reset/return paths on its copy."""
import json
from collections import Counter
from pathlib import Path
import sys

import predecessor as audit

k = audit.k
work = Path(sys.argv[1])
data = json.loads((work / "audit.json").read_text())
assert data["inputs_sha256"] == audit.HASHES
assert all(audit.digest(work / name) == sha for name, sha in audit.HASHES.items())
board = k.LoadBoard(str(work / "phy-joint.kicad_pcb"))
footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
pads = {f"{ref}.{p.GetNumber()}": p for ref, fp in footprints.items() for p in fp.Pads()}
connectivity = board.GetConnectivity()


def connected(pad):
    return {audit.uid(item) for item in connectivity.GetConnectedItems(pads[pad])} | {
        audit.uid(pads[pad])
    }


ground = connected("TP1.1")
outline = k.SHAPE_POLY_SET()
assert board.GetBoardPolygonOutlines(outline, False)
mask = audit.cam_openings(work / "cam/phy-joint-B_Mask.gbs")
points = {}
for point, expected in {
    "TP1.1": [42, 26.5], "TP3.1": [45, 34],
    "TP4.1": [55.5, 38.5], "TP6.1": [33.4, 37.4],
}.items():
    pad = pads[point]
    assert list(audit.xy(pad.GetPosition())) == expected
    assert pad.IsOnLayer(k.B_Cu)
    flashes = [shape for _, shape in mask if shape.Contains(pad.GetPosition())]
    assert len(flashes) == 1
    assert abs(k.ToMM(flashes[0].BBox().GetWidth()) - 1) < .003
    points[point] = {"xy_mm": expected, "uuid": audit.uid(pad),
                     "net": pad.GetNetname(), "nominal_mask_mm": 1}

rails = {}
for net, info in data.pop("rails").items():
    anchor, target = info["endpoints"]
    assert info["baseline_endpoints_connected"]
    assert audit.uid(pads[target]) in connected(anchor)
    group = next(group for group in info["baseline_groups"] if anchor in group["pads"])
    caps = {}
    for label in group["pads"]:
        ref, pin = label.split(".")
        if ref.startswith("C") and pin == "1":
            caps[ref] = {"value": footprints[ref].GetValue(),
                         "return_to_TP1": audit.uid(pads[f"{ref}.2"]) in ground}
    path = [{key: row[key] for key in ("uuid", "kind", "layers", "xy_mm", "geometry_mm")}
            for row in info["faults"] if row["on_terminal_path"]]
    rails[net] = {
        "endpoints": info["endpoints"], "contacts": info["endpoint_contacts"],
        "caps": caps, "layers": dict(sorted(Counter(
            layer for row in path for layer in row["layers"]).items())),
        "path": path, "open_islands": [g["pads"] for g in info["baseline_groups"] if g != group],
        "restored_native_cut_samples": info["native_cut_samples"],
    }

pairs = [
    ("R410.2", "R411.1"), ("R410.2", "U4.61"), ("R411.2", "TP1.1"),
    ("R1505.2", "R1506.1"), ("R1506.2", "TP1.1"),
    ("U4.67", "U1.1P12"), ("U4.67", "TP9.1"),
    ("U15.5", "TP3.1"), ("L1301.2", "TP4.1"), ("U4.55", "TP6.1"),
    ("U17.13", "U26.4"), ("R2202.2", "R2203.1"), ("R2203.2", "TP1.1"),
    ("R530.2", "C515.1"), ("R8007.2", "C8007.1"),
    ("U24.4", "U15.3"), ("U19.4", "U15.2"),
]
data["native_pairs"] = {f"{a}–{b}": audit.uid(pads[b]) in connected(a) for a, b in pairs}
data["ground_reached"] = {p: audit.uid(pads[p]) in ground for p in
                          ("J1.A1", "U4.69", "U15.8", "C1304.2", "C470.2")}
data["points"] = points
data["rails"] = rails
print(json.dumps(data, sort_keys=True, indent=2))
