"""Reproduce and verify two parallel J3 ground returns on the LCSC checkpoint."""
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

project_root = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path(__file__).resolve().parents[2]
layout = project_root / "experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, digest, records, write_combined_layout

BRIDGES = {
    "11-13": (1.45, "308ac37a-b0e1-41e6-95a8-fb5a767905f4", "abbb10a8-3b49-4dd9-aadd-5e45e2789903"),
    "12-14": (4.15, "c2eeda28-33e0-4161-a422-8dc52f454a63", "5b17cd96-92fb-4379-85aa-c544b70c099f"),
}
WIDTH = 0.20
IDS = {pair: str(uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/j3-gnd-parallel-returns-mac/{pair}"))
       for pair in BRIDGES}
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


def verify_only_bridges(before, after):
    copper = after.read_text()
    objects = records(copper)
    for key in IDS.values():
        copper = copper.replace(objects[key], "", 1)
    assert before.read_text() == copper


def point(x, y):
    return pcb.VECTOR2I(round(x * 1_000_000), round(y * 1_000_000))


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
generated = {}
tracks = {track.m_Uuid.AsString(): track for track in board.GetTracks()}
for pair, (y, left, right) in BRIDGES.items():
    start, end = point(65.7, y), point(66.1, y)
    for key, endpoint in ((left, start), (right, end)):
        donor = tracks[key]
        assert donor.GetLayer() == pcb.F_Cu and donor.GetNetname() == "GND"
        assert (endpoint.x, endpoint.y) in [(v.x, v.y) for v in (donor.GetStart(), donor.GetEnd())], (key, endpoint, donor.GetStart(), donor.GetEnd())
    bridge = pcb.PCB_TRACK(board)
    bridge.SetStart(start)
    bridge.SetEnd(end)
    bridge.SetWidth(pcb.FromMM(WIDTH))
    bridge.SetLayer(pcb.F_Cu)
    board.Add(bridge)
    bridge.SetNetCode(tracks[left].GetNetCode())
    generated[bridge.m_Uuid.AsString()] = IDS[pair]

pcb.SaveBoard(str(candidate), board)
serialized = candidate.read_text()
for old_id, stable_id in generated.items():
    assert serialized.count(old_id) == 1
    serialized = serialized.replace(old_id, stable_id, 1)
candidate.write_text(serialized)
pcb.SaveBoard(str(candidate), pcb.LoadBoard(str(candidate)))
verify_only_bridges(parent, candidate)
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
verify_only_bridges(refill_parent, refill_candidate)
assert sum(old_drc[0].values()) == 121
assert sum(old_drc[1].values()) == 289 and len(old_drc[1]) == 189

reloaded = pcb.LoadBoard(str(refill_candidate))
reloaded.BuildConnectivity()
j3 = reloaded.FindFootprintByReference("J3")
connectivity = reloaded.GetConnectivity()
assert len(set(IDS.values())) == 2
for pair, (y, left, right) in BRIDGES.items():
    first, second = [j3.FindPadByNumber(number) for number in pair.split("-")]
    assert first.GetNetname() == second.GetNetname() == "GND"
    connected = {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(first)}
    assert {IDS[pair], left, right, second.m_Uuid.AsString()} <= connected
    bridge = next(t for t in reloaded.GetTracks() if t.m_Uuid.AsString() == IDS[pair])
    assert bridge.GetNetname() == "GND" and bridge.GetLayer() == pcb.F_Cu
    assert (bridge.GetStart(), bridge.GetEnd()) == (point(65.7, y), point(66.1, y))
    assert bridge.GetWidth() == pcb.FromMM(WIDTH) and bridge.GetLength() == pcb.FromMM(0.4)
    for number in ("1", "7", "19", "21"):
        assert j3.FindPadByNumber(number).m_Uuid.AsString() not in connected

shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
combined = out / source.name
write_combined_layout(shared, refill_candidate, selector / source.name, combined)
check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])

# Rectangular-strip estimate at 20 °C, before contact and spreading resistance.
(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "candidate_sha256": digest(candidate),
    "refilled_sha256": digest(refill_candidate),
    "bridges": {pair: {"uuid": IDS[pair], "y_mm": y, "donor_uuids": [left, right]}
                for pair, (y, left, right) in BRIDGES.items()},
    "x_mm": [65.7, 66.1],
    "width_mm": WIDTH,
    "estimated_strip_mohm_at_35um": round(0.01724 * 0.4 / (WIDTH * 0.035), 6),
    "drc_fingerprints_preserved": 121,
    "new_drc_violations": 0,
    "layout_pairs": len(manifest["verified_pairs"]),
    "usb_pairs": 4,
    "openings": [289, 289],
    "changed_ground_plane_geometry": False,
    "candidate_closures": 0,
}, indent=2, sort_keys=True) + "\n")
