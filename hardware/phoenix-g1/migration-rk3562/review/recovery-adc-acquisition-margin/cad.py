"""Audit della copia privata con pcbnew 10.0.7."""
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pcbnew as k

path, manifest, baseline, fresh, usb, combined = map(Path, sys.argv[1:])
checkpoint = json.loads(manifest.read_text())
assert sha256(path.read_bytes()).hexdigest() == checkpoint["sha256"]
assert sha256(path.with_suffix(".kicad_pro").read_bytes()).hexdigest() == (
    "f6ad15a3ffbb7ae009f7c117a4440368acbe1d75942b96ad3e1708bc51ede4bc"
)
assert sha256(path.with_suffix(".kicad_dru").read_bytes()).hexdigest() == (
    "035c7c3516340ec49e3dc6d5763792287975c563258b1d0aee3e9d08cc8ed17a"
)
board = k.LoadBoard(str(path))
pads = {
    f"{fp.GetReference()}.{pad.GetNumber()}": pad
    for fp in board.GetFootprints()
    for pad in fp.Pads()
}
targets = "U1.D26 U1.1P12 U1.1E14 U1.1E15 U1.1G1 U1.1K15 U1.1K2 R1504.1 R1504.2 TP10.1 C1636.1 C1636.2 C1644.1 U4.3 TP9.1 U16.2".split()
layers = [k.F_Cu, k.In1_Cu, k.In2_Cu, k.In3_Cu, k.In4_Cu, k.B_Cu, k.B_Mask]
connectivity = board.GetConnectivity()


def uid(item):
    return item.m_Uuid.AsString()


def connected(pad):
    return {uid(item) for item in connectivity.GetConnectedItems(pad)} | {uid(pad)}


groups = {}
for name in targets:
    pad = pads[name]
    members = connected(pad)
    groups[name] = {
        "net": pad.GetNetname(),
        "xy_mm": [k.ToMM(pad.GetPosition().x), k.ToMM(pad.GetPosition().y)],
        "size_mm": [k.ToMM(pad.GetSize().x), k.ToMM(pad.GetSize().y)],
        "layers": [board.GetLayerName(layer) for layer in layers if pad.IsOnLayer(layer)],
        "target_group": sorted(n for n in targets if uid(pads[n]) in members),
    }
assert groups["U1.D26"]["target_group"] == ["U1.D26"]
assert groups["TP10.1"]["target_group"] == ["R1504.1", "TP10.1"]
assert {"C1636.1", "C1644.1", "R1504.2"} <= set(groups["R1504.2"]["target_group"])
assert groups["TP9.1"]["target_group"] == ["TP9.1", "U16.2"]
assert "U1.1P12" not in groups["TP9.1"]["target_group"]
checked = {}
for a, b in checkpoint["verified_pairs"]:
    if a not in checked:
        checked[a] = connected(pads[a])
    assert uid(pads[b]) in checked[a], (a, b)

window = k.BOX2I(k.VECTOR2I(k.FromMM(48), k.FromMM(11)),
                 k.VECTOR2I(k.FromMM(8), k.FromMM(5)))
inventory = {}
for layer in layers:
    counts = Counter()
    types = (("pads", pads.values()), ("tracks", board.GetTracks()), ("zones", board.Zones()))
    for label, objects in types:
        if layer == k.B_Mask and label != "pads":
            continue
        for item in objects:
            if item.IsOnLayer(layer) and window.Intersects(item.GetBoundingBox()):
                counts[label] += 1
    inventory[board.GetLayerName(layer)] = counts
route = [item for item in board.GetTracks() if item.GetNetname() == "RECOVERY_ADC"]
assert len(route) == 1
assert route[0].GetLength() == k.FromMM(1.9)


def signatures(report, key):
    return Counter(
        (item["type"], item["severity"], tuple(sorted(
            (obj["uuid"], obj["pos"]["x"], obj["pos"]["y"]) for obj in item["items"]
        ))) for item in report[key]
    )


before, after = [json.loads(p.read_text()) for p in (baseline, fresh)]
assert signatures(before, "violations") == signatures(after, "violations")
open_before = signatures(before, "unconnected_items")
open_after = signatures(after, "unconnected_items")
assert len(before["unconnected_items"]) == len(after["unconnected_items"]) == 289
target_ids = {uid(pads[name]) for name in ("U1.D26", "R1504.2", "U1.1P12")}
for report in (before, after):
    assert target_ids <= {
        item["uuid"] for issue in report["unconnected_items"] for item in issue["items"]
    }
selector = json.loads(usb.read_text())
assert selector["layout_sha256"] == checkpoint["sha256"]
assert len(checkpoint["verified_pairs"]) == selector["validated_layout_pairs"] == 917
assert selector["validated_selector_pairs"] == 4
# Il verificatore del progetto controlla le coppie sulla copia USB ricaricata
# prima del DRC di cui si passa il JSON qui.
combined_drc = json.loads(combined.read_text())
assert signatures(after, "violations") == signatures(combined_drc, "violations")
assert len(combined_drc["unconnected_items"]) == len(after["unconnected_items"])
print(json.dumps({
    "board_sha256": checkpoint["sha256"],
    "pads": groups,
    "window_mm": [48, 11, 56, 16],
    "window_bbox_inventory": inventory,
    "recovery_track_mm": k.ToMM(route[0].GetLength()),
    "recovery_track_width_mm": k.ToMM(route[0].GetWidth()),
    "drc_signatures_reproduced": len(after["violations"]),
    "open_items_reproduced": len(after["unconnected_items"]),
    "open_signatures_common": sum((open_before & open_after).values()),
    "layout_pairs_reproduced": len(checkpoint["verified_pairs"]),
    "usb_selector_pairs_reproduced": 4,
    "usb_layout_pairs_reproduced": len(checkpoint["verified_pairs"]),
    "usb_combined_drc_signatures_reproduced": len(combined_drc["violations"]),
    "usb_combined_open_items_reproduced": len(combined_drc["unconnected_items"]),
    "closed_joins": 0,
}, indent=2, sort_keys=True))
