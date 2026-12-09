"""Replay the private W5/W8 + Y8 copper coupon on the adopted checkpoint."""
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

output = Path(sys.argv[1]).resolve()
layout = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, digest, records, write_combined_layout

manifest = json.loads((layout / "layout-c1612-r1503.json").read_text())
source = layout / manifest["board"]
assert digest(source) == manifest["sha256"]
y8 = "60a485c6-aad2-4373-ad08-c45f737a032c"
north = "2bde417a-4b15-4131-a1e1-f0cb57439dd4"
south = "3aed9a38-95f9-403b-be39-33a601c39976"
pairs = [("U2.W5", "L403.2"), ("U2.W8", "L403.2"), ("U2.Y8", "U4.69")]


def project(directory, template):
    directory.mkdir(parents=True)
    for extension in ("kicad_pro", "kicad_dru"):
        name = f"phy-joint.{extension}"
        shutil.copyfile(template / name, directory / name)
    libraries = (template / "fp-lib-table").read_text()
    (directory / "fp-lib-table").write_text(libraries.replace("${KIPRJMOD}", str(template)))
    return directory / source.name


def track_id(track):
    return track.m_Uuid.AsString()


def coordinates(point):
    return pcb.ToMM(point.x), pcb.ToMM(point.y)


def drc(path, result):
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(result), str(path)],
                   capture_output=True, check=True)
    return json.loads(result.read_text())


def signature(marker):
    return (marker["type"], marker["severity"], tuple(sorted(
        (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in marker["items"]
    )))


def connected(board, first, second):
    def pad(key):
        reference, number = key.split(".")
        return board.FindFootprintByReference(reference).FindPadByNumber(number)
    return any(track_id(item) == track_id(pad(second))
               for item in board.GetConnectivity().GetConnectedItems(pad(first)))


def ground(board, layer):
    copper = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            copper.BooleanAdd(zone.GetFilledPolysList(layer))
    return copper


candidate = project(output / "coupon", source.parent)
shutil.copyfile(source, candidate)
board = pcb.LoadBoard(str(candidate))
tracks = {track_id(track): track for track in board.GetTracks()}
original = tracks[y8]
assert original.GetNetname() == "GND" and original.GetLayer() == pcb.F_Cu
assert coordinates(original.GetEnd()) == (30.175, 14.525)
assert coordinates(original.GetStart()) == (31.1, 14.525)
assert all(tracks[key].GetNetname() == "+1V1_LPDDR4" for key in (north, south))
net = original.GetNet()
splice = (30.6, 14.525)
original.SetStart(pcb.VECTOR2I(*(pcb.FromMM(value) for value in splice)))
paths = (
    (net, [splice, (30.8, 14.725), (30.9, 14.725), (31.1, 14.525)]),
    (tracks[north].GetNet(), [coordinates(tracks[north].GetStart()),
                             (30.65, 14.31), (30.65, 14.75),
                             coordinates(tracks[south].GetStart())]),
)
ids = {}
for path_index, (net, points) in enumerate(paths):
    assert all(30.60 <= x <= 31.60 and 13.60 <= y <= 15.60 for x, y in points)
    for index, (start, end) in enumerate(zip(points, points[1:])):
        track = pcb.PCB_TRACK(board)
        track.SetNet(net)
        track.SetLayer(pcb.F_Cu)
        track.SetWidth(pcb.FromMM(.20))
        track.SetStart(pcb.VECTOR2I(*(pcb.FromMM(value) for value in start)))
        track.SetEnd(pcb.VECTOR2I(*(pcb.FromMM(value) for value in end)))
        board.Add(track)
        ids[track_id(track)] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/u2-y8/{path_index}/{index}"))
pcb.SaveBoard(str(candidate), board)
saved = candidate.read_text()
for old, new in ids.items():
    saved = saved.replace(old, new)
candidate.write_text(saved)
board = pcb.LoadBoard(str(candidate))
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(candidate), board)

before = records(source.read_text())
after = records(candidate.read_text())
assert before.keys() <= after.keys()
assert after.keys() - before.keys() == set(ids.values())
assert {key for key in before if before[key] != after[key]} == {y8}
baseline = drc(source, output / "baseline.json")
report = drc(candidate, output / "coupon.json")
old_drc = Counter(map(signature, baseline["violations"]))
new_drc = Counter(map(signature, report["violations"]))
old_opens = set(map(signature, baseline["unconnected_items"]))
new_opens = set(map(signature, report["unconnected_items"]))
assert len(old_opens) == manifest["remaining_minimum_joins"]
island = "88b126f7-765b-405f-b169-58b527ba5e8f"
recorded = json.loads((layout / manifest["drc"]).read_text())
target_marker, = [signature(marker) for marker in recorded["unconnected_items"]
                  if {item["uuid"] for item in marker["items"]} == {island, south}]
assert target_marker not in new_opens

parent = pcb.LoadBoard(str(source))
reloaded = pcb.LoadBoard(str(candidate))
for board in (parent, reloaded):
    board.BuildConnectivity()
history = manifest["verified_pairs"]
lost_pairs = [pair for pair in history if not connected(reloaded, *pair)]
returns = {}
for layer in (pcb.In1_Cu, pcb.In4_Cu):
    old, new = ground(parent, layer), ground(reloaded, layer)
    assert old.Area() > 0 and new.Area() > 0
    lost, gained = pcb.SHAPE_POLY_SET(old), pcb.SHAPE_POLY_SET(new)
    lost.BooleanSubtract(new)
    gained.BooleanSubtract(old)
    returns[parent.GetLayerName(layer)] = [lost.Area() / 1e12, gained.Area() / 1e12]

usb_board = project(output / "usb", selector)
base = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
write_combined_layout(base, candidate, selector / source.name, usb_board)
check_connectivity(pcb.LoadBoard(str(usb_board)), [*history, *pairs])
print(json.dumps({
    "parent_sha256": digest(source),
    "coupon_sha256": digest(candidate),
    "opens": [len(old_opens), len(new_opens)],
    "removed_target_marker": target_marker,
    "drc": [sum(old_drc.values()), sum(new_drc.values())],
    "missing_drc": sorted((old_drc - new_drc).elements()),
    "new_drc": sorted((new_drc - old_drc).elements()),
    "previous_pairs": len(history),
    "lost_pairs": lost_pairs,
    "target_pairs": {f"{a}–{b}": [connected(parent, a, b), connected(reloaded, a, b)]
                     for a, b in pairs},
    "pmic_switch_U4.25_to_L403.1": [connected(parent, "U4.25", "L403.1"),
                                   connected(reloaded, "U4.25", "L403.1")],
    "usb_selector_pairs": 4,
    "ground_lost_gained_mm2": returns,
    "added_copper_mm_mohm_at_35um": [
        [length, length * 1.724e-8 * 1e3 / (.20 * 35e-6)]
        for _, points in paths
        for length in [sum(((x1-x0)**2 + (y1-y0)**2)**.5
                           for (x0, y0), (x1, y1) in zip(points, points[1:]))]
    ],
}, indent=2))
