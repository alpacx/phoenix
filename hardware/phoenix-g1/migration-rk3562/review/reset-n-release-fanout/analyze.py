"""Audit the fixed LCSC checkpoint and evaluate conditional reset timing."""
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
LAYOUT = ROOT / "experiments/phy-power-parallel"
MANIFEST = LAYOUT / "layout-eth-cfg-ext-lcsc.json"
PCB_HASH = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
NETLIST = ROOT / "experiments/boot-component-review-parallel/sources/current-integrated.xml"
TARGETS = {
    "U1.1P12": ("46dcbe2d-3720-4016-98ef-247392adc61d", "c1f677ff-5749-4618-a8ff-29c60669f588"),
    "U4.67": ("67942dcb-5c1e-45ea-918f-5937616cd218", "36ea3d0e-0708-4939-8957-225417674445"),
}


def read_json(path):
    return json.loads(path.read_text())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def children(node, name):
    return [item for item in node if isinstance(item, list) and item[0] == name]


def field(node, name):
    return children(node, name)[0][1:]


def xy(node, name):
    return list(map(float, field(node, name)[:2]))


def parse_pcb(path):
    stack = []
    for token in re.finditer(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', path.read_text()):
        value = token.group()
        if value == "(":
            stack.append([])
        elif value == ")":
            node = stack.pop()
            if not stack:
                return node
            stack[-1].append(node)
        else:
            stack[-1].append(json.loads(value) if value.startswith('"') else value)
    raise ValueError("Incomplete PCB")


def reset_pad_inventory(board):
    pads = {}
    for footprint in children(board, "footprint"):
        reference = next(p[2] for p in children(footprint, "property") if p[1] == "Reference")
        x, y = xy(footprint, "at")
        pose = field(footprint, "at")
        angle = math.radians(float(pose[2])) if len(pose) > 2 else 0
        for pad in children(footprint, "pad"):
            if children(pad, "net") != [["net", "RESET_N"]]:
                continue
            dx, dy = xy(pad, "at")
            pads[f"{reference}.{pad[1]}"] = {
                "xy_mm": [round(x + dx * math.cos(angle) + dy * math.sin(angle), 6),
                          round(y - dx * math.sin(angle) + dy * math.cos(angle), 6)],
                "layers": field(pad, "layers"),
                "uuid": field(pad, "uuid")[0],
            }
    return pads


def archived_evidence():
    manifest = read_json(MANIFEST)
    with tempfile.TemporaryDirectory(prefix="phoenix-reset-analysis-") as directory:
        private = Path(directory)
        for key in ("board", "drc", "usb", "verification"):
            shutil.copyfile(LAYOUT / manifest[key], private / key)
        pcb_hash = sha256(private / "board")
        assert pcb_hash == manifest["sha256"] == PCB_HASH
        board = parse_pcb(private / "board")
        drc = read_json(private / "drc")
        usb = read_json(private / "usb")
        verification = read_json(private / "verification")
    assert usb["layout_sha256"] == verification["pcb_sha256"] == pcb_hash
    openings = [row["items"] for row in drc["unconnected_items"]
                if "[RESET_N]" in row["items"][0]["description"]]
    assert len(openings) == len(TARGETS) == 2
    assert {tuple(i["uuid"] for i in row) for row in openings} == set(TARGETS.values())
    pads = reset_pad_inventory(board)
    for row in openings:
        pad, track = row
        target = next(key for key, ids in TARGETS.items() if ids[0] == pad["uuid"])
        assert pads[target]["xy_mm"] == [pad["pos"]["x"], pad["pos"]["y"]]
        segment = next(s for s in children(board, "segment") if field(s, "uuid")[0] == track["uuid"])
        assert field(segment, "net") == ["RESET_N"]
        assert [track["pos"]["x"], track["pos"]["y"]] in [xy(segment, "start"), xy(segment, "end")]
    schematic = ET.parse(NETLIST)
    values = {c.attrib["ref"]: c.findtext("value") for c in schematic.findall(".//components/comp")}
    nets = {f'{i.attrib["ref"]}.{i.attrib["pin"]}': net.attrib["name"]
            for net in schematic.findall(".//nets/net") for i in net}
    assert {pad for pad, net in nets.items() if net == "RESET_N"} == set(pads)
    assert [values[k] for k in ("R412", "R1103", "C411", "U16")] == [
        "10k", "100k", "100n", "SN74LVC1G04DBVR"]
    assert [nets[k] for k in ("R412.1", "R1103.2", "C411.2", "U16.5", "U16.4", "R1507.1")] == [
        "+3V3_PMU", "GND", "GND", "+3V3_AON", "USB_MUX_ENABLE_N", "THERMAL_SHUTDOWN"]
    assert all(v["type"] == "via_dangling" for v in drc["violations"])
    assert len(drc["unconnected_items"]) == 289 and len(drc["violations"]) == 121
    pairs = [p for p in manifest["verified_pairs"] if set(p) <= pads.keys()]
    connected = {"U16.2"}
    while True:
        expanded = connected | {b for pair in pairs if connected.intersection(pair) for b in pair}
        if expanded == connected:
            break
        connected = expanded
    assert connected == pads.keys() - TARGETS.keys()
    reference = read_json(LAYOUT / "jlc-close-reference-stack-simulation.json")["stacks"]["JLC06161H-2116A"]
    outer = next(row for row in reference["outside"] if row["width_mm"] == 0.2 and row["mode"] == "single")
    outer_pf_mm = math.sqrt(outer["effective_er"]) / 0.299792458 / outer["ohms"]
    distances = {}
    for pad, track in openings:
        key = next(k for k, ids in TARGETS.items() if ids[0] == pad["uuid"])
        distances[key] = math.dist(pads[key]["xy_mm"], [track["pos"]["x"], track["pos"]["y"]])
    segments = [s for s in children(board, "segment") if field(s, "net") == ["RESET_N"]]
    returns = {
        layer: sum(math.dist(xy(s, "start"), xy(s, "end")) for s in segments
                   if field(s, "layer") == [layer])
        for layer in sorted({field(s, "layer")[0] for s in segments})
    }
    return {
        "pcb_sha256": pcb_hash, "manifest_sha256": sha256(MANIFEST), "pads": pads,
        "archived_openings": openings, "verified_reset_pairs": pairs,
        "archived_checks": {k: usb[k] for k in ("validated_layout_pairs", "validated_selector_pairs",
                                                 "remaining_minimum_joins", "introduced_drc")},
        "archived_drc_version": drc["kicad_version"], "archived_via_dangling": len(drc["violations"]),
        "straight_line_to_named_endpoint_mm": distances,
        "U4_to_C411_pad_center_mm": math.dist(pads["U4.67"]["xy_mm"], pads["C411.1"]["xy_mm"]),
        "U16_to_TP9_pad_center_mm": math.dist(pads["U16.2"]["xy_mm"], pads["TP9.1"]["xy_mm"]),
        "existing_reset_trace_total_mm_by_layer": returns,
        "existing_reset_vias": sum(field(v, "net") == ["RESET_N"] for v in children(board, "via")),
        "outer_reference_pf_per_mm": outer_pf_mm,
    }


def crossing(start, final, threshold):
    """Time divided by tau for a monotonic exponential, or None if unreachable."""
    if min(start, final) < threshold < max(start, final):
        return math.log((start - final) / (threshold - final))
    if threshold == start:
        return 0.0
    return None


THRESHOLDS = {"U4_input": (0.4, 1.26), "U16_input": (0.8, 2.0),
              "U1_assumed_screen": (0.8, 2.0)}


def timing(cap_pf, probe_ohm, r_up, r_down, supply, sink_ohm, release_us, rail_valid_us):
    g_up = 1 / r_up
    g_off = g_up + 1 / r_down + 1 / probe_ohm
    g_on = g_off + 1 / sink_ohm
    high, low = supply * g_up / g_off, supply * g_up / g_on
    tau_off, tau_on = cap_pf / g_off * 1e-6, cap_pf / g_on * 1e-6
    rows = {}
    for name, (vil, vih) in THRESHOLDS.items():
        rise_l, rise_h = (crossing(low, high, v) for v in (vil, vih))
        fall_l, fall_h = (crossing(high, low, v) for v in (vil, vih))
        assert None not in (rise_l, rise_h, fall_l, fall_h)
        elapsed = rise_l * tau_off
        pulse_us = 25
        pulse_end = low + (high - low) * math.exp(-pulse_us / tau_on)
        pulse_rise_l = crossing(pulse_end, high, vil)
        rows[name] = {
            "fall_to_VIH_us": fall_h * tau_on, "fall_to_VIL_us": fall_l * tau_on,
            "release_to_VIL_us": elapsed, "release_to_VIH_us": rise_h * tau_off,
            "cold_guaranteed_low_after_rail_valid_us": release_us + elapsed - rail_valid_us,
            "guaranteed_low_window_for_25us_reassertion_us": (
                0 if pulse_rise_l is None else pulse_us - fall_l * tau_on + pulse_rise_l * tau_off
            ),
            "rise_band_ns_per_V": (rise_h - rise_l) * tau_off * 1000 / (vih - vil),
            "fall_band_ns_per_V": (fall_l - fall_h) * tau_on * 1000 / (vih - vil),
        }
    vil, vih = THRESHOLDS["U16_input"]
    return {
        "C_total_pf": cap_pf, "high_V": high, "low_V": low,
        "thresholds": rows,
        "U16_rise_worst_local_ns_per_V": tau_off * 1000 / (high - vih),
        "U16_fall_worst_local_ns_per_V": tau_on * 1000 / (vil - low),
        "U16_rise_max_total_pf_local": 10e-3 * (high - vih) * g_off * 1e6,
        "U16_rise_max_total_pf_band": 10e-3 * (vih - vil) * g_off * 1e6 /
        (crossing(low, high, vih) - crossing(low, high, vil)),
        "U16_fall_max_total_pf_local": 10e-3 * (vil - low) * g_on * 1e6,
    }


def early_clamp(ramp_us, assert_us, tau_us, final):
    # Initially discharged, linear pull-up ramp, PMIC high impedance until assertion.
    t = min(ramp_us, assert_us)
    before = final * (t + tau_us * math.expm1(-t / tau_us)) / ramp_us
    return final + (before - final) * math.exp(-(assert_us - t) / tau_us)


def evaluate(evidence):
    # The upper geometry is a sensitivity scenario, not a routed bound.
    lengths = evidence["straight_line_to_named_endpoint_mm"]
    nominal_branches = {key: length * evidence["outer_reference_pf_per_mm"] +
                        (0.5 if key == "U1.1P12" else 0)
                        for key, length in lengths.items()}
    upper_branches = {key: length * 2 * 0.25 + 2 for key, length in lengths.items()}
    c_base = 100000 + 30
    scenarios = {}
    for name, c_pf, probe_pf, probe_r, rup, rdown, supply, ron, t_rel, t_valid in (
        ("nominal_no_probe", c_base + sum(nominal_branches.values()), 0, math.inf, 10000, 100000, 3.3, 100, 8000, 9000),
        ("nominal_active_probe", c_base + sum(nominal_branches.values()), 1, 1e6, 10000, 100000, 3.3, 100, 8000, 9000),
        ("nominal_passive_probe", c_base + sum(nominal_branches.values()), 12, 10e6, 10000, 100000, 3.3, 100, 8000, 9000),
        ("fast_low_capacitance", 50000 + 30 + sum(upper_branches.values()), 1, 1e6, 9500, 105000, 3.63, 30, 8000, 8000),
        ("slow_high_capacitance", 120000 + 30 + sum(upper_branches.values()), 12, 10e6, 10500, 95000, 2.97, 150, 8000, 9000),
        ("remove_C411_idealized_4pf_at_U16", 4, 0, math.inf, 10000, 100000, 3.3, 100, 8000, 8000),
    ):
        result = timing(c_pf + probe_pf, probe_r, rup, rdown, supply, ron, t_rel, t_valid)
        result["assumptions"] = dict(probe_pf=probe_pf, probe_ohm=probe_r if math.isfinite(probe_r) else None,
                                     pullup_ohm=rup, pulldown_ohm=rdown, pullup_V=supply, sink_ohm=ron,
                                     release_us=t_rel, rail_valid_us=t_valid)
        scenarios[name] = result
    nominal = scenarios["nominal_no_probe"]
    limit = nominal["U16_rise_max_total_pf_local"]
    assert limit < 2 and nominal["U16_rise_worst_local_ns_per_V"] > 800000
    assert nominal["thresholds"]["U1_assumed_screen"]["cold_guaranteed_low_after_rail_valid_us"] < 0
    # Inversion of the nominal U1 timing coefficients for an illustrative release deadline.
    u1 = nominal["thresholds"]["U1_assumed_screen"]
    deadline_after_release_us = 1000
    total_budget = deadline_after_release_us * nominal["C_total_pf"] / u1["release_to_VIH_us"]
    limited_branches = {
        key: total_budget - c_base - 12 - (sum(upper_branches.values()) - branch)
        for key, branch in upper_branches.items()
    }
    # An external active edge conditioner does not charge C411 with its fast output.
    driver_rise_ohm = 50
    driver_fall_ohm = 50
    driver_cap_pf = 12 + 4.5
    conditioner_slew = max(driver_rise_ohm * driver_cap_pf * 1e-3 / (3.0 - 2.0),
                           driver_fall_ohm * driver_cap_pf * 1e-3 / 0.8)
    assert conditioner_slew < 10
    route_sensitivity = {
        key: {
            "detour_mm": length * 2,
            "trace_ohm_at_20C_15p2um_0p2mm": 0.01724 * length * 2 / (0.2 * 15.2),
            "delay_ns_at_7p2ps_mm_including_two_full_1p6mm_barrels": (length * 2 + 3.2) * 0.0072,
        }
        for key, length in lengths.items()
    }
    return {
        "route_sensitivity": route_sensitivity,
        "separate_active_driver_screen": {
            "driver_high_V": 3.0, "rise_ohm": driver_rise_ohm, "fall_ohm": driver_fall_ohm,
            "total_load_pf": driver_cap_pf, "worst_local_ns_per_V": conditioner_slew,
            "total_load_max_pf": min(10 * (3.0 - 2.0) / driver_rise_ohm,
                                     10 * 0.8 / driver_fall_ohm) * 1000,
        },
        "nominal_branch_pf": nominal_branches, "detour_sensitivity_branch_pf": upper_branches,
        "assembly_scenarios": scenarios,
        "cold_preclamp_V_at_assert_us_for_1000us_linear_ramp": {
            str(t): early_clamp(1000, t, nominal["C_total_pf"] / 110, nominal["high_V"])
            for t in (0, 250, 500, 1000, 2000)
        },
        "U16_existing_topology_additional_pf_each_branch": 0,
        "U16_existing_topology_signed_pf_before_routing_or_probe": limit - c_base,
        "U1_timing_only_deadline_after_release_us": deadline_after_release_us,
        "U1_timing_only_total_cap_budget_pf": total_budget,
        "timing_only_available_pf_each_with_other_detour_and_12pf_probe": limited_branches,
    }


if __name__ == "__main__":
    evidence = archived_evidence()
    print(json.dumps({"checkpoint": evidence, "model": evaluate(evidence)}, indent=2, allow_nan=False))
