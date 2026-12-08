"""Reproduce the C432 VDD_GPU width change and verify the reloaded coupon."""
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

TRACK_ID = "ecdeb3a1-a091-46fa-9ce0-f9efe5ba1ff1"
width = float(sys.argv[2]) if len(sys.argv) > 2 else 0.54
assert 0.5 < width <= 0.75
IDS = {TRACK_ID}
WIDTHS = {TRACK_ID: width}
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
    def signatures(markers):
        return Counter(
            (marker["type"], marker["severity"], tuple(sorted(
                (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in marker["items"]
            ))) for marker in markers
        )
    openings = Counter(
        re.search(r"\[([^]]+)\]", marker["items"][0]["description"])[1]
        for marker in data["unconnected_items"]
    )
    return signatures(data["violations"]), openings


def verify_only_widths(before, after):
    original = before.read_text()
    candidate = after.read_text()
    for key, block in records(candidate).items():
        if key in WIDTHS:
            width = f"(width {WIDTHS[key]})"
            assert block.count(width) == 1
            candidate = candidate.replace(block, block.replace(width, "(width 0.5)"), 1)
    assert original == candidate


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
lengths = {}
for track in board.GetTracks():
    key = track.m_Uuid.AsString()
    if key in IDS:
        assert track.GetLayer() == pcb.F_Cu and track.GetNetname() == "VDD_GPU"
        assert track.GetWidth() == pcb.FromMM(0.5)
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
assert measure(refill_candidate) == new_drc
verify_only_widths(refill_parent, refill_candidate)
assert sum(old_drc[0].values()) == 121
assert sum(old_drc[1].values()) == 289 and len(old_drc[1]) == 189


def local_continuity(path):
    board = pcb.LoadBoard(str(path))
    board.BuildConnectivity()
    connectivity = board.GetConnectivity()

    def pad(ref, number):
        return board.FindFootprintByReference(ref).FindPadByNumber(number)

    def island(obj):
        return {item.m_Uuid.AsString() for item in connectivity.GetConnectedItems(obj)}

    supply = pad("C432", "1")
    supply_items = island(supply)
    assert supply.GetNetname() == "VDD_GPU"
    assert {TRACK_ID, pad("C442", "1").m_Uuid.AsString()} <= supply_items
    returns = [pad(ref, "2") for ref in ("C432", "C442")]
    assert all(item.GetNetname() == "GND" for item in returns)
    return_items = island(returns[0])
    assert returns[1].m_Uuid.AsString() in return_items
    assert supply_items.isdisjoint(return_items)
    return supply_items, return_items


assert local_continuity(refill_parent) == local_continuity(refill_candidate)

shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
combined = out / source.name
write_combined_layout(shared, refill_candidate, selector / source.name, combined)
check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])

# Rectangular strip model at 20 °C, 35 µm external copper.
length = lengths[TRACK_ID]
resistance = [round(0.01724 * length / (w * 0.035), 6) for w in (0.5, width)]

(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "candidate_sha256": digest(candidate),
    "refilled_sha256": digest(refill_candidate),
    "track_uuid": TRACK_ID,
    "track_length_mm": length,
    "width_mm": [0.5, width],
    "strip_resistance_mohm": resistance,
    "drc_fingerprints_preserved": 121,
    "new_drc_violations": 0,
    "layout_pairs": len(manifest["verified_pairs"]),
    "usb_pairs": 4,
    "local_supply_and_return_islands_preserved": True,
    "openings": [289, 289],
    "changed_ground_plane_geometry": False,
    "candidate_closures": 0,
}, indent=2, sort_keys=True) + "\n")
