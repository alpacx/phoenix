#!/usr/bin/env python3
"""Replay the read-only eMMC timing envelope using only the Python standard library."""

import hashlib
import json
import math
import re
import shutil
import tempfile
from collections import Counter
from pathlib import Path

LOT = Path(__file__).resolve().parent
CHECKPOINT = LOT.parents[1] / "experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
LAYERS = ("F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu")
C_MM_PER_PS = 0.299792458
NETS = ("EMMC_CMD", "SOC_EMMC_CLK", "EMMC_CLK", "EMMC_STRB")
ENDS = (
    ("U1.M26", "R8002.2", NETS[0]),
    ("R8002.2", "U8001.M5", NETS[0]),
    ("U1.M25", "R8004.1", NETS[1]),
    ("R8004.2", "U8001.M6", NETS[2]),
    ("STRB trunk", "U1.L26", NETS[3]),
)
STRB = ("1b271a04-e0ac-4dcd-bfec-0b108a30c5c9",
        "44d19fce-05e2-4c16-8d10-e4be08e8657c",
        "65f32984-6bef-4365-b340-662c7e1a8976")
STACKS = {
    "3313": ((.0994, .55, .1088, .55, .0994), (4.1, 4.6, 4.16, 4.6, 4.1)),
    "7628": ((.2104, .4, .2028, .4, .2104), (4.4, 4.6, 4.4, 4.6, 4.4)),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def xy(item):
    return tuple(item["pos"][axis] for axis in ("x", "y"))


def audit():
    require(digest(CHECKPOINT) == MANIFEST_SHA, "Unexpected LCSC manifest")
    manifest = json.loads(CHECKPOINT.read_text())
    source = CHECKPOINT.parent / manifest["board"]
    with tempfile.TemporaryDirectory(prefix="phoenix-emmc-skew-") as directory:
        copy = Path(directory) / source.name
        shutil.copyfile(source, copy)
        require(digest(copy) == manifest["sha256"], "Unexpected parent PCB")
        board = copy.read_text()
    report = json.loads((CHECKPOINT.parent / manifest["drc"]).read_text())
    signatures = Counter(item["type"] for item in report["violations"])
    require(signatures == manifest["drc_counts"], "Unexpected DRC signatures")
    require(len(report["unconnected_items"]) == 289, "Unexpected open count")
    verify = json.loads((CHECKPOINT.parent / manifest["verification"]).read_text())
    usb = json.loads((CHECKPOINT.parent / manifest["usb"]).read_text())
    require(verify["pcb_sha256"] == usb["layout_sha256"] == manifest["sha256"]
            and verify["same_type_severity_uuid_coordinates_in_native_drc"]
            and verify["layout_pairs"] == usb["validated_layout_pairs"] == 917
            and verify["selector_pairs"] == usb["validated_selector_pairs"] == 4
            and not usb["introduced_drc"], "Unexpected archived verification")
    for layer in ("In1.Cu", "In4.Cu"):
        require(any(f'(layer "{layer}")' in z and '(net "GND")' in z
                    for z in re.findall(r'(?ms)^\t\(zone\n.*?^\t\)', board)),
                f"Missing GND zone on {layer}")

    inventory = {}
    pads = {}
    for footprint in re.findall(r'(?ms)^\t\(footprint .*?^\t\)', board):
        ref = re.search(r'\(property "Reference" "([^"]+)"', footprint)[1]
        for pad in re.findall(r'(?ms)^\t\t\(pad .*?^\t\t\)', footprint):
            number = re.match(r'\t\t\(pad "([^"]*)"', pad)[1]
            uuid = re.search(r'\(uuid "([^"]+)"', pad)[1]
            pads[uuid] = (f"{ref}.{number}", pad)
    for first, last, net in ENDS:
        matches = []
        for opening in report["unconnected_items"]:
            items = opening["items"]
            names = [pads.get(item["uuid"], ("STRB trunk" if item["uuid"] == STRB[0] else None, ""))[0]
                     for item in items]
            if set(names) == {first, last} and all(f"[{net}]" in item["description"] for item in items):
                matches.append(dict(zip(names, items)))
        require(len(matches) == 1, f"Unexpected DRC endpoints for {first} / {last}")
        for name, item in matches[0].items():
            if name != "STRB trunk":
                require(f'(net "{net}")' in pads[item["uuid"]][1], f"Pad net mismatch at {name}")
            x, y = xy(item)
            require(36 <= x <= 50 and 1 <= y <= 20, f"Endpoint outside window at {name}")
        inventory[f"{first} → {last}"] = matches[0]

    traces = {}
    for obj in re.findall(r'(?ms)^\t\((?:segment|via|arc)\n.*?^\t\)', board):
        net = re.search(r'\(net "([^"]+)"', obj)
        if net and net[1] in NETS:
            traces[re.search(r'\(uuid "([^"]+)"', obj)[1]] = obj
    require(set(traces) == set(STRB), "Unexpected fixed copper on the reserved nets")
    front, via, back = (traces[uuid] for uuid in STRB)
    require('(layers "F.Cu" "B.Cu")' in via and '(drill 0.2)' in via
            and '(size 0.45)' in via, "Unexpected STRB transition")
    fixed = {}
    for obj, layer in ((front, "F.Cu"), (back, "B.Cu")):
        require(f'(layer "{layer}")' in obj and '(width 0.2)' in obj,
                "Unexpected fixed STRB trace")
        points = [tuple(map(float, value)) for value in re.findall(
            r'\((?:start|end) ([\d.]+) ([\d.]+)\)', obj)]
        require((36.31, 8.655) in points, "STRB segments must meet the existing via")
        fixed[layer] = math.dist(*points)
    require('(at 36.31 8.655)' in via, "Unexpected STRB via coordinates")
    require('(start 36.75 8.75)' in back and '(start 36.31 9.345)' in front
            and any(name == "U8001.H5" and '(net "EMMC_STRB")' in pad
                    for name, pad in pads.values()), "Unexpected STRB terminals")
    return {
        "manifest_sha256": MANIFEST_SHA, "pcb_sha256": manifest["sha256"],
        "archived_open_joins": len(report["unconnected_items"]),
        "archived_drc": signatures, "archived_verified_pairs": len(manifest["verified_pairs"]),
        "archived_selector_pairs": usb["validated_selector_pairs"],
        "endpoints": inventory, "fixed_strb_lengths_mm": fixed,
    }


def layer_model(stack):
    thickness, er = STACKS[stack]
    # Bracket material Dk by ±0.3 as sensitivity, not fabrication tolerance.
    outer = [(e + 1) / 2 + (e - 1) / (2 * math.sqrt(1 + 12 * thickness[0] / .2))
             for e in (er[0] - .3, er[0] + .3)]
    embedded = (min(er[1:4]) - .3, max(er[1:4]) + .3)
    rates = {layer: [math.sqrt(e) / C_MM_PER_PS for e in
                     (outer if layer in ("F.Cu", "B.Cu") else embedded)]
             for layer in LAYERS if layer not in ("In1.Cu", "In4.Cu")}
    copper = (.035, .0152, .0152, .0152, .0152, .035)
    steps = [h + (a + b) / 2 for h, a, b in zip(thickness, copper, copper[1:])]
    return rates, steps, er


def transition(first, last, steps, er):
    start, stop = sorted((LAYERS.index(first), LAYERS.index(last)))
    return [sum(steps[i] * math.sqrt(er[i] + shift) / C_MM_PER_PS
                for i in range(start, stop)) for shift in (-.3, .3)]


def length(first, last, geometry):
    dx, dy = (abs(a - b) for a, b in zip(first, last))
    if geometry == "octile":
        return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
    return dx + dy


def estimate(lengths, vias, rates, steps, er):
    bounds = [transition(*via, steps, er) for via in vias]
    return [sum(mm * rates[layer][i] for layer, mm in lengths.items())
            + sum(v[i] for v in bounds) for i in (0, 1)]


def combine(path, *others):
    return [sum(interval[i] for interval in (path, *others)) for i in (0, 1)]


def difference(data, clock):
    return [data[0] - clock[1], data[1] - clock[0]]


def envelope(skew, left, right, setup, hold, rates):
    early, late = skew
    setup_budget = left - late
    hold_budget = right + early
    margins = [setup_budget - setup, hold_budget - hold]
    return {
        "skew_ps": skew,
        "max_setup_and_hold_cost_ps": [setup_budget, hold_budget],
        "example_setup_and_hold_cost_ps": [setup, hold],
        "example_margins_ps": margins,
        "example_pass": min(margins) >= 0,
        "extra_signed_skew_interval_ps": [-margins[1], margins[0]],
        "extra_nonnegative_mm": {layer: {
            "positive_skew": max(0, margins[0]) / rate[1],
            "negative_skew": max(0, margins[1]) / rate[1],
            "symmetric": max(0, min(margins)) / rate[1],
        } for layer, rate in rates.items()} if min(margins) >= 0 else None,
    }


def analyze(evidence, stack, internal, geometry, params):
    rates, steps, er = layer_model(stack)
    out = {}
    for (first, last, _), (name, items) in zip(ENDS, evidence["endpoints"].items()):
        # Upper-layer launches have zero assumed lateral length; extra launch
        # and meander length can be debited from the output budget.
        a, b = [re.search(r'su ([\w.]+)', items[label]["description"])[1]
                for label in (first, last)]
        layer = internal if internal and first != "U1.M25" else b
        sequence = [a, layer, b]
        vias = [(s, t) for s, t in zip(sequence, sequence[1:]) if s != t]
        mm = length(xy(items[first]), xy(items[last]), geometry)
        out[name] = {"layer": layer, "mm": mm, "pth": vias,
                     "ps": estimate({layer: mm}, vias, rates, steps, er)}
    times = [entry["ps"] for entry in out.values()]
    cmd, clk = combine(*times[:2]), combine(*times[2:4], params["clock_extra_ps"])
    fixed = estimate(evidence["fixed_strb_lengths_mm"], [("F.Cu", "B.Cu")], rates, steps, er)
    strb = combine(times[4], fixed)
    windows = {}
    for mode, mhz in (("Legacy", 26), ("HS SDR", 52), ("DDR52", 52),
                      ("HS200", 200), ("HS400", 200), ("HS400ES", 200)):
        half = 500000 / mhz
        costs = params["costs_ps"]
        # CMD is single edge even when DAT is DDR. Reverse CLK is the outbound
        # flight to the memory, so return-board delays add before host phase.
        rows = {
            "CMD write vs CLK": (difference(cmd, clk), half, half, "cmd_write"),
            "CMD response vs host CLK": (
                difference(combine(cmd, clk), params["host_phase_ps"][mode]), half, half, "cmd_read"
            ),
        }
        dat_write = params["dat_write_ps"]
        dat_read = params["dat_read_ps"]
        if mode in ("HS400", "HS400ES"):
            rows["DAT write vs CLK"] = (difference(dat_write, clk), 1100, 1100, "dat_write")
            rows["DAT read vs STRB"] = (difference(dat_read, strb), 600, 1000, "dat_read")
        else:
            dat_half = half / 2 if mode == "DDR52" else half
            rows["DAT write vs CLK"] = (difference(dat_write, clk), dat_half, dat_half, "dat_write")
            rows["DAT read vs host CLK"] = (
                difference(combine(dat_read, clk), params["host_dat_phase_ps"][mode]),
                dat_half, dat_half, "dat_read",
            )
        if mode == "HS400ES":
            rows.pop("CMD response vs host CLK")
            rows["CMD response vs STRB"] = (
                difference(cmd, strb), half, half, "cmd_read_es"
            )
        windows[mode] = {label: envelope(delta, left, right, *costs[mode][key], rates)
                         for label, (delta, left, right, key) in rows.items()}
    ranked = min((min(row["example_margins_ps"]), mode, group)
                 for mode, rows in windows.items() for group, row in rows.items())
    return {"ps_per_mm": rates, "reference_planes": {"F.Cu": ["In1.Cu"],
             "B.Cu": ["In4.Cu"], "In2.Cu": ["In1.Cu", "In4.Cu"],
             "In3.Cu": ["In4.Cu", "In1.Cu"]},
            "pth_center_span_mm": sum(steps),
            "pth_full_span_ps": transition("F.Cu", "B.Cu", steps, er),
            "joins": out, "fixed_strb_ps": fixed,
            "end_to_end_ps": {"CMD": cmd, "CLK": clk, "STRB": strb},
            "timing": windows, "limiting_example": ranked}


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parameters", type=Path, default=LOT / "example.json")
    args = parser.parse_args()
    evidence = audit()
    params = json.loads(args.parameters.read_text())
    variants = [("outer-octile", None, "octile"),
                ("In2-Manhattan", "In2.Cu", "manhattan"),
                ("In3-Manhattan", "In3.Cu", "manhattan")]
    scenarios = {f"{stack}/{name}": analyze(evidence, stack, inner, geom, params)
                 for stack in STACKS for name, inner, geom in variants}
    # Equality is passing. Positive data skew consumes setup and buys hold.
    case = envelope([10, 10], 20, 20, 10, 30, {"F.Cu": [5, 6]})
    require(case["example_pass"] and case["example_margins_ps"] == [0, 0],
            "Timing boundary regression")
    require(not envelope([11, 11], 20, 20, 10, 30, {})["example_pass"],
            "Timing sign regression")
    require(not envelope([9, 9], 20, 20, 10, 30, {})["example_pass"],
            "Hold timing sign regression")
    print(json.dumps({"audit": evidence, "parameters": params, "scenarios": scenarios},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
