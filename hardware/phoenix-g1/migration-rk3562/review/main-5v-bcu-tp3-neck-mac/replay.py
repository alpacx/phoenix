"""Reproduce the +5V_MAIN B.Cu TP3 neck and verify the reloaded coupon."""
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

SPANS = {
    "4dde4774-279e-44d0-8343-86680146eaaa": ((45.6, 33.4), (45.6, 32.5)),
}
ORIGINAL = next(iter(SPANS))
OLD_WIDTH = 0.30
WIDTH = 0.50
SCOPE = (45.35, 32.25, 45.85, 33.65)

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


def route(text):
    block = records(text)[ORIGINAL]
    assert "(end 45.6 32.5)" in block and "(width 0.3)" in block
    return text.replace(block, block.replace("(width 0.3)", f"(width {WIDTH:g})"), 1)


def without_edited_tracks(text):
    for uuid, block in records(text).items():
        if uuid == ORIGINAL:
            text = text.replace(block, "", 1)
    return text


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
tracks = {track.m_Uuid.AsString(): track for track in board.GetTracks()}
length = 0.0
for uuid, (start, end) in SPANS.items():
    track = tracks[uuid]
    assert board.GetLayerName(track.GetLayer()) == "B.Cu" and track.GetNetname() == "+5V_MAIN"
    assert tuple(track.GetStart()) == tuple(pcb.FromMM(mm) for mm in start)
    assert tuple(track.GetEnd()) == tuple(pcb.FromMM(mm) for mm in end)
    assert track.GetWidth() == pcb.FromMM(OLD_WIDTH)
    radius = WIDTH / 2
    for x, y in (start, end):
        assert SCOPE[0] <= x - radius <= x + radius <= SCOPE[2]
        assert SCOPE[1] <= y - radius <= y + radius <= SCOPE[3]
    length += pcb.ToMM(track.GetLength())
candidate.write_text(route(parent.read_text()))
assert route(parent.read_text()) == candidate.read_text()

refill_parent = project("refill-parent")
refill_candidate = project("refill-candidate")
shutil.copyfile(parent, refill_parent)
shutil.copyfile(candidate, refill_candidate)
old_drc = measure(refill_parent, refill=True)
new_drc = measure(refill_candidate, refill=True)
assert old_drc == new_drc, list((new_drc[0] - old_drc[0]).elements())
assert measure(refill_candidate) == new_drc
assert without_edited_tracks(refill_parent.read_text()) == without_edited_tracks(refill_candidate.read_text())
loaded = pcb.LoadBoard(str(refill_candidate))
tracks = {t.m_Uuid.AsString(): t for t in loaded.GetTracks()}
wide = tracks[ORIGINAL]
assert wide.GetWidth() == pcb.FromMM(WIDTH)
assert pcb.ToMM(wide.GetLength()) == length
wide_length = length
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
    assert SPANS.keys() <= branch
    local_pads = sorted(
        f"{fp.GetReference()}.{item.GetNumber()}"
        for fp in reloaded.GetFootprints() for item in fp.Pads()
        if item.m_Uuid.AsString() in branch
    )
    assert "TP3.1" in local_pads
    ground_vias = [
        item for item in reloaded.GetTracks()
        if isinstance(item, pcb.PCB_VIA) and item.GetNetname() == "GND"
    ]
    nearest = sorted(ground_vias, key=lambda via: (
        (via.GetPosition().x - pcb.FromMM(45.6)) ** 2
        + (via.GetPosition().y - pcb.FromMM(32.95)) ** 2,
        via.m_Uuid.AsString(),
    ))[:4]
    grounds = {via.m_Uuid.AsString(): connected(via) for via in nearest}
    assert len(grounds) == 4 and all(island and branch.isdisjoint(island) for island in grounds.values())
    return branch, grounds, local_pads


local = local_islands(refill_candidate)
assert local_islands(refill_parent) == local

def connectivity_snapshot(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    connectivity = reloaded.GetConnectivity()
    pads = {p.m_Uuid.AsString(): p for p in reloaded.GetPads() if p.GetNetCode() > 0}
    objects = pads | {
        t.m_Uuid.AsString(): t for t in reloaded.GetTracks()
        if t.GetNetCode() > 0
    }
    groups = {}
    for uuid, item in objects.items():
        if uuid in groups:
            continue
        members = {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(item)}
        group = frozenset((members & objects.keys()) | {uuid})
        groups.update(dict.fromkeys(group, group))
    report = json.loads((path.parent / "drc.json").read_text())
    openings = Counter(
        frozenset(groups[item["uuid"]] for item in marker["items"])
        for marker in report["unconnected_items"]
    )
    return groups, openings, len({groups[uuid] for uuid in pads})


groups, opening_islands, pad_group_count = connectivity_snapshot(refill_candidate)
assert connectivity_snapshot(refill_parent) == (groups, opening_islands, pad_group_count)
assert len(opening_islands) == 289

shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
combined = out / source.name
write_combined_layout(shared, refill_candidate, selector / source.name, combined)
check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])

# Rectangular strip model using external copper of 35 µm at 20 °C.
def strip_mohm(width):
    return round(0.01724 / 0.035 * ((length - wide_length) / OLD_WIDTH + wide_length / width), 6)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": length,
    "widened_length_mm": wide_length,
    "width_mm": [OLD_WIDTH, WIDTH],
    "strip_mohm": [strip_mohm(OLD_WIDTH), strip_mohm(WIDTH)],
    "drc_fingerprints_preserved": 121,
    "new_drc_violations": 0,
    "layout_pairs": len(manifest["verified_pairs"]),
    "usb_pairs": 4,
    "edited_branch_pads": local[-1],
    "nearest_ground_vias_verified": sorted(local[-2]),
    "openings": [289, 289],
    "open_nets": len(old_drc[1]),
    "electrical_pad_groups_preserved": pad_group_count,
    "copper_groups_preserved": len(set(groups.values())),
    "opening_island_pairs_preserved": len(opening_islands),
    "changed_ground_plane_geometry": False,
    "candidate_closures": 0,
    "adopted_closures": 0,
}, indent=2, sort_keys=True) + "\n")
