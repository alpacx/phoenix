"""Read-only KiCad geometry audit and two-node I2C pull-up screening."""
import argparse
from collections import Counter
import hashlib
import json
import math
import re
from pathlib import Path

import pcbnew as k

EXPERIMENT = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
MANIFEST_HASH = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
LINES = {
    "SDA": ("U1.AE23", "U10.B1", "R417", "R415", "U4.2"),
    "SCL": ("U1.AG23", "U10.A3", "R416", "R414", "U4.1"),
}
WINDOW = (47, 21, 80, 35)
LIMITS = {100: 1000, 400: 300}
TOL = 0.01
V_HIGH = 3.465
V_LOW = 3.135
LEAK_A = 30e-6
SERIES_HIGH = 22 * (1 + TOL) + 2
PULLUPS = (1500, 2200, 3300)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def signatures(report, field):
    return Counter(
        (v["type"], v["severity"], tuple(sorted(
            (i["uuid"], round(i["pos"]["x"], 5), round(i["pos"]["y"], 5)) for i in v["items"]
        ))) for v in report[field]
    )


def opens_by_net(report):
    return Counter(
        tuple(sorted({re.search(r"\[([^\]]*)\]", i["description"])[1] for i in v["items"]}))
        for v in report["unconnected_items"]
    )


def uid(item):
    return item.m_Uuid.AsString()


def xy(position):
    return [k.ToMM(position.x), k.ToMM(position.y)]


def copper(board, net):
    traces = Counter()
    vias = []
    for track in board.GetTracks():
        if track.GetNetname() != net:
            continue
        if isinstance(track, k.PCB_VIA):
            assert track.GetViaType() == k.VIATYPE_THROUGH
            vias.append({
                "uuid": uid(track), "xy_mm": xy(track.GetPosition()),
                "diameter_mm": k.ToMM(track.GetWidth(k.F_Cu)), "drill_mm": k.ToMM(track.GetDrillValue()),
            })
        else:
            traces[track.GetLayerName(), k.ToMM(track.GetWidth())] += k.ToMM(track.GetLength())
    assert all(zone.GetNetname() != net for zone in board.Zones()), net
    return {
        "traces": [{"layer": l, "width_mm": w, "length_mm": n} for (l, w), n in sorted(traces.items())],
        "pth": sorted(vias, key=lambda via: via["uuid"]),
    }


def audit(board, drc):
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    pads = {f"{ref}.{p.GetNumber()}": p for ref, fp in footprints.items() for p in fp.Pads()}
    graph = board.GetConnectivity()

    def joined(a, b):
        return uid(pads[b]) in {uid(item) for item in graph.GetConnectedItems(pads[a])}

    result = {}
    for line, (soc, regulator, rp, rs, pmic) in LINES.items():
        main, branch = f"I2C0_{line}", f"PMIC_{line}"
        nodes = [soc, regulator, f"{rp}.2", f"{rs}.1", f"{rs}.2", pmic, f"{rp}.1"]
        assert [pads[n].GetNetname() for n in nodes] == [main] * 4 + [branch] * 2 + ["+3V3_PMU"]
        assert footprints[rp].GetValue() == "2.2k" and footprints[rs].GetValue() == "22R"
        assert joined(f"{rp}.2", f"{rs}.1") and joined(f"{rs}.2", pmic)
        assert not any(joined(a, b) for a, b in ((soc, regulator), (soc, f"{rp}.2"), (regulator, f"{rp}.2")))
        main_copper = copper(board, main)
        assert len(main_copper["traces"]) == 1 and not main_copper["pth"]
        opens = [
            record["items"] for record in drc["unconnected_items"]
            if any(f"[{main}]" in item["description"] for item in record["items"])
        ]
        assert len(opens) == 2
        # KiCad can report a pad or its attached track as the endpoint of the same island.
        island = min((f"{rp}.2", f"{rs}.1"),
                     key=lambda n: math.dist(xy(pads[n].GetPosition()), xy(pads[regulator].GetPosition())))
        gaps = []
        for a, b in ((soc, regulator), (regulator, island)):
            coords = [xy(pads[n].GetPosition()) for n in (a, b)]
            x0, y0, x1, y1 = WINDOW
            assert all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in coords)
            gaps.append({"pads": [a, b], "straight_mm": math.dist(*coords)})
        result[line] = {
            "pads": {n: {"xy_mm": xy(pads[n].GetPosition()), "uuid": uid(pads[n]),
                         "layer": pads[n].GetLayerName(), "net": pads[n].GetNetname()} for n in nodes},
            "opens": gaps,
            "main_copper": main_copper, "pmic_copper": copper(board, branch),
            "pullup": rp, "series": rs,
        }
    assert joined("R416.1", "R417.1")
    assert not joined("R416.1", "U4.31")
    return result


def per_mm(stack, family, width):
    models = sorted((m for m in stack[family] if m["mode"] == "single"), key=lambda m: m["width_mm"])
    lo = max((m for m in models if m["width_mm"] <= width), key=lambda m: m["width_mm"])
    hi = min((m for m in models if m["width_mm"] >= width), key=lambda m: m["width_mm"])

    def coefficient(m):
        return 1e9 * math.sqrt(m["effective_er"]) / (299792458 * m["ohms"])

    if lo is hi:
        return coefficient(lo)
    fraction = (width - lo["width_mm"]) / (hi["width_mm"] - lo["width_mm"])
    return coefficient(lo) + fraction * (coefficient(hi) - coefficient(lo))


def trace_pf(geometry, stack):
    total = 0
    for trace in geometry["traces"]:
        layer = trace["layer"]
        assert layer in ("F.Cu", "B.Cu", "In2.Cu", "In3.Cu")
        family = "outside" if layer in ("F.Cu", "B.Cu") else "inner"
        total += trace["length_mm"] * per_mm(stack, family, trace["width_mm"])
    return total


def rise_ns(rp, rs, main_pf, pmic_pf, leakage_a=LEAK_A):
    # Deficits from final voltage, with both nodes initially at zero.
    a = (1 / rp + 1 / rs) / main_pf
    b = 1 / (rs * main_pf)
    c = 1 / (rs * pmic_pf)
    fast = (a + c + math.hypot(a - c, 2 * math.sqrt(b * c))) / 2
    slow = (c / (rp * main_pf)) / fast

    main_final = V_LOW - leakage_a * rp
    pmic_final = main_final - leakage_a * rs

    def crossing(fraction, initial_slope, final):
        # Apply 30% and 70% to the pull-up supply, with all adverse leakage on PMIC.
        threshold = 1 - fraction * V_LOW / final
        weight = (initial_slope - slow) / (fast - slow)
        low, high = 0, 2 / slow
        for _ in range(45):
            t = (high + low) / 2
            deficit = (1 - weight) * math.exp(-slow * t) + weight * math.exp(-fast * t)
            if deficit > threshold:
                low = t
            else:
                high = t
        return high * 1e-3  # ohm × pF to ns

    return [crossing(.7, slope, final) - crossing(.3, slope, final)
            for slope, final in ((V_LOW / (rp * main_pf * main_final), main_final), (0, pmic_final))]


def budget(rp, main, branch, limit):
    def passes(extra):
        return max(rise_ns(rp, SERIES_HIGH, main + extra, branch)) <= limit

    if not passes(0) or main + branch > 400:
        return None
    low, high = 0, 400 - main - branch
    for _ in range(45):
        extra = (low + high) / 2
        if passes(extra):
            low = extra
        else:
            high = extra
    return low


def low_state(pullup, is_pmic, ron):
    rp = pullup * (1 - TOL)
    series = SERIES_HIGH if is_pmic else 1
    current = (V_HIGH + LEAK_A * rp) / (rp + ron + series)
    return {
        "sink_mA": current * 1000,
        "output_mV": current * ron * 1000,
        "main_mV": current * (ron + series) * 1000,
    }


def sweep(geometry, stacks):
    cases = {}
    for name, stack in stacks.items():
        outer = per_mm(stack, "outside", .2)
        inner = per_mm(stack, "inner", .2)
        cases[name] = []
        for label, elongation, inner_fraction, vias, via_pf, pin_pf in (
            ("short", 1.0, 1.0, 4, .2, 5),
            ("detour", 1.6, .75, 4, .8, 10),
            ("high_load", 1.6, .75, 4, .8, 50),
        ):
            lengths = [elongation * gap["straight_mm"] for gap in geometry["opens"]]
            added = sum(lengths) * (inner_fraction * inner + (1 - inner_fraction) * outer) + vias * via_pf
            main = trace_pf(geometry["main_copper"], stack) + 2 * pin_pf + added
            branch = trace_pf(geometry["pmic_copper"], stack) + pin_pf + len(geometry["pmic_copper"]["pth"]) * via_pf
            cases[name].append({
                "case": label, "raccord_lengths_mm": lengths, "inner_length_fraction": inner_fraction,
                "future_pth": vias, "assumed_pf_per_pth": via_pf, "assumed_pf_per_ic_node": pin_pf,
                "raccord_capacitance_pf": added, "main_pf": main, "pmic_pf": branch,
                "pullups": {
                    rp: {
                        "rise_main_pmic_ns": rise_ns(rp * (1 + TOL), SERIES_HIGH, main, branch),
                        "remaining_added_main_pf_at_khz": {f: budget(rp * (1 + TOL), main, branch, t)
                                                           for f, t in LIMITS.items()},
                        "raccord_budget_pf_at_khz": {f: budget(rp * (1 + TOL), main - added, branch, t)
                                                     for f, t in LIMITS.items()},
                    } for rp in PULLUPS
                },
            })
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path, help="byte-identical private PCB copy")
    parser.add_argument("drc", type=Path, help="fresh native DRC of private PCB")
    parser.add_argument("usb", type=Path, help="fresh project USB selector verification")
    args = parser.parse_args()
    manifest = EXPERIMENT / "layout-eth-cfg-ext-lcsc.json"
    assert digest(manifest) == MANIFEST_HASH
    checkpoint = read(manifest)
    parent = read(EXPERIMENT / checkpoint["parent_checkpoint"])
    assert digest(EXPERIMENT / parent["board"]) == checkpoint["parent_sha256"] == parent["sha256"]
    source = EXPERIMENT / checkpoint["board"]
    assert args.board.resolve() != source.resolve()
    assert digest(source) == digest(args.board) == checkpoint["sha256"]
    for suffix in (".kicad_pro", ".kicad_dru"):
        assert digest(args.board.with_suffix(suffix)) == digest(source.with_suffix(suffix))
    fresh = read(args.drc)
    baseline = read(EXPERIMENT / checkpoint["drc"])
    assert signatures(fresh, "violations") == signatures(baseline, "violations")
    assert opens_by_net(fresh) == opens_by_net(baseline)
    assert len(fresh["unconnected_items"]) == 289
    assert len(fresh["violations"]) == 121
    usb = read(args.usb)
    assert usb["layout_sha256"] == checkpoint["sha256"]
    assert usb["validated_layout_pairs"] == len(checkpoint["verified_pairs"]) == 917
    assert usb["validated_selector_pairs"] == 4 and not usb["introduced_drc"]
    assert usb["remaining_minimum_joins"] == 289
    board = k.LoadBoard(str(args.board))
    assert board.GetCopperLayerCount() == 6
    geometry = audit(board, fresh)
    stacks = read(EXPERIMENT / "usb-ddr-stack-simulation.json")["stacks"]
    dc = {}
    for rp in PULLUPS:
        rp_low = rp * (1 - TOL)
        at_400 = (V_HIGH - .4) / rp_low + LEAK_A
        pmic_current_at_pad_400 = (V_HIGH - .4 + LEAK_A * rp_low) / (rp_low + SERIES_HIGH)
        dc[rp] = {
            "main_mV_at_PMIC_output_400mV": 400 + SERIES_HIGH * pmic_current_at_pad_400 * 1000,
            "max_pmic_Ron_ohms_at_main_400mV": .4 / at_400 - SERIES_HIGH,
            "samples": {side: {ron: low_state(rp, side == "PMIC", ron) for ron in (50, 133.333, 300)}
                        for side in ("main", "PMIC")},
            "required_sink_mA_at_main_400mV": at_400 * 1000,
            "pmic_pad_max_mV_for_main_400mV": (.4 - SERIES_HIGH * at_400) * 1000,
            "main_sink_pad_max_mV_for_U4_input_400mV": (.4 - at_400) * 1000,
        }
    assert abs(rise_ns(2200, 22, 100, 1e-5, leakage_a=0)[0] - math.log(7 / 3) * .22 * 1000) < .001
    assert budget(2222, 150, 15, 300) is None
    result = {
        "manifest_sha256": MANIFEST_HASH, "board_sha256": checkpoint["sha256"],
        "previous_board_sha256": parent["sha256"], "kicad": k.Version(),
        "verified_layout_pairs": usb["validated_layout_pairs"],
        "verified_usb_selector_pairs": usb["validated_selector_pairs"],
        "native_drc_signature_match": True, "violations": 121, "checkpoint_open_joins": 289,
        "rail_open_U4_pin31_to_pullups": True,
        "assumptions": {
            "pullup_tolerance": TOL, "rail_high_v": V_HIGH, "dc_sourcing_leakage_uA": LEAK_A * 1e6,
            "series_branch_ohms": SERIES_HIGH, "dc_main_path_ohms": 1,
            "rise_max_ns_by_khz": LIMITS, "bus_capacitance_limit_pf": 400,
            "rail_low_v": V_LOW, "rise_pmic_sink_leakage_uA": LEAK_A * 1e6,
            "note": "All swept extra capacitance is placed on the main node.",
        },
        "lot_open_joins": 4, "physical_joins_closed": 0, "window_mm": WINDOW,
        "copper_layers": ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"],
        "geometry": geometry, "rc": {line: sweep(g, stacks) for line, g in geometry.items()},
        "dc_both_frequencies": dc,
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    assert digest(args.board) == digest(source) == checkpoint["sha256"]


if __name__ == "__main__":
    main()
