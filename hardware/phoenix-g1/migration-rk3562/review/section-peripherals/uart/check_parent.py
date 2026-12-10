"""Verify the refilled parent from a fresh pcbnew process."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

from verify_layout_delta import records
import pcbnew


def signatures(report):
    return Counter((m["type"], m["severity"], tuple(sorted(
        (i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in m["items"])))
        for m in report)


parent, refill, usb = map(Path, sys.argv[1:])
manifest = json.loads((parent / "../../layout-c1612-r1503.json").read_text())
source = parent / "phy-joint.kicad_pcb"
saved = refill / source.name
assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest["sha256"]
assert records(source.read_text()) == records(saved.read_text())
zones = re.compile(r'^\t\(zone\b.*?^\t\)\n', re.M | re.S)
before, after = [Counter(zones.findall(path.read_text())) for path in (source, saved)]
assert before and before == after
baseline = json.loads((parent / "drc.json").read_text())
report = json.loads((refill / "drc.json").read_text())
assert signatures(baseline["violations"]) == signatures(report["violations"])
def open_nets(drc):
    return Counter(re.search(r'\[([^\]]+)\]', m["items"][0]["description"])[1]
                   for m in drc["unconnected_items"])


# The ratsnest may select another representative of a connected island.
assert open_nets(baseline) == open_nets(report)
before_open = signatures(baseline["unconnected_items"])
after_open = signatures(report["unconnected_items"])
board = pcbnew.LoadBoard(str(saved))
board.BuildConnectivity()

def get_pad(key):
    ref, num = key.split(".")
    return board.FindFootprintByReference(ref).FindPadByNumber(num)

islands = {}
for a, b in manifest["verified_pairs"]:
    if a not in islands:
        islands[a] = {i.m_Uuid.AsString() for i in board.GetConnectivity().GetConnectedItems(get_pad(a))}
    assert get_pad(b).m_Uuid.AsString() in islands[a], (a, b)

print(json.dumps({
    "parent_sha256": manifest["sha256"],
    "refill_sha256": hashlib.sha256(saved.read_bytes()).hexdigest(),
    "unchanged_zone_records": sum(before.values()),
    "drc_signatures": len(report["violations"]),
    "open_joins": len(report["unconnected_items"]),
    "open_nets": len(open_nets(report)),
    "changed_ratsnest_representatives": sum((before_open - after_open).values()),
    "verified_pairs": len(manifest["verified_pairs"]),
    "usb": json.loads(usb.read_text()),
}, indent=2))
