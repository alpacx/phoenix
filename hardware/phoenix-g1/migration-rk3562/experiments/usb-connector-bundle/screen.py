#!/usr/bin/env python3
"""Reproduce the fixed-placement USB connector screen on KiCad 10 batch13."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import pcbnew as pcb

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
BASE = EXPERIMENTS / "phy-power-parallel"
TOOLS = HERE.parents[2] / "tools"
CLI = (os.environ.get("KICAD_CLI") or shutil.which("kicad-cli")
       or "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli")
sys.path.insert(0, str(TOOLS))
from drc_regression import introduced

USB2 = (
    ("J1.B6", "J1.A6"), ("J1.A6", "U9.1"), ("J1.A7", "U9.2"),
)
SS = (
    ("J1.A2", "U7.1"), ("J1.A3", "U7.2"),
    ("J1.A2", "C601.2"), ("J1.A3", "C602.2"),
    ("J1.B11", "U7.4"), ("J1.B10", "U7.5"),
    ("U7.4", "U6.15"), ("U7.5", "U6.14"),
    ("J1.B2", "U8.1"), ("J1.B3", "U8.2"),
    ("J1.B2", "C603.2"), ("J1.B3", "C604.2"),
    ("J1.A11", "U8.4"), ("J1.A10", "U8.5"),
    ("U8.4", "U6.19"), ("U8.5", "U6.18"),
    ("U6.17", "C601.1"), ("U6.16", "C602.1"),
    ("U6.21", "C603.1"), ("U6.20", "C604.1"),
)


def label(pad):
    return pad.GetParentFootprint().GetReference() + "." + pad.GetNumber()


def pad(board, name):
    ref, number = name.split(".")
    return board.FindFootprintByReference(ref).FindPadByNumber(number)


def group(board, seeds, name="GND"):
    anchors = [pad(board, seed) for seed in seeds]
    assert all(anchor.GetNetname() == name for anchor in anchors)
    connected = board.GetConnectivity().GetConnectedItems(anchors[0])
    joined = {label(item) for item in connected if isinstance(item, pcb.PAD)}
    return {"net": name, "pads": seeds, "missing": sorted(set(seeds) - joined)}


def dc_inventory(board, net):
    rails = {}
    via_counts = Counter()
    for track in board.GetTracks():
        if track.GetNetname() != net:
            continue
        if isinstance(track, pcb.PCB_VIA):
            via_counts[(pcb.ToMM(track.GetWidth(pcb.F_Cu)), pcb.ToMM(track.GetDrillValue()))] += 1
            continue
        layer = board.GetLayerName(track.GetLayer())
        width = pcb.ToMM(track.GetWidth())
        key = (layer, width)
        rails[key] = rails.get(key, 0) + pcb.ToMM(track.GetLength())
    segments = []
    for (layer, width), length in sorted(rails.items()):
        thickness = 35 if layer in ("F.Cu", "B.Cu") else 15.2
        resistance = 1.724e-8 * (length / width) / (thickness * 1e-6)
        segments.append({"layer": layer, "width_mm": width, "length_mm": round(length, 5),
                         "copper_um": thickness, "sum_segment_resistance_mohm":
                         round(resistance * 1000, 4)})
    return {"trace_inventory_at_20c": segments, "via_sizes": [
        {"diameter_mm": d, "drill_mm": h, "count": count}
        for (d, h), count in sorted(via_counts.items())]}


def route_probe(board_path, pair, scenario, width, layers, margin):
    result = subprocess.run(
        [sys.executable, str(TOOLS / "route_open_join.py"), str(board_path),
         str(board_path), "--a", pair[0], "--b", pair[1], "--width", str(width),
         "--layers", layers, "--margin", str(margin), "--dry"],
        capture_output=True, text=True,
    )
    if result.returncode not in (0, 2, 3):
        raise RuntimeError(result.stderr + result.stdout)
    result = json.loads(result.stdout.splitlines()[-1])
    return {"scenario": scenario, "pair": pair, "width_mm": width, "layers": layers,
            "margin_mm": margin, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "batch13-screen.json")
    args = parser.parse_args()
    checkpoint = BASE / "layout-batch13.json"
    baseline = json.loads(checkpoint.read_text())
    source = BASE / baseline["board"]
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == baseline["sha256"]
    board = pcb.LoadBoard(str(source))
    board.BuildConnectivity()
    rails = {}
    for name in ("VBUS_RAW", "VBUS_PROTECTED"):
        endpoints = sorted(label(q) for f in board.GetFootprints() for q in f.Pads()
                           if q.GetNetname() == name)
        rails[name] = {**group(board, endpoints, name), **dc_inventory(board, name)}
        assert not rails[name]["missing"]
    output_pads = sorted(label(q) for f in board.GetFootprints() for q in f.Pads()
                         if f.GetReference() in ("U15", "C1203") and q.GetNetname() == "+5V_MAIN")
    rails["+5V_MAIN_local"] = group(board, output_pads, "+5V_MAIN")
    assert not rails["+5V_MAIN_local"]["missing"]
    ground = ["J1.A1", "J1.A12", "J1.B1", "J1.B12"]
    for ref in ("J1", "U6", "U7", "U8", "U9", "U15", "U24", "C1901", "C1902", "C1201", "C1203"):
        ground.extend(label(q) for q in board.FindFootprintByReference(ref).Pads()
                      if q.GetNetname() == "GND" and label(q) not in ground)
    returns = group(board, sorted(ground))
    assert not returns["missing"]
    returns["ground_planes"] = [
        {"layer": board.GetLayerName(layer),
         "filled_outlines": sum(z.GetFilledPolysList(layer).OutlineCount() for z in board.Zones()
                                if z.GetNetname() == "GND" and z.IsOnLayer(layer))}
        for layer in (pcb.In1_Cu, pcb.In4_Cu)]
    returns["pads_without_connected_track_or_via"] = [
        key for key in returns["pads"]
        if not board.GetConnectivity().GetConnectedTracks(pad(board, key))]
    pinmap = []
    for a, b in (*USB2, *SS):
        first, second = pad(board, a), pad(board, b)
        assert first.GetNetname() == second.GetNetname(), (a, b, first.GetNetname(), second.GetNetname())
        pinmap.append({"pads": [a, b], "net": first.GetNetname()})
    front = [pair for pair in SS if all(pad(board, key).IsOnLayer(pcb.F_Cu) for key in pair)]
    tasks = [(pair, "USB2", .2, layers, 3) for pair in USB2
             for layers in ("F", "F,In2,In3,B")]
    tasks += [(pair, scenario, width, "F", 3) for pair in front
              for scenario, width in (("7628-outer", .3), ("3313-outer-screen", .1))]
    tasks += [(pair, scenario, width, "F,In2,In3,B", 3) for pair in SS
              for scenario, width in (("7628-layer-access", .3), ("3313-layer-access", .2))]
    with ThreadPoolExecutor(max_workers=4) as executor:
        probes = list(executor.map(lambda case: route_probe(source, *case), tasks))
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        drc_path = tmp / "drc.json"
        subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(drc_path),
                        str(source)], check=True, capture_output=True)
        drc = json.loads(drc_path.read_text())
        archived = json.loads(source.with_name("drc.json").read_text())
        assert not introduced(archived, drc) and not introduced(drc, archived)
        assert len(drc["unconnected_items"]) == baseline["remaining_minimum_joins"]
        selector_path = tmp / "selector.json"
        subprocess.run([sys.executable, str(EXPERIMENTS / "usb-current-selector/verify_layout_delta.py"),
                        str(checkpoint), "--output", str(selector_path)],
                       check=True, capture_output=True)
        selector = json.loads(selector_path.read_text())
        b6_path = tmp / "b6.json"
        subprocess.run([sys.executable, str(TOOLS / "diagnose_usb_dp_launch.py"),
                        "--checkpoint", str(checkpoint), "--output", str(b6_path)],
                       check=True, capture_output=True)
        b6_barriers = json.loads(b6_path.read_text())
    report = {"batch13_sha256": sha, "kicad": pcb.Version(),
              "scope": "Fixed placement, unchanged board, single-leg geometric access probes only",
              "grid_mm": .05, "foreign_copper_clearance_mm": .2, "via_reference_guard_mm": .7,
              "drc_types": dict(Counter(v["type"] for v in drc["violations"])),
              "open_joins": len(drc["unconnected_items"]), "selector": selector,
              "local_signal_pin_map": pinmap, "local_power": rails, "ground": returns,
              "b6_launch_barriers": b6_barriers, "probes": probes}
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
