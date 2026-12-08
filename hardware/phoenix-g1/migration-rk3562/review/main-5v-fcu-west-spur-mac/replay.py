"""Reproduce the +5V_MAIN F.Cu west spur and verify the reloaded coupon."""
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
    "33d5f933-c704-4863-80ce-37c54d898791": ((15.4, 29.75), (15.4, 30.25)),
    "90ea6bbd-a6a4-4707-aa8d-b42859f26b9a": ((15.4, 30.25), (15.4, 30.75)),
}
ORIGINAL = next(iter(SPANS))
OLD_WIDTH = 0.25
WIDTH = 0.40
LOWER = "90ea6bbd-a6a4-4707-aa8d-b42859f26b9a"
TAIL = "da286043-88b6-49e8-99bf-f59572d0e615"
SPLIT = 30.50
SCOPE = (15.12, 29.47, 15.68, 31.03)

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


def widen(block):
    assert block.count("(width 0.25)") == 1
    return block.replace("(width 0.25)", f"(width {WIDTH:g})")


def replacement_blocks(text):
    blocks = records(text)
    lower = blocks[LOWER]
    return {
        ORIGINAL: widen(blocks[ORIGINAL]),
        LOWER: widen(lower).replace("(end 15.4 30.75)", "(end 15.4 30.5)"),
        TAIL: lower.replace("(start 15.4 30.25)", "(start 15.4 30.5)").replace(LOWER, TAIL),
    }


def widen_spans(text):
    blocks = records(text)
    replacements = replacement_blocks(text)
    return text.replace(blocks[ORIGINAL], replacements[ORIGINAL], 1).replace(
        blocks[LOWER], replacements[LOWER] + replacements[TAIL], 1
    )


def verify_only_span(before, after):
    old, new = before.read_text(), after.read_text()
    old_blocks, new_blocks = records(old), records(new)
    expected = replacement_blocks(old)
    assert {uuid: new_blocks[uuid] for uuid in expected} == expected
    for uuid in expected:
        if uuid in old_blocks:
            old = old.replace(old_blocks[uuid], "", 1)
        new = new.replace(new_blocks[uuid], "", 1)
    assert old == new


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
tracks = {track.m_Uuid.AsString(): track for track in board.GetTracks()}
length = 0.0
for uuid, (start, end) in SPANS.items():
    track = tracks[uuid]
    assert board.GetLayerName(track.GetLayer()) == "F.Cu" and track.GetNetname() == "+5V_MAIN"
    assert tuple(track.GetStart()) == tuple(pcb.FromMM(mm) for mm in start)
    assert tuple(track.GetEnd()) == tuple(pcb.FromMM(mm) for mm in end)
    assert track.GetWidth() == pcb.FromMM(OLD_WIDTH)
    radius = WIDTH / 2
    assert SCOPE[0] <= start[0] - radius <= start[0] + radius <= SCOPE[2]
    assert SCOPE[1] <= start[1] - radius <= end[1] + radius <= SCOPE[3]
    length += pcb.ToMM(track.GetLength())
candidate.write_text(widen_spans(parent.read_text()))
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
        return {obj.m_Uuid.AsString() for obj in connectivity.GetConnectedItems(item)} - {TAIL}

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
            if 13500000 <= x <= 17000000 and 28000000 <= y <= 32500000:
                island = connected(item)
                assert island and branch.isdisjoint(island)
                grounds[item.m_Uuid.AsString()] = island
    assert grounds
    return branch, grounds, local_pads


def check_tail(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    tracks = {track.m_Uuid.AsString(): track for track in reloaded.GetTracks()}
    tail = tracks[TAIL]
    assert tail.GetNetname() == "+5V_MAIN"
    assert reloaded.GetLayerName(tail.GetLayer()) == "F.Cu"
    assert tuple(tail.GetStart()) == tuple(pcb.FromMM(mm) for mm in (15.4, SPLIT))
    assert tuple(tail.GetEnd()) == tuple(pcb.FromMM(mm) for mm in SPANS[LOWER][1])
    assert tail.GetWidth() == pcb.FromMM(OLD_WIDTH)
    members = reloaded.GetConnectivity().GetConnectedItems(tail)
    assert {ORIGINAL, LOWER} <= {item.m_Uuid.AsString() for item in members}


check_tail(refill_candidate)
local = local_islands(refill_candidate)
assert local_islands(refill_parent) == local

def connectivity_snapshot(path):
    reloaded = pcb.LoadBoard(str(path))
    reloaded.BuildConnectivity()
    connectivity = reloaded.GetConnectivity()
    pads = {p.m_Uuid.AsString(): p for p in reloaded.GetPads() if p.GetNetCode() > 0}
    objects = pads | {
        t.m_Uuid.AsString(): t for t in reloaded.GetTracks()
        if t.GetNetCode() > 0 and t.m_Uuid.AsString() != TAIL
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
    wide_length = SPLIT - SPANS[ORIGINAL][0][1]
    return round(0.01724 / 0.035 * (wide_length / width + (length - wide_length) / OLD_WIDTH), 6)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": length,
    "width_mm": [OLD_WIDTH, WIDTH],
    "widened_length_mm": 0.75,
    "tail_length_mm": 0.25,
    "tail_connected": True,
    "strip_mohm": [strip_mohm(OLD_WIDTH), strip_mohm(WIDTH)],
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
