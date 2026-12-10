from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

import pcbnew
from verify_layout_delta import records

run, out = map(Path, sys.argv[1:])
manifest = json.loads((run / "../../layout-c1612-r1503.json").read_text())
board = run / "phy-joint.kicad_pcb"
source = board.read_text()
assert hashlib.sha256(board.read_bytes()).hexdigest() == manifest["sha256"]
baseline = json.loads((run / "drc.json").read_text())
before = records(source)
zones = re.compile(r'^\t\(zone\b.*?^\t\)\n', re.M | re.S)

def signatures(report):
    return Counter((m["type"], m["severity"], tuple(sorted(
        (i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in m["items"])))
        for m in report["violations"])

def open_nets(report):
    return Counter(re.search(r'\[([^\]]+)\]', m["items"][0]["description"])[1]
                   for m in report["unconnected_items"])

results = {}
for lane, old_id, expected_net in [
    ("sda", "4933eb36-47e5-4a66-bb57-733f014054f3", "I2C0_SDA"),
    ("scl", "185c59ce-0357-44e8-b909-277e0ad7f83e", "I2C0_SCL"),
]:
    folder = out / lane
    path = folder / board.name
    route = json.loads((folder / "route.json").read_text())
    if route["result"] != "path":
        results[lane] = {"route": route, "pcb_delta": None}
        continue
    candidate = path.read_text()
    after = records(candidate)
    assert before.keys() - after.keys() == {old_id}
    assert all(before[k] == after[k] for k in before.keys() & after.keys())
    extra = {k: after[k] for k in after.keys() - before.keys()}
    assert extra and all(record.startswith("\t(segment") for record in extra.values())
    assert Counter(zones.findall(source)) == Counter(zones.findall(candidate))
    drc = json.loads((folder / "drc.json").read_text())
    assert signatures(drc) == signatures(baseline)
    assert open_nets(drc) == open_nets(baseline)
    loaded = pcbnew.LoadBoard(str(path))
    loaded.BuildConnectivity()
    conn = loaded.GetConnectivity()
    pairs = [("R415.1","R417.2",True), ("R414.1","R416.2",True),
             ("R415.2","U4.2",True), ("R414.2","U4.1",True),
             ("U10.B1","R415.1",False), ("U10.A3","R414.1",False)]
    def pad(key):
        ref, number = key.split(".")
        return loaded.FindFootprintByReference(ref).FindPadByNumber(number)

    islands = {}
    for a, b, expected in pairs + [(a, b, True) for a, b in manifest["verified_pairs"]]:
        if a not in islands:
            islands[a] = {i.m_Uuid.AsString() for i in conn.GetConnectedItems(pad(a))}
        assert (pad(b).m_Uuid.AsString() in islands[a]) == expected, (a, b)
    for segment in loaded.GetTracks():
        if segment.m_Uuid.AsString() in extra:
            assert segment.GetNetname() == expected_net
            assert segment.GetLayer() == pcbnew.F_Cu
            for point in (segment.GetStart(), segment.GetEnd()):
                assert 73 <= pcbnew.ToMM(point.x) <= 80 and 28 <= pcbnew.ToMM(point.y) <= 35.5
    results[lane] = {
        "removed": old_id, "added": sorted(extra),
        "route": route,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "zone_records_identical": len(zones.findall(source)),
        "drc_signatures": sum(signatures(drc).values()),
        "open_joins": sum(open_nets(drc).values()),
        "open_nets": len(open_nets(drc)),
        "layout_pairs": len(manifest["verified_pairs"]),
        "usb": json.loads((folder / "usb.json").read_text()),
    }
print(json.dumps(results, indent=2))
