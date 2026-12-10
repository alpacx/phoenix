"""Record original launch, capacitor and return geometry before dry screening."""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb

path = Path(sys.argv[1])
board = pcb.LoadBoard(str(path))
digest = hashlib.sha256(path.read_bytes()).hexdigest()
assert digest == "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"

parts = {
    "C1638": ("1", "2"),
    "U1": ("1M4", "1K3"),
    "C1607": ("1", "2"),
    "L1001": ("2",),
    "C1613": ("1", "2"),
    "C1615": ("1", "2"),
    "L401": ("2",),
    "C1612": ("1",),
}
tracks = {
    "33d0e07b-c972-4dbf-be25-db3cc12dccab",
    "44d2dbac-eba3-49aa-94e0-daf6c0550954",
    "decd2621-ad18-4a23-aa33-46a4ade955a5",
    "42e93018-f870-488f-a7b6-9c3fdad2048d",
    "f3929179-076d-4e80-a6ed-9e921c66e494",
}

def identify(item):
    return {
        "uuid": item.m_Uuid.AsString(),
        "xy_nm": list(item.GetPosition()),
        "layer": board.GetLayerName(item.GetLayer()),
    }

placements = {}
for ref, numbers in parts.items():
    part = board.FindFootprintByReference(ref)
    pads = [part.FindPadByNumber(number) for number in numbers]
    placements[ref] = {
        **identify(part),
        "rotation_deg": part.GetOrientationDegrees(),
        "pads": {pad.GetNumber(): {**identify(pad), "net": pad.GetNetname()} for pad in pads},
    }

copper = []
for track in board.GetTracks():
    if track.m_Uuid.AsString() in tracks:
        copper.append({
            **identify(track),
            "start_nm": list(track.GetStart()),
            "end_nm": list(track.GetEnd()),
            "net": track.GetNetname(),
            "width_nm": track.GetWidth(pcb.F_Cu) if isinstance(track, pcb.PCB_VIA) else track.GetWidth(),
        })
assert len(copper) == len(tracks)
print(json.dumps({
    "parent_sha256": digest,
    "placements": placements,
    "copper": sorted(copper, key=lambda row: row["uuid"]),
}, indent=2))
