"""Reproduce the +5V_MAIN In3.Cu western branch route change and verify the reloaded coupon."""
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

ORIGINAL = "c5586bac-e5dd-4080-bf24-224ed4e8a94f"
START = pcb.VECTOR2I(9400000, 34550000)
END = pcb.VECTOR2I(13050000, 34550000)
POINTS = [START, pcb.VECTOR2I(9600000, 34750000),
          pcb.VECTOR2I(12850000, 34750000), END]
ADDED = ("56bde39a-70a6-42bb-af1e-fe7db88bb17c", "910f314e-d997-4555-b808-ef8190dc58a2")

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



def verify_only_route(before, after):
    old = before.read_text()
    new = after.read_text()
    for key in (ORIGINAL, *ADDED):
        block = records(new)[key]
        new = new.replace(block, "", 1)
    old = old.replace(records(old)[ORIGINAL], "", 1)
    assert old == new


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
track = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
assert board.GetLayerName(track.GetLayer()) == "In3.Cu" and track.GetNetname() == "+5V_MAIN"
assert track.GetStart() == START and track.GetEnd() == END
assert track.GetWidth() == pcb.FromMM(1.5)
length_before = pcb.ToMM(track.GetLength())
length_after = 0
generated = []
for index, (start, end) in enumerate(zip(POINTS, POINTS[1:])):
    segment = track if index == 0 else pcb.PCB_TRACK(board)
    segment.SetStart(start)
    segment.SetEnd(end)
    if index:
        segment.SetLayer(track.GetLayer())
        segment.SetNetCode(track.GetNetCode())
        segment.SetWidth(track.GetWidth())
        generated.append(segment.m_Uuid.AsString())
        board.Add(segment)
    length_after += pcb.ToMM(segment.GetLength())
pcb.SaveBoard(str(candidate), board)
serialized = candidate.read_text()
for temporary, stable in zip(generated, ADDED):
    assert serialized.count(temporary) == 1
    serialized = serialized.replace(temporary, stable)
candidate.write_text(serialized)
verify_only_route(parent, candidate)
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
verify_only_route(refill_parent, refill_candidate)
assert sum(old_drc[0].values()) == 121
assert sum(old_drc[1].values()) == 289 and len(old_drc[1]) == 189

def local_islands(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    connectivity = reloaded.GetConnectivity()
    def connected(item):
        return {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(item)}

    track = next(t for t in reloaded.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
    island = connected(track)
    if path == refill_candidate:
        assert set(ADDED) <= island
    branch = island - set(ADDED)
    local_pads = sorted(
        f"{fp.GetReference()}.{item.GetNumber()}"
        for fp in reloaded.GetFootprints() for item in fp.Pads()
        if item.m_Uuid.AsString() in branch
    )
    assert len(local_pads) >= 2
    grounds = {}
    for item in reloaded.GetTracks():
        if isinstance(item, pcb.PCB_VIA) and item.GetNetname() == "GND":
            x, y = item.GetPosition()
            if 8000000 <= x <= 14500000 and 31500000 <= y <= 37500000:
                island = connected(item)
                assert island and branch.isdisjoint(island)
                grounds[item.m_Uuid.AsString()] = island
    assert grounds
    return branch, grounds, local_pads


local = local_islands(refill_candidate)
assert local_islands(refill_parent) == local

shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
combined = out / source.name
write_combined_layout(shared, refill_candidate, selector / source.name, combined)
check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])

def middle_clearance_um(path, segment_id):
    reloaded = pcb.LoadBoard(str(path))
    layer = reloaded.GetLayerID("In3.Cu")
    tracks = {t.m_Uuid.AsString(): t for t in reloaded.GetTracks()}
    segment = tracks[segment_id]
    fault = tracks["e843eae0-c168-4868-bd9c-d6d96e4782e1"]
    assert fault.GetNetname() == "USB_POWER_FAULT_N" and fault.GetLayer() == layer
    shape = segment.GetEffectiveShape(layer)
    obstacle = fault.GetEffectiveShape(layer)
    low, high = 0, pcb.FromMM(1.0)
    while high - low > 1:
        middle = (low + high) // 2
        if shape.Collide(obstacle, middle):
            high = middle
        else:
            low = middle
    return round(pcb.ToMM(high) * 1000, 3)


clearance = [middle_clearance_um(refill_parent, ORIGINAL),
             middle_clearance_um(refill_candidate, ADDED[0])]
assert clearance[1] > clearance[0]
# Rectangular strip model at 20 °C for an assumed 35 µm copper thickness.
def strip_mohm(length):
    return round(0.01724 * length / (1.5 * 0.035), 6)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": [length_before, length_after],
    "width_mm": 1.5,
    "strip_mohm": [strip_mohm(length_before), strip_mohm(length_after)],
    "drc_fingerprints_preserved": 121,
    "new_drc_violations": 0,
    "layout_pairs": len(manifest["verified_pairs"]),
    "usb_pairs": 4,
    "edited_branch_pads": local[-1],
    "nearby_ground_vias_verified": len(local[-2]),
    "openings": [289, 289],
    "open_nets": len(old_drc[1]),
    "changed_ground_plane_geometry": False,
    "candidate_closures": 0,
    "central_run_clearance_to_usb_fault_um": clearance,
}, indent=2, sort_keys=True) + "\n")
