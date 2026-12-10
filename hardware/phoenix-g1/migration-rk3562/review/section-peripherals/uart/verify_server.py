"""Audit the reloaded parent and the separate USB control."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import pcbnew


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signatures(report):
    return Counter((entry["type"], entry["severity"],
                    tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in entry["items"])))
                   for entry in report["violations"])


def open_nets(report):
    return Counter(re.search(r"\[([^\]]+)\]", entry["items"][0]["description"])[1]
                   for entry in report["unconnected_items"])


def uid(item):
    return item.m_Uuid.AsString()


def groups(board):
    board.BuildConnectivity()
    conn = board.GetConnectivity()
    pending = {uid(pad): pad for fp in board.GetFootprints() for pad in fp.Pads()}
    partitions = set()
    while pending:
        key, pad = pending.popitem()
        members = {uid(item) for item in conn.GetConnectedItems(pad)} & pending.keys()
        partitions.add(tuple(sorted(members | {key})))
        for member in members:
            pending.pop(member)
    return partitions


def describe(board, item):
    def xy(position):
        return [pcbnew.ToMM(position.x), pcbnew.ToMM(position.y)]

    row = {"uuid": uid(item), "net": item.GetNetname()}
    if isinstance(item, pcbnew.PAD):
        row.update(pad=f"{item.GetParentFootprint().GetReference()}.{item.GetNumber()}",
                   xy_mm=xy(item.GetPosition()), size_mm=xy(item.GetSize()),
                   drill_mm=xy(item.GetDrillSize()), layer=item.GetLayerName())
    else:
        row.update(start_mm=xy(item.GetStart()), end_mm=xy(item.GetEnd()),
                   layer=board.GetLayerName(item.GetLayer()), width_mm=pcbnew.ToMM(item.GetWidth()))
    return row


parent, refill, combined, selector = map(Path, sys.argv[1:])
sys.path.insert(0, str(selector))
from verify_layout_delta import check_connectivity, records

name = "phy-joint.kicad_pcb"
source, saved, usb = (folder / name for folder in (parent, refill, combined))
manifest = read(parent / "../../layout-c1612-r1503.json")
assert digest(source) == digest(saved) == manifest["sha256"]
assert digest(selector / name) == read(selector / "verification.json")["pcb_sha256"]
baseline, refilled, with_usb = (read(folder / "drc.json") for folder in (parent, refill, combined))
assert signatures(baseline) == signatures(refilled) == signatures(with_usb)
assert open_nets(baseline) == open_nets(refilled) == open_nets(with_usb)
a, b, control = [pcbnew.LoadBoard(str(path)) for path in (source, saved, usb)]
before, after = groups(a), groups(b)
assert before == after
check_connectivity(control, manifest["verified_pairs"])

source_records = records(source.read_text())
usb_records = records(usb.read_text())
usb_record_diff = sorted(key for key in source_records.keys() | usb_records.keys()
                         if source_records.get(key) != usb_records.get(key))
terminals = ("U1.Y26", "U1.Y25", "J3.25", "J3.26", "U1.M25", "U1.M26",
             "R8004.1", "R8004.2", "R8002.2", "U8001.M5", "U8001.M6")
pads = [a.FindFootprintByReference(ref).FindPadByNumber(num)
        for ref, num in (key.split(".") for key in terminals)]
watch = ("563a1c9f-4bd7-4a81-9f6b-bd4602c4a1ba", "10046165-4fac-4562-9581-88476df22d9e",
         "2350ae70-185d-4248-8e2a-6651b08491d7", "0f9d3008-ffab-467d-ab0f-aa63608b6c6f")
tracks = {uid(item): item for item in a.GetTracks()}
alternatives = (
    ("U1.Y25", (50.650, 23.425), "3217745d-1d41-4f42-96e6-11d27c9c3bda"),
    ("J3.25", (68.500, .495), "06a85105-9cbd-45e2-8cbf-e2271d13fee2"),
    ("J3.26", (68.500, 3.205), "e9ab9573-d5a0-40cc-8a95-7e25b2cd26e3"),
)


def via_track_margin(pin, xy, key):
    row = describe(a, tracks[key])
    sx, sy = row["start_mm"]
    ex, ey = row["end_mm"]
    dx, dy = ex-sx, ey-sy
    fraction = max(0, min(1, ((xy[0]-sx)*dx + (xy[1]-sy)*dy) / (dx*dx + dy*dy)))
    center_distance = math.dist(xy, (sx+fraction*dx, sy+fraction*dy))
    to_copper = center_distance - row["width_mm"]/2
    return {"pin": pin, "via_xy_mm": xy, "obstacle": row,
            "via_land_to_track_signed_mm": round(to_copper-.225, 6),
            "via_hole_to_track_signed_mm": round(to_copper-.100, 6)}


storage = ("EMMC_CMD", "SOC_EMMC_CLK", "EMMC_CLK")
print(json.dumps({
    "parent_sha256": digest(source),
    "refill_sha256": digest(saved),
    "usb_combined_sha256": digest(usb),
    "unchanged_zone_records": len(a.Zones()),
    "physical_pad_groups": len(after),
    "lost_pad_groups": len(before - after),
    "new_pad_groups": len(after - before),
    "drc_signatures": sum(signatures(with_usb).values()),
    "open_joins": sum(open_nets(refilled).values()),
    "open_nets": len(open_nets(refilled)),
    "verified_layout_pairs_with_usb": len(manifest["verified_pairs"]),
    "verified_usb_pairs": 4,
    "usb_only_changed_item_count": len(usb_record_diff),
    "terminal_inventory": [describe(a, pad) for pad in pads],
    "dedicated_cmd_clk_route_counts": {net: sum(t.GetNetname() == net for t in tracks.values())
                                       for net in storage},
    "distinct_obstacle_margins": [via_track_margin(*case) for case in alternatives],
    "comparison_objects": [describe(a, tracks[key]) for key in watch],
}, indent=2))
