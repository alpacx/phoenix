"""Verifica read-only del checkpoint e inviluppo RC di SOC_VBUS_DET."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CHECKPOINT = ROOT / "experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
PCB_SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
NET = 'SOC_VBUS_DET'
RAIL = (3.135, 3.465)
RESISTOR_TOL = 0.01 + 65 * 100e-6
CAP_LOW_FACTOR = 0.90 * 0.85 * 0.50
CAP_HIGH_FACTOR = 1.10 * 1.15
FIXED_PF = 20  # Ipotesi aggregata per ingresso, pad e tronco già presenti.


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def board_evidence():
    assert sha(CHECKPOINT) == MANIFEST_SHA
    manifest = json.loads(CHECKPOINT.read_text())
    source = CHECKPOINT.parent / manifest["board"]
    project = [source, source.with_suffix(".kicad_pro"), source.with_suffix(".kicad_dru")]
    with tempfile.TemporaryDirectory(prefix="phoenix-vbus-") as directory:
        for path in project:
            shutil.copyfile(path, Path(directory) / path.name)
        board = Path(directory) / source.name
        assert sha(board) == sha(source) == manifest["sha256"] == PCB_SHA
        prior_manifest = json.loads((CHECKPOINT.parent / manifest["parent_checkpoint"]).read_text())
        assert sha(CHECKPOINT.parent / prior_manifest["board"]) == manifest["parent_sha256"]
        assert all(sha(path) == sha(Path(directory) / path.name) for path in project)
        pcb = board.read_text()
    report = json.loads((CHECKPOINT.parent / manifest["drc"]).read_text())
    verification = json.loads((CHECKPOINT.parent / manifest["verification"]).read_text())
    usb = json.loads((CHECKPOINT.parent / manifest["usb"]).read_text())
    assert verification["pcb_sha256"] == PCB_SHA == usb["layout_sha256"]
    assert len(report["unconnected_items"]) == verification["open_joins"] == 289
    assert len(manifest["verified_pairs"]) == verification["layout_pairs"] == 917
    assert verification["selector_pairs"] == usb["validated_selector_pairs"] == 4
    assert len(report["violations"]) == 121
    assert all(v["type"] == "via_dangling" for v in report["violations"])
    open_items, = [v["items"] for v in report["unconnected_items"]
                   if any(NET in item["description"] for item in v["items"])]
    pads = {}
    for footprint in re.findall(r'(?ms)^\t\(footprint .*?^\t\)', pcb):
        reference = re.search(r'\(property "Reference" "([^"]+)"', footprint)[1]
        if reference not in {"C1503", "R1505", "R1506", "U1"}:
            continue
        value = re.search(r'\(property "Value" "([^"]+)"', footprint)[1]
        x, y, *angle = map(float, re.search(r'(?m)^\t\t\(at ([^)]+)', footprint)[1].split())
        rotation = math.radians(angle[0] if angle else 0)
        for pad in re.findall(r'(?ms)^\t\t\(pad .*?^\t\t\)', footprint):
            number = re.search(r'\(pad "([^"]+)"', pad)[1]
            if reference == "U1" and number != "1P14":
                continue
            px, py, *_ = map(float, re.search(r'\(at ([^)]+)', pad)[1].split())
            pads[f"{reference}.{number}"] = {
                "value": value,
                "net": re.search(r'\(net "([^"]+)"', pad)[1],
                "uuid": re.search(r'\(uuid "([^"]+)"', pad)[1],
                "xy_mm": [round(x + px * math.cos(rotation) + py * math.sin(rotation), 6),
                          round(y - px * math.sin(rotation) + py * math.cos(rotation), 6)],
            }
            assert '(layers "F.Cu"' in pad
    assert {p for p in pads if pads[p]["net"] == NET} == {"R1505.2", "R1506.1", "C1503.1", "U1.1P14"}
    assert {p: pads[p]["net"] for p in ("R1505.1", "R1506.2", "C1503.2")} == {
        "R1505.1": "+3V3_IO", "R1506.2": "GND", "C1503.2": "GND"}
    assert [pads[p]["value"] for p in ("R1505.2", "R1506.1", "C1503.1")] == ["100k 1%", "1M 1%", "100n"]
    edges = []
    for track in re.findall(r'(?ms)^\t\((?:segment|via|arc)\s.*?^\t\)', pcb):
        if f'(net "{NET}")' in track:
            assert track.startswith("\t(segment\n") and '(layer "F.Cu")' in track
            edges.append([list(map(float, re.search(fr'\({end} ([^)]+)', track)[1].split()))
                          for end in ("start", "end")])
    origin, target = ([i["pos"][axis] for axis in ("x", "y")] for i in open_items)
    assert any(open_items[0]["uuid"] in track and '(net "SOC_VBUS_DET")' in track
               for track in re.findall(r'(?ms)^\t\(segment\s.*?^\t\)', pcb))
    assert origin == [37, 34.4] and target == pads["U1.1P14"]["xy_mm"] == [46.9, 23.9]
    assert open_items[1]["uuid"] == pads["U1.1P14"]["uuid"]
    assert {tuple(p) for edge in edges for p in edge} == {
        tuple(pads[p]["xy_mm"]) for p in ("R1505.2", "R1506.1", "C1503.1")}
    assert len(edges) == 2 and all(origin in edge for edge in edges)
    return dict(pcb_sha256=PCB_SHA, manifest_sha256=MANIFEST_SHA, pads=pads, segments_xy_mm=edges,
                gap_drc=open_items, straight_lower_bound_mm=math.dist(origin, target),
                orthogonal_reference_mm=sum(abs(a-b) for a,b in zip(origin, target)),
                open_joins=289, open_nets=verification["open_nets"], actual_closures=0,
                archived_drc_signatures=121, archived_layout_pairs=917, archived_selector_pairs=4)


def limits(nominal):
    return [nominal * (1 - RESISTOR_TOL), nominal * (1 + RESISTOR_TOL)]


def thevenin(up, down, rail, sink_ua):
    resistance = up * down / (up + down)
    return rail * down / (up + down) - sink_ua * 1e-6 * resistance, resistance


def crossing_factor(initial, final, threshold):
    if initial == threshold:
        return 0
    if not min(initial, final) < threshold < max(initial, final):
        return math.inf
    return math.log(abs(initial - final) / abs(threshold - final))


def powered(up, down, cap_nf, leakage, high, low, rail_off, rail_on=RAIL):
    corners = list(itertools.product(limits(up), limits(down)))
    off = [thevenin(a, b, rail_off, i)[0]
           for a, b in corners for i in (-leakage, leakage)]
    on = [thevenin(a, b, rail, i)[0]
          for a, b in corners for rail in rail_on for i in (-leakage, leakage)]
    off_min, off_max = min(off), max(off)
    # Il clamp a massa può alzare il minimo reale, riducendo il ritardo di salita.
    on_min, on_max = min(on), max(on)
    tau_per_f = max(thevenin(a, b, 0, 0)[1] for a, b in corners)
    rise = crossing_factor(off_min, on_min, high) if on_min > high else math.inf
    fall = crossing_factor(on_max, off_max, low) if off_max < low else math.inf
    cmin = cap_nf * 1e-9 * CAP_LOW_FACTOR
    cmax = cap_nf * 1e-9 * CAP_HIGH_FACTOR

    def delays(factor):
        return [round(factor * tau_per_f * (cmax + (FIXED_PF + route) * 1e-12) * 1e6, 3)
                for route in (0, 5, 50)] if math.isfinite(factor) else [None] * 3

    def budget(deadline_ms):
        if not math.isfinite(max(rise, fall)):
            return None
        return round((deadline_ms * 1e-3 / (tau_per_f * max(rise, fall)) - cmax)
                     * 1e12 - FIXED_PF, 2)

    nominal_on, nominal_r = thevenin(up, down, 3.3, 0)
    nominal_off = thevenin(up, down, rail_off, 0)[0]

    def nominal_delay(initial, final, threshold):
        factor = crossing_factor(initial, final, threshold)
        return round(factor * nominal_r * (cap_nf * 1e-9 + FIXED_PF * 1e-12) * 1e6, 3) if math.isfinite(factor) else None

    return dict(values=[up, down, cap_nf], rail_on_V=rail_on, leakage_abs_uA=leakage, threshold_high_V=high,
                threshold_low_V=low, rail_absent_V=rail_off,
                min_high_margin_mV=round(1000 * (on_min - high), 3),
                min_low_margin_mV=round(1000 * (low - off_max), 3),
                nominal_rise_us=nominal_delay(nominal_off, nominal_on, high),
                nominal_fall_us=nominal_delay(nominal_on, nominal_off, low),
                rise_bound_us=delays(rise), fall_bound_us=delays(fall),
                route_max_pF={str(ms): budget(ms) for ms in (20, 50, 100)},
                max_sink_uA_for_dc_high=round(min(
                    (rail_on[0] - high) / a * 1e6 - high / b * 1e6 for a, b in corners), 3),
                max_source_uA_for_dc_low=round(min(
                    (low - rail_off) / a * 1e6 + low / b * 1e6 for a, b in corners), 3),
                max_input_voltage_V=round(on_max, 6), min_cap_screen_nF=round(cmin * 1e9, 3))


def power_off(up, down, rail, clamp):
    currents = [max(0, (rail - clamp) / a - clamp / b) * 1e6
                for a, b in itertools.product(limits(up), limits(down))]
    return [round(min(currents), 3), round(max(currents), 3)]


def rail_high_impedance():
    """Scarica con la sorgente aperta e la PHY ancora in grado di rilevare."""
    cmax = 100e-9 * CAP_HIGH_FACTOR + (FIXED_PF + 5) * 1e-12
    down = limits(1e6)[1]
    result = []
    for source_ua in (0, 0.1, 1):
        final = source_ua * 1e-6 * down
        factor = crossing_factor(3.249, final, 0.8)
        result.append(dict(source_uA=source_ua, final_V=round(final, 6),
                           fall_us=round(down * cmax * factor * 1e6, 3) if math.isfinite(factor) else None))
    return result


def run():
    variants = [(100e3, 1e6, 100), (100e3, 1e6, 10), (10e3, 100e3, 100)]
    scenarios = [(0, 2.7, 0.8, 0), (1, 2.7, 0.8, 0), (5, 2.7, 0.8, 0),
                 (1, 2.9, 0.8, 0), (0, 3.0, 0.8, 0), (1, 2.7, 0.8, 0.3),
                 (1, 2.7, 0.3, 0.3), (1, 2.7, 0.8, 3.465)]
    rows = [powered(*values, *scenario) for values in variants for scenario in scenarios]
    off = [dict(values_ohm=[up, down], rail_V=rail, clamp_V=clamp,
                injection_steady_uA_range=power_off(up, down, rail, clamp))
           for up, down, _ in (variants[0], variants[2])
           for rail, clamp in itertools.product((0, 0.3, 3.465), (0, 0.3, 0.7))]
    assert rows[1]["rise_bound_us"][0] < rows[1]["rise_bound_us"][-1]
    assert rows[2]["rise_bound_us"] == [None] * 3
    assert rows[7]["fall_bound_us"] == [None] * 3
    assert rows[1]["route_max_pF"]["20"] < 0 < rows[1]["route_max_pF"]["100"]
    assert power_off(100e3, 1e6, 0, 0) == [0, 0]
    assert power_off(10e3, 100e3, 3.465, 0) == [
        round(10 * 3.465 / a * 1e6, 3) for a in reversed(limits(100e3))]
    geometry = board_evidence()
    return dict(geometry=geometry, inputs=dict(rail_on_V=RAIL, resistor_tolerance=RESISTOR_TOL,
                fixed_parasitic_pF=FIXED_PF, route_sweep_pF=[0, 5, 50],
                c1503_low_factor=CAP_LOW_FACTOR, c1503_high_factor=CAP_HIGH_FACTOR),
                powered=rows, wider_rail_screen=powered(*variants[0], *scenarios[1], rail_on=(2.97, 3.63)),
                off_clamp=off, open_source_fall=rail_high_impedance(),
                max_stored_charge_nC_above_clamp={
                    str(clamp): round((100 * CAP_HIGH_FACTOR + (FIXED_PF + 5) / 1000)
                                      * (3.249 - clamp), 3) for clamp in (0, 0.3, 0.7)},
                trace_proxy_pF={stack: round(math.sqrt(dk_eff) / (50 * 299792458) * 1e9
                    * geometry["straight_lower_bound_mm"], 3)
                    for stack, dk_eff in (("3313", 3.3954), ("7628", 3.3283))})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
