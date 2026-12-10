"""Read-only inventory of SDIO launches and pull-ups on the reserved parent."""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew


def xy(point):
    return [pcbnew.ToMM(point.x), pcbnew.ToMM(point.y)]


def record(board, item):
    return {
        "uuid": item.m_Uuid.AsString(),
        "layer": board.GetLayerName(item.GetLayer()),
        "xy_mm": xy(item.GetPosition()),
    }


def inventory(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2":
        raise ValueError(f"Unexpected parent PCB SHA-256 {digest}")
    board = pcbnew.LoadBoard(str(path))
    endpoints = {
        "U1": ("U25", "U26", "V25", "T25", "T26", "T27"),
        "U25": ("14", "15", "16", "17", "18", "19"),
    }
    endpoints.update({f"R{n}": ("1", "2") for n in range(2010, 2015)})
    footprints = {}
    signal_nets = set()
    for ref, numbers in endpoints.items():
        fp = board.FindFootprintByReference(ref)
        pads = {}
        for number in numbers:
            pad = fp.FindPadByNumber(number)
            net = pad.GetNetname()
            pads[number] = {
                "uuid": pad.m_Uuid.AsString(),
                "xy_mm": xy(pad.GetPosition()),
                "net": net,
                "copper_layers": [board.GetLayerName(layer)
                                  for layer in pad.GetLayerSet().Seq()
                                  if pcbnew.IsCopperLayer(layer)],
            }
            if ref.startswith("U") or number == "1":
                signal_nets.add(net)
        footprints[ref] = dict(record(board, fp), pads=pads)
    copper = {net: [] for net in sorted(signal_nets)}
    pullup_supply_contacts = {ref: [] for ref in endpoints if ref.startswith("R")}
    for track in board.GetTracks():
        net = track.GetNetname()
        if net not in copper and net != "+3V3_IO":
            continue
        item = record(board, track)
        if isinstance(track, pcbnew.PCB_VIA):
            item.update(diameter_mm=pcbnew.ToMM(track.GetWidth(track.TopLayer())),
                        drill_mm=pcbnew.ToMM(track.GetDrillValue()),
                        span=[board.GetLayerName(layer)
                              for layer in (track.TopLayer(), track.BottomLayer())])
        else:
            item.update(width_mm=pcbnew.ToMM(track.GetWidth()),
                        start_mm=xy(track.GetStart()), end_mm=xy(track.GetEnd()))
        if net in copper:
            copper[net].append(item)
        else:
            for ref, contacts in pullup_supply_contacts.items():
                pad = board.FindFootprintByReference(ref).FindPadByNumber("2")
                if any(pad.HitTest(point) for point in (track.GetStart(), track.GetEnd())):
                    contacts.append(dict(item, net=net))
    for items in (*copper.values(), *pullup_supply_contacts.values()):
        items.sort(key=lambda item: item["uuid"])
    return {"parent_pcb_sha256": digest, "footprints": footprints,
            "signal_copper": copper, "pullup_supply_contacts": pullup_supply_contacts}


print(json.dumps(inventory(Path(sys.argv[1])), indent=2, sort_keys=True))
