"""Reproduce the +5V_MAIN In3.Cu western vertical feed width change and verify the reloaded coupon."""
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

ORIGINAL = "81d51ba0-77a0-4f69-a130-4ec09bb3b8c0"
START = pcb.VECTOR2I(20100000, 33100000)
END = pcb.VECTOR2I(20100000, 35300000)
WIDTH = 1.25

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


def verify_only_width(before, after):
    old = before.read_text()
    new = after.read_text()
    block = records(new)[ORIGINAL]
    width = f"(width {WIDTH:g})"
    assert block.count(width) == 1
    new = new.replace(block, block.replace(width, "(width 1)"), 1)
    assert old == new


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
track = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
assert board.GetLayerName(track.GetLayer()) == "In3.Cu" and track.GetNetname() == "+5V_MAIN"
assert track.GetStart() == START and track.GetEnd() == END
assert track.GetWidth() == pcb.FromMM(1.0)
length = pcb.ToMM(track.GetLength())
track.SetWidth(pcb.FromMM(WIDTH))
pcb.SaveBoard(str(candidate), board)
verify_only_width(parent, candidate)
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
verify_only_width(refill_parent, refill_candidate)
assert sum(old_drc[0].values()) == 121
assert sum(old_drc[1].values()) == 289 and len(old_drc[1]) == 189

def local_islands(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    connectivity = reloaded.GetConnectivity()
    def connected(item):
        return {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(item)}

    track = next(t for t in reloaded.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
    branch = connected(track)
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
            if 17000000 <= x <= 23000000 and 30000000 <= y <= 38000000:
                island = connected(item)
                assert island and branch.isdisjoint(island)
                grounds[item.m_Uuid.AsString()] = island
    assert grounds
    return branch, grounds, local_pads


local = local_islands(refill_candidate)
assert local_islands(refill_parent) == local

def pad_partition(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    connectivity = reloaded.GetConnectivity()
    pads = {p.m_Uuid.AsString(): p for p in reloaded.GetPads() if p.GetNetCode()}
    visited = set()
    groups = set()
    for uuid, pad in pads.items():
        if uuid in visited:
            continue
        members = {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(pad)}
        group = frozenset((members & pads.keys()) | {uuid})
        visited.update(group)
        groups.add(group)
    return groups


pad_groups = pad_partition(refill_candidate)
assert pad_partition(refill_parent) == pad_groups

shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
combined = out / source.name
write_combined_layout(shared, refill_candidate, selector / source.name, combined)
check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])

# Rectangular strip model using internal copper of 15.2 µm at 20 °C.
def strip_mohm(width):
    return round(0.01724 * length / (width * 0.0152), 6)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": length,
    "width_mm": [1.0, WIDTH],
    "strip_mohm": [strip_mohm(1.0), strip_mohm(WIDTH)],
    "drc_fingerprints_preserved": 121,
    "new_drc_violations": 0,
    "layout_pairs": len(manifest["verified_pairs"]),
    "usb_pairs": 4,
    "edited_branch_pads": local[-1],
    "nearby_ground_vias_verified": len(local[-2]),
    "openings": [289, 289],
    "open_nets": len(old_drc[1]),
    "electrical_pad_groups_preserved": len(pad_groups),
    "changed_ground_plane_geometry": False,
    "candidate_closures": 0,
    "adopted_closures": 0,
}, indent=2, sort_keys=True) + "\n")
