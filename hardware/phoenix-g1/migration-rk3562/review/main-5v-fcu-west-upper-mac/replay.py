"""Reproduce the +5V_MAIN F.Cu west upper link and verify the reloaded coupon."""
from collections import Counter
import json
from math import dist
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

ORIGINAL = "244fc314-5b36-42ae-850a-0760bdbb8f11"
OLD_WIDTH = 0.50
WIDTH = 0.65
POINTS = ((16.3, 30.25), (16.41, 30.36), (16.41, 31.19), (16.3, 31.3))
WIDTHS = (OLD_WIDTH, WIDTH, OLD_WIDTH)
IDS = (ORIGINAL, "f247a287-5aff-4e06-9d40-cc70884fbec5", "209a3106-75dd-41ac-96ad-d56ac7ea88e6")
START = (16.3, 30.25)
END = (16.3, 31.3)
SCOPE = (15.85, 29.80, 16.75, 31.75)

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


def route(block):
    assert block.count("(width 0.5)") == 1
    segments = {}
    for uuid, start, end, width in zip(IDS, POINTS, POINTS[1:], WIDTHS):
        segment = re.sub(r"\(start [^)]+\)", f"(start {start[0]:g} {start[1]:g})", block)
        segment = re.sub(r"\(end [^)]+\)", f"(end {end[0]:g} {end[1]:g})", segment)
        segments[uuid] = segment.replace("(width 0.5)", f"(width {width:g})").replace(ORIGINAL, uuid)
    return segments


def verify_only_span(before, after):
    old, new = before.read_text(), after.read_text()
    original = records(old)[ORIGINAL]
    expected = route(original)
    assert {uuid: records(new)[uuid] for uuid in IDS} == expected
    for uuid, segment in expected.items():
        new = new.replace(segment, original if uuid == ORIGINAL else "", 1)
    assert old == new


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
track = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
assert board.GetLayerName(track.GetLayer()) == "F.Cu" and track.GetNetname() == "+5V_MAIN"
assert tuple(track.GetStart()) == tuple(pcb.FromMM(mm) for mm in START)
assert tuple(track.GetEnd()) == tuple(pcb.FromMM(mm) for mm in END)
assert track.GetWidth() == pcb.FromMM(OLD_WIDTH)
assert POINTS[0] == START and POINTS[-1] == END
for start, end, width in zip(POINTS, POINTS[1:], WIDTHS):
    radius = width / 2
    for x, y in (start, end):
        assert SCOPE[0] + radius <= x <= SCOPE[2] - radius
        assert SCOPE[1] + radius <= y <= SCOPE[3] - radius
length = pcb.ToMM(track.GetLength())
text = parent.read_text()
block = records(text)[ORIGINAL]
candidate.write_text(text.replace(block, "".join(route(block).values()), 1))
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
        return {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(item)} - set(IDS[1:])

    track = next(t for t in reloaded.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
    branch = connected(track)
    if path == refill_candidate:
        assert set(IDS[1:]) <= {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(track)}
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
            if 13000000 <= x <= 18000000 and 29000000 <= y <= 34000000:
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
        if t.GetNetCode() > 0 and t.m_Uuid.AsString() not in IDS[1:]
    }
    groups = {}
    for uuid, item in objects.items():
        if uuid in groups:
            continue
        members = {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(item)} - set(IDS[1:])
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
def strip_mohm(squares):
    return round(0.01724 / 0.035 * squares, 6)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": length,
    "width_mm": [OLD_WIDTH, WIDTH],
    "candidate_points_mm": POINTS,
    "candidate_segment_widths_mm": WIDTHS,
    "strip_mohm": [strip_mohm(length / OLD_WIDTH), strip_mohm(sum(
        dist(start, end) / width for start, end, width in zip(POINTS, POINTS[1:], WIDTHS)
    ))],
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
