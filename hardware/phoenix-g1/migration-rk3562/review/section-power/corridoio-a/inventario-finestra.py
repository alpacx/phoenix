"""Read-only KiCad inventory for PWR-LOAD-CORRIDOR-A."""
import hashlib
import json
import sys
from pathlib import Path

import pcbnew as p

source = Path(sys.argv[1])
digest = hashlib.sha256(source.read_bytes()).hexdigest()
assert digest == "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
board = p.LoadBoard(str(source))
window = p.BOX2I(p.VECTOR2I(35_700_000, 21_800_000), p.VECTOR2I(5_700_000, 3_900_000))
targets = {
    "ritorno_dedicato": "33d0e07b-c972-4dbf-be25-db3cc12dccab",
    "ostacolo_GND": "78e3d5a3-c392-4562-aca2-5590bcd3f969",
    "dorsale_In2": "44d2dbac-eba3-49aa-94e0-daf6c0550954",
}
tracks = {item.m_Uuid.AsString(): item for item in board.GetTracks()}


def xy(position):
    return [p.ToMM(position.x), p.ToMM(position.y)]


def item_info(item):
    return {
        "uuid": item.m_Uuid.AsString(),
        "net": item.GetNetname(),
        "layer": board.GetLayerName(item.GetParentFootprint().GetLayer() if isinstance(item, p.PAD) else item.GetLayer()),
        "xy_mm": xy(item.GetPosition()),
    }


def track_info(item):
    return dict(item_info(item), start_mm=xy(item.GetStart()), end_mm=xy(item.GetEnd()),
                width_mm=p.ToMM(item.GetWidth(item.GetLayer()) if isinstance(item, p.PCB_VIA) else item.GetWidth()), contained=window.Contains(item.GetBoundingBox()))


objects = {}
for name, uid in targets.items():
    item = tracks[uid]
    neighbors = [
        track_info(other) for other in tracks.values()
        if other != item and other.GetNetCode() == item.GetNetCode()
        and other.IsOnLayer(item.GetLayer())
        and item.GetEffectiveShape(item.GetLayer()).Collide(other.GetEffectiveShape(item.GetLayer()), 0)
    ]
    objects[name] = dict(track_info(item), touching_same_net=sorted(neighbors, key=lambda row: row["uuid"]))

pads = {}
for reference, numbers in {"C1638": ("1", "2"), "U1": ("1M4", "1K3")}.items():
    footprint = board.FindFootprintByReference(reference)
    for number in numbers:
        pads[f"{reference}.{number}"] = item_info(footprint.FindPadByNumber(number))

uart = [track_info(item) for item in tracks.values()
        if window.Intersects(item.GetBoundingBox())
        and any(word in item.GetNetname().upper() for word in ("UART", "DEBUG_RX", "DEBUG_TX"))]
print(json.dumps({
    "parent_sha256": digest,
    "window_mm": [35.70, 21.80, 41.40, 25.70],
    "objects": objects,
    "pads": pads,
    "uart_bbox_candidates": sorted(uart, key=lambda row: row["uuid"]),
}, indent=2))
