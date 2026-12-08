"""Reproduce the J3 +5V_ADDON width change and verify the reloaded coupon."""
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pcbnew as pcb

layout = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, digest, records, write_combined_layout

IDS = {
    "166801de-5efe-4024-9e01-4c8df138db1d",
    "2ad03564-5020-4f75-91b9-62b585e7356f",
    "2d9081d7-af7a-4b79-ac07-cb4cbaaa41c4",
    "65199ba6-28b1-435f-9a1a-3ece2a45578b",
    "7baa19f8-f573-49f3-9b9e-37191800c2c1",
    "9dffb7f3-a4c9-4bc9-ba1d-489bb6e68198",
    "afd48b1d-a8c5-49a0-97b8-8a09e9f61923",
    "bd2e4420-45c4-44f1-bd3f-04663c2c669c",
}
EDGE_SPOKES = {
    "166801de-5efe-4024-9e01-4c8df138db1d",
    "2d9081d7-af7a-4b79-ac07-cb4cbaaa41c4",
}
WIDTHS = {key: 0.18 if key in EDGE_SPOKES else 0.22 for key in IDS}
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


def verify_only_widths(before, after):
    original = before.read_text()
    candidate = after.read_text()
    for key, block in records(candidate).items():
        if key in WIDTHS:
            width = f"(width {WIDTHS[key]})"
            assert block.count(width) == 1
            candidate = candidate.replace(block, block.replace(width, "(width 0.15)"), 1)
    assert original == candidate


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
lengths = {}
for track in board.GetTracks():
    key = track.m_Uuid.AsString()
    if key in IDS:
        assert track.GetLayer() == pcb.F_Cu and track.GetNetname() == "+5V_ADDON"
        assert track.GetWidth() == pcb.FromMM(0.15)
        lengths[key] = pcb.ToMM(track.GetLength())
        track.SetWidth(pcb.FromMM(WIDTHS[key]))
assert lengths.keys() == IDS
pcb.SaveBoard(str(candidate), board)
verify_only_widths(parent, candidate)
original = measure(parent)
updated = measure(candidate)
assert updated == original, list((updated[0] - original[0]).elements())

refill_parent = project("refill-parent")
refill_candidate = project("refill-candidate")
shutil.copyfile(parent, refill_parent)
shutil.copyfile(candidate, refill_candidate)
old_drc = measure(refill_parent, refill=True)
new_drc = measure(refill_candidate, refill=True)
assert old_drc == new_drc == original
verify_only_widths(refill_parent, refill_candidate)
assert sum(old_drc[0].values()) == 121
assert sum(old_drc[1].values()) == 289 and len(old_drc[1]) == 189

reloaded = pcb.LoadBoard(str(refill_candidate))
reloaded.BuildConnectivity()
j3 = reloaded.FindFootprintByReference("J3")
supply = reloaded.FindFootprintByReference("U8101").FindPadByNumber("5")
decoupling = reloaded.FindFootprintByReference("C8102").FindPadByNumber("1")
pads = [j3.FindPadByNumber(str(number)) for number in range(1, 9)]
assert all(pad.GetNetname() == "+5V_ADDON" for pad in [*pads, supply, decoupling])
connectivity = reloaded.GetConnectivity()
island = {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(supply)}
assert IDS | {pad.m_Uuid.AsString() for pad in [*pads, decoupling]} <= island

returns = [j3.FindPadByNumber(str(number)) for number in range(9, 15)]
return_island = {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(returns[0])}
assert all(pad.GetNetname() == "GND" for pad in returns)
assert {pad.m_Uuid.AsString() for pad in returns[1:]} <= return_island
assert island.isdisjoint(return_island)

shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
combined = out / source.name
write_combined_layout(shared, refill_candidate, selector / source.name, combined)
check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])

# Rectangular strip model at 20 °C, 35 µm external copper. Contact and spreading excluded.
def strip_mohm(width):
    return round(0.01724 * 0.695 / (width * 0.035), 6)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "candidate_sha256": digest(candidate),
    "refilled_sha256": digest(refill_candidate),
    "tracks_mm": lengths,
    "width_mm": WIDTHS,
    "strip_mohm_per_spoke": {str(width): strip_mohm(width) for width in (0.15, 0.18, 0.22)},
    "drc_fingerprints_preserved": 121,
    "new_drc_violations": 0,
    "layout_pairs": len(manifest["verified_pairs"]),
    "usb_pairs": 4,
    "j3_supply_pads_verified": len(pads),
    "j3_ground_pads_verified": len(returns),
    "openings": [289, 289],
    "changed_ground_plane_geometry": False,
    "candidate_closures": 0,
}, indent=2, sort_keys=True) + "\n")
