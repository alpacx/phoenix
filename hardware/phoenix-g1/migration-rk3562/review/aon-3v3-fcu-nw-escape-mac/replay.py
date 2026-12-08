"""Reproduce the +3V3_AON F.Cu northwest escape and verify the reloaded coupon."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pcbnew as pcb

default_layout = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
layout = Path(os.environ.get("PHOENIX_CAD_LAYOUT", default_layout)).resolve()
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, digest, records, write_combined_layout

ORIGINAL = "70823891-645e-4c6a-bb17-8cb5de9c6e4a"
START, END = (4.9, 11.2), (4.35, 10.65)
APPROACH, ENTRY = (4.80, 11.10), (4.76, 11.08)
EXIT, DEPARTURE = (4.50, 10.82), (4.44, 10.74)
OLD_WIDTH = 0.20
WIDTH = 0.24
SCOPE = (4.24, 10.54, 5.02, 11.32)
FORWARD = "cdd897c7-b32f-5111-b29a-715d8e748454"
TAIL = "150b39e2-fd86-511b-9bda-de21ae75b728"
RAMP_IN = "e9a36e57-2806-56ae-ac5f-a32cabddc186"
RAMP_OUT = "3c767c4e-b597-5954-8e92-0d3f3bc86a8d"
EXTRA = {FORWARD, TAIL, RAMP_IN, RAMP_OUT}
SEGMENTS = {
    ORIGINAL: (START, APPROACH, OLD_WIDTH),
    RAMP_IN: (APPROACH, ENTRY, OLD_WIDTH),
    FORWARD: (ENTRY, EXIT, WIDTH),
    RAMP_OUT: (EXIT, DEPARTURE, OLD_WIDTH),
    TAIL: (DEPARTURE, END, OLD_WIDTH),
}

manifest = json.loads((layout / "layout-eth-cfg-ext-lcsc.json").read_text())
source = layout / manifest["board"]
out = Path(sys.argv[1]).resolve()
out.mkdir()
assert digest(source) == manifest["sha256"] == "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"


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
    def xy(point):
        return " ".join(f"{coordinate:.6f}".rstrip("0").rstrip(".") for coordinate in point)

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
    assert track.GetLayer() == pcb.F_Cu and track.GetNetname() == "+3V3_AON"
    assert tuple(track.GetStart()) == tuple(round(mm * 1_000_000) for mm in start)
    assert tuple(track.GetEnd()) == tuple(round(mm * 1_000_000) for mm in end)
    assert track.GetWidth() == round(width * 1_000_000)


parent = project("parent")
candidate = project("candidate")
board = pcb.LoadBoard(str(source))
pcb.SaveBoard(str(parent), board)
original = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == ORIGINAL)
verify_track(original, START, END, OLD_WIDTH)
length = pcb.ToMM(original.GetLength())

# Unchanged 0.20 mm shoulders retain the original envelope outside the lot.
left, top, right, bottom = map(pcb.FromMM, SCOPE)
for point, width in ((APPROACH, OLD_WIDTH), (ENTRY, WIDTH),
                     (EXIT, WIDTH), (DEPARTURE, OLD_WIDTH)):
    radius = pcb.FromMM(width) // 2
    x, y = map(pcb.FromMM, point)
    assert left <= x - radius and x + radius <= right
    assert top <= y - radius and y + radius <= bottom
candidate.write_text(route(parent.read_text()))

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
        (via.GetPosition().x - pcb.FromMM((ENTRY[0] + EXIT[0]) / 2)) ** 2
        + (via.GetPosition().y - pcb.FromMM((ENTRY[1] + EXIT[1]) / 2)) ** 2,
        via.m_Uuid.AsString(),
    ))[:4]
    grounds = {via.m_Uuid.AsString(): connected(via) for via in nearest}
    assert len(grounds) == 4 and all(island and branch.isdisjoint(island) for island in grounds.values())
    return branch - EXTRA, grounds, local_pads


local = local_islands(refill_candidate)
assert local_islands(refill_parent) == local
candidate_length = sum(pcb.ToMM(tracks[uuid].GetLength()) for uuid in SEGMENTS)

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

# Sample the widened stripe across its width on both internal GND layers.
# Full board comparison above also checks unchanged filled zone geometry.
def reference_coverage(board, entry, exit, width):
    ground = [zone for zone in board.Zones() if zone.GetNetname() == "GND"]
    dx, dy = exit[0] - entry[0], exit[1] - entry[1]
    span = (dx * dx + dy * dy) ** 0.5
    normal_x, normal_y = -dy / span, dx / span
    points = [
        pcb.VECTOR2I(
            pcb.FromMM(entry[0] + dx * along / 100 + normal_x * width * across / 20),
            pcb.FromMM(entry[1] + dy * along / 100 + normal_y * width * across / 20),
        )
        for along in range(101) for across in range(-10, 11)
    ]
    return {
        board.GetLayerName(layer): [
            sum(any(zone.HitTestFilledArea(layer, point) for zone in ground if zone.IsOnLayer(layer))
                for point in points),
            len(points),
        ]
        for layer in (pcb.In1_Cu, pcb.In4_Cu)
    }


# Rectangular strip model using external copper of 35 µm at 20 °C.
def strip_mohm(squares):
    return round(0.01724 / 0.035 * squares, 6)


parent_coverage = reference_coverage(
    pcb.LoadBoard(str(refill_parent)), (4.77, 11.07), (4.51, 10.81), OLD_WIDTH
)
coverage = reference_coverage(loaded, ENTRY, EXIT, WIDTH)
assert all(coverage[layer][0] >= parent_coverage[layer][0] for layer in coverage), (
    parent_coverage, coverage
)
before_resistance = strip_mohm(length / OLD_WIDTH)
after_resistance = strip_mohm((candidate_length - wide_length) / OLD_WIDTH + wide_length / WIDTH)
assert after_resistance < before_resistance

(out / "evidence.json").write_text(json.dumps({
    "parent_sha256": digest(source),
    "refilled_sha256": digest(refill_candidate),
    "length_mm": [length, candidate_length],
    "widened_length_mm": wide_length,
    "width_mm": [OLD_WIDTH, WIDTH],
    "strip_mohm": [before_resistance, after_resistance],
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
    "ground_reference_samples_covered_and_total": {"parent": parent_coverage, "candidate": coverage},
    "candidate_closures": 0,
    "adopted_closures": 0,
}, indent=2, sort_keys=True) + "\n")
