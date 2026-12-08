"""Reproduce the +5V_MAIN In3.Cu east span and verify the reloaded coupon."""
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

ORIGINAL = "a683aaed-8833-4014-b8bb-21ad98c3b15c"
START = pcb.VECTOR2I(70750000, 13000000)
END = pcb.VECTOR2I(66450000, 13000000)
SPLIT = pcb.VECTOR2I(67650000, 13000000)
TAIL = "85102e97-a2d9-4aea-a17e-0bdfc11fd143"
GROUND = "a948e7ce-969b-4ba6-9cf3-8788cdb6985b"
OLD_WIDTH = 1.0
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


def verify_only_span(before, after):
    old = before.read_text()
    new = after.read_text()
    baseline = records(old)[ORIGINAL]
    blocks = records(new)
    assert blocks[ORIGINAL] == baseline.replace("(end 66.45 13)", "(end 67.65 13)").replace(
        "(width 1)", "(width 1.25)"
    )
    assert blocks[TAIL] == baseline.replace("(start 70.75 13)", "(start 67.65 13)").replace(
        ORIGINAL, TAIL
    )
    assert old == new.replace(blocks[ORIGINAL], baseline, 1).replace(blocks[TAIL], "", 1)


parent = project("parent")
candidate = project("candidate")
uniform = project("uniform")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
track = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
assert board.GetLayerName(track.GetLayer()) == "In3.Cu" and track.GetNetname() == "+5V_MAIN"
assert track.GetStart() == START and track.GetEnd() == END
assert track.GetWidth() == pcb.FromMM(OLD_WIDTH)
length = pcb.ToMM(track.GetLength())
track.SetWidth(pcb.FromMM(WIDTH))
pcb.SaveBoard(str(uniform), board)
original = measure(parent)
uniform_drc = measure(uniform)
new_uniform = uniform_drc[0] - original[0]
assert new_uniform == Counter({("clearance", "error", (
    (ORIGINAL, 70.75, 13.0), (GROUND, 66.8, 14.0),
)): 1})
assert original[0] - uniform_drc[0] == Counter()
assert uniform_drc[1] == original[1]

# Keep the original axis and preserve the narrow end next to the fixed ground via.
text = parent.read_text()
block = records(text)[ORIGINAL]
widened = block.replace("(end 66.45 13)", "(end 67.65 13)").replace("(width 1)", "(width 1.25)")
tail = block.replace("(start 70.75 13)", "(start 67.65 13)").replace(ORIGINAL, TAIL)
candidate.write_text(text.replace(block, widened + tail, 1))
verify_only_span(parent, candidate)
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
            if 65000000 <= x <= 72000000 and 11000000 <= y <= 15000000:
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
        frozenset(groups[ORIGINAL if item["uuid"] == TAIL else item["uuid"]] for item in marker["items"])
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


tail_length = pcb.ToMM(SPLIT.x - END.x)
reloaded = pcb.LoadBoard(str(refill_candidate))
reloaded.BuildConnectivity()
tracks = {item.m_Uuid.AsString(): item for item in reloaded.GetTracks()}
assert TAIL in {item.m_Uuid.AsString() for item in
                reloaded.GetConnectivity().GetConnectedItems(tracks[ORIGINAL])}
assert tracks[TAIL].GetStart() == SPLIT and tracks[TAIL].GetEnd() == END
assert tracks[TAIL].GetWidth() == pcb.FromMM(OLD_WIDTH)


(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": length,
    "uniform_rejected_drc_signatures": list(new_uniform.elements()),
    "narrow_length_mm": tail_length,
    "widened_length_mm": round(length - tail_length, 6),
    "width_mm": [OLD_WIDTH, WIDTH],
    "strip_mohm": [strip_mohm([(length, OLD_WIDTH)]),
                   strip_mohm([(tail_length, OLD_WIDTH), (length - tail_length, WIDTH)])],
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
