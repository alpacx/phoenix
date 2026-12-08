"""Reproduce the +5V_MAIN F.Cu mid-board branch width change and verify the reloaded coupon."""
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

WIDTHS = {"c2a77ab6-dddc-43ec-93a1-5bc992a6d1c0": 0.43}
START = pcb.VECTOR2I(63400000, 20800000)
END = pcb.VECTOR2I(66750000, 20800000)

IDS = WIDTHS.keys()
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
            width = f"(width {WIDTHS[key]:g})"
            assert block.count(width) == 1
            candidate = candidate.replace(block, block.replace(width, "(width 0.4)"), 1)
    assert original == candidate


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
lengths = {}
for track in board.GetTracks():
    key = track.m_Uuid.AsString()
    if key in IDS:
        assert track.GetLayer() == pcb.F_Cu and track.GetNetname() == "+5V_MAIN"
        assert track.GetWidth() == pcb.FromMM(0.4)
        assert track.GetStart() == START
        assert track.GetEnd() == END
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

def local_islands(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    connectivity = reloaded.GetConnectivity()
    def pad(ref, number):
        return reloaded.FindFootprintByReference(ref).FindPadByNumber(number)

    def connected(item):
        return {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(item)}

    supply = pad("TP3", "1")
    loads = [pad("C1203", "1"), pad("C8101", "1"), pad("U8101", "3"), pad("U8101", "4")]
    assert all(item.GetNetname() == "+5V_MAIN" for item in [supply, *loads])
    island = connected(supply)
    assert {item.m_Uuid.AsString() for item in loads} <= island
    track = next(t for t in reloaded.GetTracks() if t.m_Uuid.AsString() in IDS)
    branch = connected(track)
    assert len(branch) > 1

    ground_pads = [pad("C8101", "2"), pad("C444", "2"), pad("C434", "2")]
    assert all(item.GetNetname() == "GND" for item in ground_pads)
    returns = [connected(item) for item in ground_pads]
    assert all(items and island.isdisjoint(items) for items in returns)
    via = next(t for t in reloaded.GetTracks()
               if t.m_Uuid.AsString() == "6bee9121-042d-4280-b59f-13d9f77c4063")
    assert via.GetNetname() == "GND"
    ground = connected(via)
    assert len(ground) > 1 and branch.isdisjoint(ground)
    local_pads = sorted(
        f"{fp.GetReference()}.{item.GetNumber()}"
        for fp in reloaded.GetFootprints() for item in fp.Pads()
        if item.m_Uuid.AsString() in branch
    )
    assert len(local_pads) >= 2
    return island, returns, branch, ground, local_pads


local = local_islands(refill_candidate)
assert local_islands(refill_parent) == local

shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
combined = out / source.name
write_combined_layout(shared, refill_candidate, selector / source.name, combined)
check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])

# Rectangular strip model at 20 °C for an assumed 35 µm copper thickness.
def strip_mohm(widths):
    return round(sum(0.01724 * lengths[key] / (widths[key] * 0.035) for key in IDS), 6)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "candidate_sha256": digest(candidate),
    "refilled_sha256": digest(refill_candidate),
    "tracks_mm": dict(sorted(lengths.items())),
    "width_mm": WIDTHS,
    "strip_mohm": [strip_mohm(dict.fromkeys(IDS, 0.4)), strip_mohm(WIDTHS)],
    "drc_fingerprints_preserved": 121,
    "new_drc_violations": 0,
    "layout_pairs": len(manifest["verified_pairs"]),
    "usb_pairs": 4,
    "local_supply_pairs": 4,
    "edited_branch_pads": local[-1],
    "nearby_ground_via_island_objects": len(local[-2]),
    "ground_pad_islands_verified": 3,
    "openings": [289, 289],
    "open_nets": len(old_drc[1]),
    "changed_ground_plane_geometry": False,
    "candidate_closures": 0,
}, indent=2, sort_keys=True) + "\n")
