from collections import Counter
import json
from pathlib import Path
import sys
import pcbnew

root = Path("/repo/hardware/phoenix-g1/migration-rk3562/experiments")
layout = root / "phy-power-parallel"
checkpoint = json.loads((layout / "layout-eth-cfg-ext.json").read_text())
before = layout / checkpoint["board"]
after = Path(sys.argv[1])
pairs = checkpoint["verified_pairs"]

def checks(path):
    board = pcbnew.LoadBoard(str(path))
    board.BuildConnectivity()
    islands = {}
    def pad(key):
        ref, pin = key.split(".")
        return board.FindFootprintByReference(ref).FindPadByNumber(pin)
    def connected(a, b):
        if a not in islands:
            islands[a] = {obj.m_Uuid.AsString()
                          for obj in board.GetConnectivity().GetConnectedItems(pad(a))}
        return pad(b).m_Uuid.AsString() in islands[a]
    assert all(connected(*pair) for pair in pairs)
    return {f"P10–{end}": connected("J2.P10", "J2." + end)
            for end in ("SHIELD0", "SHIELD1")}

def signed(row):
    return (row["type"], row["severity"], tuple(sorted(
        (item["uuid"], *(round(item["pos"][k], 6) for k in ("x", "y")))
        for item in row["items"])))

baseline = json.loads(Path(sys.argv[2]).read_text())
candidate = json.loads(Path(sys.argv[3]).read_text())
result = {"verified_pairs_before_after": len(pairs),
          "chassis_before": checks(before), "chassis_after": checks(after)}
for key in ("violations", "unconnected_items"):
    b, a = (Counter(map(signed, d[key])) for d in (baseline, candidate))
    result[key] = {"before": b.total(), "after": a.total(), "added": list((a-b).elements()),
                   "removed": list((b-a).elements())}
print(json.dumps(result, indent=2))
