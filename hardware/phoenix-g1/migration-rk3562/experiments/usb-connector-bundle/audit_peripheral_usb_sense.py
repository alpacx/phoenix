#!/usr/bin/env python3
"""Verify the routed VBUS sense groups and USB2 pin assignments without changing the PCB."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import pcbnew as pcb

from screen import BASE, CLI, EXPERIMENTS, HERE, group, label
from widen_vbus import digest, ground_plane, introduced, write

TRACKED_NETS = ("SOC_VBUS_DET", "CC_VBUS_SENSE", "CC_VBUS_SERIES_1", "CC_VBUS_SERIES_2",
                "USB_DP", "USB_DM", "ADDON_USB_DP", "ADDON_USB_DM")
CHECKPOINT = "layout-eth-cfg-ext.json"


def connected_pad_groups(board, net):
    terminals = {label(pad): pad for footprint in board.GetFootprints() for pad in footprint.Pads()
                 if pad.GetNetname() == net}
    pending = set(terminals)
    islands = []
    while pending:
        seed = min(pending)
        members = {label(item) for item in board.GetConnectivity().GetConnectedItems(terminals[seed])
                   if isinstance(item, pcb.PAD)}
        island = (members | {seed}) & pending
        islands.append(sorted(island))
        pending -= island
    return islands


def main():
    checkpoint = BASE / CHECKPOINT
    config = json.loads(checkpoint.read_text())
    source = BASE / config["board"]
    sha = digest(source)
    assert sha == config["sha256"]
    board = pcb.LoadBoard(str(source))
    board.BuildConnectivity()
    report = EXPERIMENTS.parent / "review" / "integrated.xml"
    schematic = ET.parse(report)
    archived_pins = {net.get("name"): sorted(f"{pad.get('ref')}.{pad.get('pin')}"
                                            for pad in net.findall("node"))
                     for net in schematic.findall(".//nets/net")}
    groups = {net: connected_pad_groups(board, net) for net in TRACKED_NETS}
    for net in TRACKED_NETS:
        if not net.startswith("ADDON"):
            assert sorted(pin for cluster in groups[net] for pin in cluster) == archived_pins[net]
    assert groups["SOC_VBUS_DET"] == [["C1503.1", "R1505.2", "R1506.1"], ["U1.1P14"]]
    assert groups["CC_VBUS_SENSE"] == [["R606.2", "U6.5"]]
    assert groups["CC_VBUS_SERIES_1"] == [["R601.2", "R605.1"]]
    assert groups["CC_VBUS_SERIES_2"] == [["R605.2", "R606.1"]]
    supply = group(board, ["R1505.1", "C1637.1"], "+3V3_IO")
    returns = group(board, ["C1503.2", "R1506.2", "J1.A1", "J1.A12", "J1.B1", "J1.B12"])
    vbus = group(board, ["R601.1", "U6.30", "C1902.1"], "VBUS_PROTECTED")
    assert not any(row["missing"] for row in (supply, returns, vbus))
    usb2_pins = sorted(pin for net in TRACKED_NETS if net.endswith(("_DP", "_DM"))
                       for cluster in groups[net] for pin in cluster)
    assert not any(pin.startswith(("U5.", "U6.")) for pin in usb2_pins)
    traces = [{"uuid": track.m_Uuid.AsString(),
               "layer": board.GetLayerName(track.GetLayer()),
               "from_mm": [pcb.ToMM(value) for value in track.GetStart()],
               "to_mm": [pcb.ToMM(value) for value in track.GetEnd()],
               "width_mm": pcb.ToMM(track.GetWidth()), "length_mm": pcb.ToMM(track.GetLength())}
              for track in board.GetTracks()
              if track.GetNetname() == "SOC_VBUS_DET" and not isinstance(track, pcb.PCB_VIA)]
    assert len(traces) == 2

    values = {component.get("ref"): component.findtext("value")
              for component in schematic.findall(".//components/comp")}
    assert [values[ref] for ref in ("R1505", "R1506", "C1503")] == ["100k 1%", "1M 1%", "100n"]
    pullup, pulldown, capacitance = 100_000, 1_000_000, 100e-9
    divider = {
        "source_rail": "+3V3_IO", "assumed_rail_v": 3.3, "r1505_ohm": pullup,
        "r1506_ohm": pulldown, "c1503_f": capacitance,
        "nominal_steady_state_v": 3.3 * pulldown / (pullup + pulldown),
        "nominal_rc_time_constant_ms": 1000 * pullup * pulldown / (pullup + pulldown) * capacitance,
        "limits": "Ideal components and rail step, before pin leakage, tolerances and startup sequencing.",
    }

    with tempfile.TemporaryDirectory() as work:
        reports = Path(work)
        drc_path = reports / "drc.json"
        subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(drc_path),
                        str(source)], check=True, capture_output=True)
        drc = json.loads(drc_path.read_text())
        baseline = json.loads(source.with_name("drc.json").read_text())
        assert not introduced(baseline, drc) and not introduced(drc, baseline)
        soc_open = [finding for finding in drc["unconnected_items"]
                    if any("SOC_VBUS_DET" in item["description"] for item in finding["items"])]
        assert len(soc_open) == 1
        assert any("1P14" in item["description"] and "U1" in item["description"]
                   for item in soc_open[0]["items"])
        assert len(drc["unconnected_items"]) == config["remaining_minimum_joins"]
        usb_path = reports / "usb.json"
        subprocess.run([sys.executable, str(EXPERIMENTS / "usb-current-selector/verify_layout_delta.py"),
                        str(checkpoint), "--output", str(usb_path)], check=True, capture_output=True)
        selector = json.loads(usb_path.read_text())
    assert selector["validated_layout_pairs"] == len(config["verified_pairs"])
    assert selector["validated_selector_pairs"] == 4 and digest(source) == sha
    write(HERE / "eth-cfg-ext-peripheral-usb-sense.json", {
        "parent_sha256": sha, "archived_netlist_sha256": digest(report),
        "groups": groups, "sense_supply": supply, "usb_ground": returns, "cc_sense_vbus_source": vbus,
        "soc_vbus_det_traces": traces, "sole_soc_vbus_det_open_involves_u1": soc_open[0],
        "ideal_divider": divider, "drc_types": dict(Counter(v["type"] for v in drc["violations"])),
        "open_joins": len(drc["unconnected_items"]), "selector": selector,
        "ground_outline_counts": {board.GetLayerName(layer): ground_plane(board, layer).OutlineCount()
                                  for layer in (pcb.In1_Cu, pcb.In4_Cu)},
        "scope": "Read-only electrical topology and saved-board connectivity; no U1 routing or bench qualification.",
    })


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
