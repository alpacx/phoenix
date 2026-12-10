"""Record current DRC joins and recover the physical pad islands by UUID."""
from collections import Counter, defaultdict
from functools import cache
import json
from pathlib import Path
import re
import sys

import pcbnew as p

from screen import PARENT, sha256, uid


def group(net):
    if net.startswith("LPDDR4_"):
        sig, channel = net.split("_")[1:]
        data = re.fullmatch(r"DQ(\d+)", sig)
        strobe = re.fullmatch(r"D(?:QS([01])[NP]|M([01]))", sig)
        if data or strobe:
            byte = int(data[1]) // 8 if data else int(strobe[1] or strobe[2])
            return f"Byte {channel}{byte}"
        return f"Clock {channel}" if sig.startswith("CLK") else f"Comando {channel}"
    return {"DDR_RZQ": "Calibrazione ZQ", "DDR_FB": "Interfaccia feedback PMIC",
            "+1V1_LPDDR4": "Distribuzione 1V1", "+1V8_SYS": "Interfaccia 1V8",
            "GND": "Interfaccia ritorni"}.get(net)


def main(source, drc):
    assert sha256(source.read_bytes()).hexdigest() == PARENT
    board = p.LoadBoard(str(source))
    board.BuildConnectivity()
    objects = {uid(o): o for o in [*board.GetTracks(), *board.Zones(),
               *(pad for fp in board.GetFootprints() for pad in fp.Pads())]}

    @cache
    def pads(ident):
        item = objects[ident]
        connected = [item, *board.GetConnectivity().GetConnectedItems(item)]
        return sorted({f"{q.GetParentFootprint().GetReference()}.{q.GetNumber()}"
                       for q in connected if isinstance(q, p.PAD)})

    groups = defaultdict(list)
    report = json.loads(drc.read_text())
    for row in report["unconnected_items"]:
        net = re.search(r"\[([^]]+)\]", row["items"][0]["description"])[1]
        name = group(net)
        if name is None:
            continue
        endpoints = [dict(item, physical_pads=pads(item["uuid"])) for item in row["items"]]
        if net == "GND" and any("of U8001 " in item["description"] for item in endpoints):
            continue
        if net in ("+1V8_SYS", "GND") and not any(
                ref.startswith(("U1.", "U2.")) for item in endpoints for ref in item["physical_pads"]):
            continue
        groups[name].append({"net": net, "endpoints": endpoints})
    for rows in groups.values():
        rows.sort(key=lambda row: (row["net"], [i["uuid"] for i in row["endpoints"]]))
    print(json.dumps({"parent_sha256": PARENT, "gross_open": len(report["unconnected_items"]),
                      "drc_violations": dict(Counter(r["type"] for r in report["violations"])),
                      "groups": dict(sorted(groups.items()))}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(*(Path(arg) for arg in sys.argv[1:]))
