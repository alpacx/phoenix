"""Verify the return planes and USB parity of the isolated C8001 pose."""
import json
import re
import subprocess
import sys

import pcbnew as pcb

from probe import CHECKPOINT, MANIFEST, OUT, ROOT, SOURCE, sha


def ground(board, layer):
    copper = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            copper.BooleanAdd(zone.GetFilledPolysList(layer))
    return copper


pose = OUT / "pose-south" / SOURCE.name
baseline = pcb.LoadBoard(str(SOURCE))
candidate = pcb.LoadBoard(str(pose))
planes = {}
for layer in (pcb.In1_Cu, pcb.In4_Cu):
    before = ground(baseline, layer)
    after = ground(candidate, layer)
    assert before.Area() > 0 and after.Area() > 0
    before.BooleanSubtract(ground(candidate, layer))
    after.BooleanSubtract(ground(baseline, layer))
    planes[baseline.GetLayerName(layer)] = {
        "lost_mm2": round(before.Area() / 1e12, 9),
        "added_mm2": round(after.Area() / 1e12, 9),
    }

selector = ROOT / "experiments/usb-current-selector"
libraries = selector / "fp-lib-table"
libraries.write_text(re.sub(r'/Users/[^"\n]*?(?=/hardware/phoenix-g1/)',
                            str(ROOT.parents[2]), libraries.read_text()))
pose_manifest = OUT / "pose-manifest.json"
pose_manifest.write_text(json.dumps({**CHECKPOINT, "board": str(pose), "sha256": sha(pose)}))
results = {}
for name, manifest in (("checkpoint", MANIFEST), ("pose-south", pose_manifest)):
    destination = OUT / f"usb-{name}.json"
    subprocess.run([sys.executable, "-B", str(selector / "verify_layout_delta.py"),
                    str(manifest), "--output", str(destination)], check=True)
    data = json.loads(destination.read_text())
    results[name] = {key: data[key] for key in ("selector_sha256", "validated_layout_pairs",
                                               "validated_selector_pairs",
                                               "remaining_minimum_joins", "introduced_drc")}
print(json.dumps({"GND_plane_delta": planes, "USB": results}, indent=2, sort_keys=True))
