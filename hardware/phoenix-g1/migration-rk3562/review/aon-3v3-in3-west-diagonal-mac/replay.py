"""Reproduce the +3V3_AON In3.Cu west diagonal and verify the reloaded coupon."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pcbnew as pcb

project_root = Path(os.environ.get("PHOENIX_MIGRATION_ROOT", Path(__file__).resolve().parents[2])).resolve()
layout = project_root / "experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, digest, records, write_combined_layout

ORIGINAL = "84c6573b-c41f-4cea-a623-c081807a1944"
START, ENTRY, TAPER_IN, TAPER_OUT, EXIT, END = (9.2, 16.3), (8.97, 16.53), (8.93, 16.53), (8.63, 16.83), (8.63, 16.87), (8.4, 17.1)
OLD_WIDTH = 0.20
WIDTH = 0.30
SCOPE = (8.45, 16.35, 9.15, 17.05)
FORWARD = "40168a14-9d58-5279-b808-bfd337ad4d78"
TAIL = "1d4c89fc-1e42-56b9-adcf-b910d4ac06aa"
IN = "ed4f6ec5-249e-5bac-90c8-64da8489394b"
OUT = "bd8f2afd-9257-5963-ba2b-7899db33accc"
EXTRA = {IN, FORWARD, OUT, TAIL}
SEGMENTS = {
    ORIGINAL: (START, ENTRY, OLD_WIDTH),
    IN: (ENTRY, TAPER_IN, OLD_WIDTH),
    FORWARD: (TAPER_IN, TAPER_OUT, WIDTH),
    OUT: (TAPER_OUT, EXIT, OLD_WIDTH),
    TAIL: (EXIT, END, OLD_WIDTH),
}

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


def signatures(markers):
    return Counter(
        (marker["type"], marker["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in marker["items"]
        ))) for marker in markers
    )


def measure(path, refill=False):
    report = path.parent / "drc.json"
    options = ["--refill-zones", "--save-board"] if refill else []
    subprocess.run([CLI, "pcb", "drc", *options, "--format", "json", "-o", report, path], check=True)
    data = json.loads(report.read_text())

    openings = Counter(
        re.search(r"\[([^]]+)\]", marker["items"][0]["description"])[1]
        for marker in data["unconnected_items"]
    )
    return signatures(data["violations"]), openings


def route(text):
    block = records(text)[ORIGINAL]
    def xy(point):
        return " ".join(f"{coordinate:g}" for coordinate in point)

    assert EXTRA.isdisjoint(records(text))
    parts = []
    for uuid, (start, end, width) in SEGMENTS.items():
        parts.append(block.replace(f"(start {xy(START)})", f"(start {xy(start)})")
                     .replace(f"(end {xy(END)})", f"(end {xy(end)})")
                     .replace(f"(width {OLD_WIDTH:g})", f"(width {width:g})")
                     .replace(ORIGINAL, uuid))
    return text.replace(block, "".join(parts), 1)


def without_edited_tracks(text):
    for uuid, block in records(text).items():
        if uuid in SEGMENTS:
            text = text.replace(block, "", 1)
    return text


def verify_track(track, start, end, width):
    assert track.GetLayer() == pcb.In3_Cu and track.GetNetname() == "+3V3_AON"
    assert tuple(track.GetStart()) == tuple(map(pcb.FromMM, start))
    assert tuple(track.GetEnd()) == tuple(map(pcb.FromMM, end))
    assert track.GetWidth() == pcb.FromMM(width)


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
original = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
verify_track(original, START, END, OLD_WIDTH)
length = pcb.ToMM(original.GetLength())

# Unchanged 0.20 mm shoulders retain the original envelope outside the lot.
for uuid in (IN, FORWARD, OUT):
    start, end, width = SEGMENTS[uuid]
    left, top, right, bottom = map(pcb.FromMM, SCOPE)
    radius = pcb.FromMM(width) // 2
    for point in (start, end):
        x, y = map(pcb.FromMM, point)
        assert left <= x - radius <= x + radius <= right
        assert top <= y - radius <= y + radius <= bottom
candidate.write_text(route(parent.read_text()))

refill_parent = project("refill-parent")
refill_candidate = project("refill-candidate")
shutil.copyfile(parent, refill_parent)
shutil.copyfile(candidate, refill_candidate)
old_drc = measure(refill_parent, refill=True)
new_drc = measure(refill_candidate, refill=True)
assert old_drc == new_drc, list((new_drc[0] - old_drc[0]).elements())
checkpoint_drc = json.loads((layout / manifest["drc"]).read_text())
assert signatures(checkpoint_drc["violations"]) == new_drc[0]
assert measure(refill_candidate) == new_drc
assert without_edited_tracks(refill_parent.read_text()) == without_edited_tracks(refill_candidate.read_text())
loaded = pcb.LoadBoard(str(refill_candidate))
tracks = {t.m_Uuid.AsString(): t for t in loaded.GetTracks()}
for uuid, geometry in SEGMENTS.items():
    verify_track(tracks[uuid], *geometry)
wide_length = pcb.ToMM(tracks[FORWARD].GetLength())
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
    if path == refill_candidate:
        assert SEGMENTS.keys() <= branch
    assert ORIGINAL in branch
    local_pads = sorted(
        f"{fp.GetReference()}.{item.GetNumber()}"
        for fp in reloaded.GetFootprints() for item in fp.Pads()
        if item.m_Uuid.AsString() in branch
    )
    assert local_pads
    ground_vias = [
        item for item in reloaded.GetTracks()
        if isinstance(item, pcb.PCB_VIA) and item.GetNetname() == "GND"
    ]
    nearest = sorted(ground_vias, key=lambda via: (
        (via.GetPosition().x - pcb.FromMM(8.80)) ** 2
        + (via.GetPosition().y - pcb.FromMM(16.68)) ** 2,
        via.m_Uuid.AsString(),
    ))[:4]
    grounds = {via.m_Uuid.AsString(): connected(via) for via in nearest}
    assert len(grounds) == 4 and all(island and branch.isdisjoint(island) for island in grounds.values())
    return branch - EXTRA, grounds, local_pads


local = local_islands(refill_candidate)
assert local_islands(refill_parent) == local
shoulder_length = sum(pcb.ToMM(tracks[uuid].GetLength()) for uuid in SEGMENTS if uuid != FORWARD)

def connectivity_snapshot(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    connectivity = reloaded.GetConnectivity()
    pads = {p.m_Uuid.AsString(): p for p in reloaded.GetPads() if p.GetNetCode() > 0}
    objects = pads | {
        t.m_Uuid.AsString(): t for t in reloaded.GetTracks()
        if t.GetNetCode() > 0 and t.m_Uuid.AsString() not in EXTRA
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

# Rectangular strip model using internal copper of 18 µm at 20 °C.
def strip_mohm(squares):
    return round(0.01724 / 0.018 * squares, 6)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": [length, shoulder_length + wide_length],
    "widened_length_mm": wide_length,
    "width_mm": [OLD_WIDTH, WIDTH],
    "strip_mohm": [strip_mohm(length / OLD_WIDTH), strip_mohm(shoulder_length / OLD_WIDTH + wide_length / WIDTH)],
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
