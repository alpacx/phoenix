"""Reproduce the read-only XTAL24 load screen with Python 3."""
import hashlib
import json
import math
import re
import shutil
import tempfile
from pathlib import Path

STUDY = Path(__file__).resolve().parent
SOURCE = STUDY.parent.parent / "experiments/phy-power-parallel"
NETS = ("XIN24M", "XOUT24M", "XTAL24_DRIVE")
STACKUP_GUARD = 0.20
CROSS_PF = 0.25
FIXED_PF_PER_SIDE = 0.50
PIN_SCENARIOS_PF = (0, 1, 2)
LOAD_PF = 12.0
CAP_CORNERS_PF = (19, 20, 21)


def read_json(path):
    return json.loads(path.read_text())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xy(item):
    return item["pos"]["x"], item["pos"]["y"]


def load(a, b):
    return CROSS_PF + a * b / (a + b)


def distance_to_segment(point, start, end):
    direction = tuple(b - a for a, b in zip(start, end))
    offset = tuple(p - a for p, a in zip(point, start))
    fraction = sum(a * b for a, b in zip(direction, offset)) / sum(
        a * a for a in direction
    )
    fraction = min(1, max(0, fraction))
    return math.dist(point, tuple(a + fraction * b for a, b in zip(start, direction)))


def capacitance_per_mm(section):
    return 1e9 * math.sqrt(section["effective_er"]) / (299792458 * section["ohms"])


def section_for(config, key):
    return next(
        entry for entry in config[key]
        if entry["width_mm"] == 0.2 and entry["mode"] == "single"
    )


def layer_rates(config):
    outer = capacitance_per_mm(section_for(config, "outside"))
    inner = capacitance_per_mm(section_for(config, "inner"))
    aligned = capacitance_per_mm(section_for(config, "aligned_opposite_track"))
    rates = {}
    for layer, nominal, stress in (
        ("F.Cu", outer, outer), ("In2.Cu", inner, aligned),
        ("In3.Cu", inner, aligned), ("B.Cu", outer, outer),
    ):
        rates[layer] = {
            "nominal_pF_per_mm": nominal,
            "screen_low_pF_per_mm": nominal * (1 - STACKUP_GUARD),
            "design_pF_per_mm": stress * (1 + STACKUP_GUARD),
        }
    for layer in ("In1.Cu", "In4.Cu"):
        rates[layer] = {"reserved_GND": True}
    return rates


def equal_increment_to_target(a, b):
    target = LOAD_PF - CROSS_PF
    # (a+p)(b+p) = target * (a+b+2*p)
    return target - (a + b) / 2 + math.sqrt(target**2 + (a - b)**2 / 4)


def loads_for_geometry(lengths, design_rate, existing_pf):
    trace_a = sum(lengths[index] for index in (0, 1, 2)) * design_rate
    trace_b = sum(lengths[index] for index in (3, 4, 5)) * design_rate + existing_pf
    a = max(CAP_CORNERS_PF) + FIXED_PF_PER_SIDE + trace_a
    b = max(CAP_CORNERS_PF) + FIXED_PF_PER_SIDE + trace_b
    pin_limit = equal_increment_to_target(a, b)
    return {
        "trace_pF_by_side_including_existing": [trace_a, trace_b],
        "equal_pin_ceiling_pF_each": pin_limit,
        "equal_nominal_cap_ceiling_pF_with_1pF_pins_and_5pct_tolerance": (
            max(CAP_CORNERS_PF) + pin_limit - 1
        ) / 1.05,
        "other_pin_held_at_1pF_ceiling_pF": [
            (LOAD_PF - CROSS_PF) * other / (other - LOAD_PF + CROSS_PF) - side
            for side, other in ((a, b + 1), (b, a + 1))
        ],
        "load_corners_pin_scenarios": [
            {
                "pF_per_pin": pin,
                "load_pF": [load(cap + a - 21 + pin, cap + b - 21 + pin)
                            for cap in CAP_CORNERS_PF],
                "high_corner_margin_pF": LOAD_PF - load(a + pin, b + pin),
            }
            for pin in PIN_SCENARIOS_PF
        ],
    }


def main():
    checkpoint = read_json(SOURCE / "layout-eth-cfg-ext-lcsc.json")
    original = SOURCE / checkpoint["board"]
    with tempfile.TemporaryDirectory(prefix="phoenix-xtal24-") as directory:
        private = Path(directory) / original.name
        shutil.copyfile(original, private)
        assert sha256(private) == checkpoint["sha256"]
        board = private.read_text()
    assert sha256(original) == checkpoint["sha256"]

    drc = read_json(SOURCE / checkpoint["drc"])
    joins = [
        entry["items"] for entry in drc["unconnected_items"]
        if any(f"[{net}]" in item["description"] for item in entry["items"] for net in NETS)
    ]
    assert len(joins) == 6 and len(drc["unconnected_items"]) == 289
    assert len(drc["violations"]) == 121
    assert set(entry["type"] for entry in drc["violations"]) == {"via_dangling"}
    verification = read_json(SOURCE / checkpoint["verification"])
    usb = read_json(SOURCE / checkpoint["usb"])
    assert verification["pcb_sha256"] == usb["layout_sha256"] == checkpoint["sha256"]
    assert usb["validated_layout_pairs"] == verification["layout_pairs"] == 917
    assert usb["validated_selector_pairs"] == verification["selector_pairs"] == 4
    preserved = [
        ["R1502.1", "R1501.1"], ["C1501.2", "C511.2"], ["C1502.2", "C435.2"],
        ["C511.2", "Y1.2"], ["C511.2", "Y1.4"],
    ]
    assert all(pair in checkpoint["verified_pairs"] for pair in preserved)

    pads = {}
    order = ("Y1.1–R1502.2", "Y1.1–C1501.1", "R1502.2–U1.AG25",
             "Y1.3–C1502.1", "R1501.2–Y1.3", "U1.AF25–XOUT24M esistente")
    for pair in joins:
        for item in pair:
            pad = re.search(r' (\w+) \[(\w+)\] di (\w+) su F\.Cu$', item["description"])
            if pad:
                number, net, reference = pad.groups()
                x, y = xy(item)
                assert 18 <= x <= 50 and 25 <= y <= 39
                pads[f"{reference}.{number}"] = {
                    "xy_mm": (x, y), "net": net, "uuid": item["uuid"],
                }
            assert f'(uuid "{item["uuid"]}")' in board

    existing = []
    for segment in re.findall(r'(?ms)^\t\(segment\n(.*?)^\t\)', board):
        if '(net "XOUT24M")' not in segment:
            continue
        assert '(layer "F.Cu")' in segment and '(width 0.2)' in segment
        start, end = [tuple(map(float, position)) for position in
                      re.findall(r'\((?:start|end) ([\d.]+) ([\d.]+)\)', segment)]
        existing.append((start, end))
    assert len(existing) == 5
    existing_mm = sum(math.dist(start, end) for start, end in existing)
    output_x = pads["U1.AF25"]["xy_mm"]
    fixed = [
        math.dist(*(pads[key]["xy_mm"] for key in pair.split("–"))) for pair in order[:5]
    ] + [min(distance_to_segment(output_x, start, end) for start, end in existing)]

    coupon = read_json(SOURCE / "soc-crystal-333-local-load-coupon.json")
    local = {name: length for name, net, length in coupon["links"] if net != "GND"}
    historical = fixed.copy()
    historical[1] = local["C1501"]
    historical[3] = local["C1502"]
    alternative_tree = historical.copy()
    alternative_tree[2] = math.dist(pads["Y1.1"]["xy_mm"], pads["U1.AG25"]["xy_mm"])

    stacks = {}
    simulation = read_json(SOURCE / "usb-ddr-stack-simulation.json")
    for name, config in simulation["stacks"].items():
        rates = layer_rates(config)
        existing_pf = rates["F.Cu"]["design_pF_per_mm"] * existing_mm
        layers = {}
        for layer, rate in rates.items():
            if rate.get("reserved_GND"):
                continue
            layers[layer] = {
                scenario: loads_for_geometry(lengths, rate["design_pF_per_mm"], existing_pf)
                for scenario, lengths in (
                    ("fixed_pads", fixed), ("historical_caps", historical),
                    ("historical_caps_direct_xin", alternative_tree),
                )
            }
        front_low = rates["F.Cu"]["screen_low_pF_per_mm"]
        optimistic = {
            scenario: loads_for_geometry(lengths, front_low, front_low * existing_mm)
            for scenario, lengths in (("fixed_pads", fixed), ("historical_caps", historical))
        }
        branches = {}
        for index, name_branch in enumerate(order):
            is_input = index < 3
            # A balanced 23.5 pF per side after subtracting direct coupling.
            budgets = {}
            for pin in PIN_SCENARIOS_PF:
                pf = (2 * (LOAD_PF - CROSS_PF) - 21 - FIXED_PF_PER_SIDE - pin
                      - (0 if is_input else existing_pf)) / 3
                budgets[str(pin)] = {
                    "signed_pF": pf,
                    "max_mm": {
                        layer: (0 if rate.get("reserved_GND")
                                else max(pf, 0) / rate["design_pF_per_mm"])
                        for layer, rate in rates.items()
                    },
                }
            branches[name_branch] = budgets
        stacks[name] = {"layer_rates": rates, "existing_xout_pF": existing_pf,
                        "branch_equal_share": branches, "whole_geometry": layers,
                        "optimistic_front": optimistic}

    assert abs(load(23.5, 23.5) - 12) < 1e-12
    for a, b in ((21, 21), (22, 23), (20, 24)):
        pin = equal_increment_to_target(a, b)
        assert abs(load(a + pin, b + pin) - 12) < 1e-12
    report = {
        "pcb_sha256": checkpoint["sha256"], "pcb_unchanged": True, "open_joins": 289,
        "clock_open_joins": joins, "new_closures": 0, "archived_via_dangling": 121,
        "archived_layout_pairs": 917, "archived_usb_selector_pairs": 4,
        "archived_preserved_clock_pairs": preserved,
        "pads": pads, "existing_xout_mm": existing_mm, "branch_order": order,
        "lengths_mm": {"fixed_pads": fixed, "historical_caps": historical,
                       "historical_caps_direct_xin": alternative_tree},
        "assumptions": {
            "cap_corners_pF": CAP_CORNERS_PF, "cross_pF": CROSS_PF,
            "pad_via_and_other_pF_per_side": FIXED_PF_PER_SIDE,
            "stackup_screen_relative_guard": STACKUP_GUARD, "target_load_pF": LOAD_PF,
        },
        "stacks": stacks,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
