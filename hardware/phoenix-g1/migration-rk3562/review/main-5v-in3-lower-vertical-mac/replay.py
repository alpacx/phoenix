"""Reproduce the +5V_MAIN In3.Cu lower vertical link and verify the reloaded coupon."""
from collections import Counter
import math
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

ORIGINAL = "bd1bb943-e671-49c6-ae74-356fe5840a2e"
NORTH = "00b38d1b-3d8f-4d52-9045-7be4c4360313"
SOUTH = "8ea2841d-9622-4f11-b924-3bfd3d787e25"
NORTH_RAMP = "d930e946-526d-4aee-b791-1df86c82da3f"
SOUTH_RAMP = "828ead52-3528-4943-b06c-0c997f045dac"
ADDED = {NORTH, NORTH_RAMP, SOUTH_RAMP, SOUTH}
OLD_WIDTH = 1.00
WIDTH = 1.32
START = (52.50, 24.05)
NORTH_JOINT = (52.50, 25.02)
FIRST = (52.68, 25.20)
LAST = (52.68, 26.00)
SOUTH_JOINT = (52.50, 26.18)
END = (52.50, 27.35)

# The straight tails duplicate the original copper. Bound the three new shapes,
# including the semicircular ends, to the registered window.
for start, end, width in (
    (NORTH_JOINT, FIRST, OLD_WIDTH),
    (FIRST, LAST, WIDTH),
    (LAST, SOUTH_JOINT, OLD_WIDTH),
):
    radius = width / 2
    assert min(start[0], end[0]) - radius >= 51.65
    assert max(start[0], end[0]) + radius <= 53.35
    assert min(start[1], end[1]) - radius >= 24.45
    assert max(start[1], end[1]) + radius <= 27.05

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


def section(block, start, end, width, uuid):
    return (block.replace(f"(start {START[0]:g} {START[1]:g})", f"(start {start[0]:g} {start[1]:g})")
            .replace(f"(end {END[0]:g} {END[1]:g})", f"(end {end[0]:g} {end[1]:g})")
            .replace("(width 1)", f"(width {width:g})")
            .replace(ORIGINAL, uuid))


def replacement(block):
    return {
        NORTH: section(block, START, NORTH_JOINT, OLD_WIDTH, NORTH),
        NORTH_RAMP: section(block, NORTH_JOINT, FIRST, OLD_WIDTH, NORTH_RAMP),
        ORIGINAL: section(block, FIRST, LAST, WIDTH, ORIGINAL),
        SOUTH_RAMP: section(block, LAST, SOUTH_JOINT, OLD_WIDTH, SOUTH_RAMP),
        SOUTH: section(block, SOUTH_JOINT, END, OLD_WIDTH, SOUTH),
    }


def verify_only_span(before, after):
    old, new = before.read_text(), after.read_text()
    baseline = records(old)[ORIGINAL]
    blocks = records(new)
    for uuid, expected in replacement(baseline).items():
        assert blocks[uuid] == expected
        new = new.replace(expected, baseline if uuid == ORIGINAL else "", 1)
    assert old == new  # Also compares all filled zone polygons, including In1/In4.


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
track = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
assert board.GetLayerName(track.GetLayer()) == "In3.Cu" and track.GetNetname() == "+5V_MAIN"
assert tuple(track.GetStart()) == (52500000, 24050000)
assert tuple(track.GetEnd()) == (52500000, 27350000)
assert track.GetWidth() == pcb.FromMM(OLD_WIDTH)
length = pcb.ToMM(track.GetLength())
text = parent.read_text()
block = records(text)[ORIGINAL]
candidate.write_text(text.replace(block, "".join(replacement(block).values()), 1))
verify_only_span(parent, candidate)

refill_parent = project("refill-parent")
refill_candidate = project("refill-candidate")
shutil.copyfile(parent, refill_parent)
shutil.copyfile(candidate, refill_candidate)
old_drc = measure(refill_parent, refill=True)
new_drc = measure(refill_candidate, refill=True)
assert old_drc == new_drc, list((new_drc[0] - old_drc[0]).elements())
assert measure(refill_candidate) == new_drc
verify_only_span(refill_parent, refill_candidate)
assert sum(old_drc[0].values()) == 121
assert sum(old_drc[1].values()) == 289 and len(old_drc[1]) == 189


def local_islands(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    connectivity = reloaded.GetConnectivity()
    def connected(item):
        return {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(item)} - ADDED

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
            if 50500000 <= x <= 55000000 and 23800000 <= y <= 27900000:
                island = connected(item)
                assert island and branch.isdisjoint(island)
                grounds[item.m_Uuid.AsString()] = island
    assert grounds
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
        if t.GetNetCode() > 0 and t.m_Uuid.AsString() not in ADDED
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
        frozenset(groups[ORIGINAL if item["uuid"] in ADDED else item["uuid"]] for item in marker["items"])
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

# Rectangular strip model using internal copper of 15.2 µm at 20 °C.
def strip_mohm(sections):
    return round(0.01724 / 0.0152 * sum(span / width for span, width in sections), 6)


wide_length = math.dist(FIRST, LAST)
tail_length = sum(math.dist(a, b) for a, b in ((START, NORTH_JOINT),
    (NORTH_JOINT, FIRST), (LAST, SOUTH_JOINT), (SOUTH_JOINT, END)))
reloaded = pcb.LoadBoard(str(refill_candidate))
reloaded.BuildConnectivity()
tracks = {item.m_Uuid.AsString(): item for item in reloaded.GetTracks()}
assert ADDED <= {item.m_Uuid.AsString() for item in
                 reloaded.GetConnectivity().GetConnectedItems(tracks[ORIGINAL])}


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": length,
    "narrow_length_mm": tail_length,
    "widened_length_mm": wide_length,
    "width_mm": [OLD_WIDTH, WIDTH],
    "strip_mohm": [strip_mohm([(length, OLD_WIDTH)]),
                   strip_mohm([(tail_length, OLD_WIDTH), (wide_length, WIDTH)])],
    "drc_fingerprints_preserved": 121,
    "new_drc_violations": 0,
    "layout_pairs": len(manifest["verified_pairs"]),
    "usb_pairs": 4,
    "edited_branch_pads": local[-1],
    "nearby_ground_vias_verified": len(local[-2]),
    "openings": [289, 289],
    "open_nets": len(old_drc[1]),
    "electrical_pad_groups_preserved": pad_group_count,
    "copper_groups_preserved": len(set(groups.values())),
    "opening_island_pairs_preserved": len(opening_islands),
    "changed_ground_plane_geometry": False,
    "candidate_closures": 0,
    "adopted_closures": 0,
}, indent=2, sort_keys=True) + "\n")
