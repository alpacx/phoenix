"""Read-only inventory of supply pads and local return connections."""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew

path = Path(sys.argv[1])
digest = hashlib.sha256(path.read_bytes()).hexdigest()
assert digest == "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
board = pcbnew.LoadBoard(str(path))
board.BuildConnectivity()
pads = {
    f"{footprint.GetReference()}.{pad.GetNumber()}": pad
    for footprint in board.GetFootprints()
    for pad in footprint.Pads()
}
checks = (
    "C1638.1 C1638.2 U1.1M4 U1.1K3 "
    "C462.1 C462.2 C1629.1 C1629.2 C1630.1 C1630.2 U4.20 U1.1M11 U1.1M13 "
    "C1605.1 C1605.2 C1606.1 C1606.2 C1607.1 C1607.2 C1608.1 C1608.2 "
    "C1014.1 C1014.2 L1001.2 "
    "C1616.1 C1616.2 C432.1 C432.2 C442.1 C442.2 R422.1 R422.2 "
    "C452.1 C452.2 L402.2 U4.8 U4.9 "
    "C1609.1 C1609.2 C1612.1 C1612.2 C1613.1 C1613.2 C1614.1 C1614.2 "
    "C1615.1 C1615.2 U1.1G10 L401.2 U4.12 U4.13 U4.31 U4.69"
).split()
connectivity = board.GetConnectivity()
records = {}
for name in checks:
    pad = pads[name]
    connected = {
        item.m_Uuid.AsString() for item in connectivity.GetConnectedItems(pad)
    }
    connected.add(pad.m_Uuid.AsString())
    same_net_pads = sorted(
        other for other, item in pads.items()
        if item.GetNetCode() == pad.GetNetCode() and item.m_Uuid.AsString() in connected
    )
    records[name] = {
        "uuid": pad.m_Uuid.AsString(),
        "xy_mm": [pcbnew.ToMM(value) for value in pad.GetPosition()],
        "layer": board.GetLayerName(pad.GetLayer()),
        "net": pad.GetNetname(),
        "same_net_pad_count": len(same_net_pads),
        "other_audited_pads": sorted(set(same_net_pads).intersection(checks) - {name}),
    }
print(json.dumps({"pcb_sha256": digest, "pads": records}, indent=2))
