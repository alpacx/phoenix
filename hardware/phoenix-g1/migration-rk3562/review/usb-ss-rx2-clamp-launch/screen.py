"""Reproduce the read-only LCSC RX2 transmission-line screen."""
import argparse
import cmath
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
MANIFEST = "layout-eth-cfg-ext-lcsc.json"
STACK = "usb-ddr-stack-simulation.json"
HASHES = {
    MANIFEST: "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe",
    STACK: "b64bf8245c88ec33926a45eb29ce0f9dad0c3e2b49620686e9d6373be084e3f7",
}
PADS = [
    [(7.94, 22.50), (11.50, 26.40), (17.60, 18.80)],
    [(7.94, 22.00), (12.00, 26.40), (18.00, 18.80)],
]
EXPECTED = [
    ("J1", "A11", "U8", "4", "USB_RX2_P"),
    ("U8", "4", "U6", "19", "USB_RX2_P"),
    ("J1", "A10", "U8", "5", "USB_RX2_N"),
    ("U8", "5", "U6", "18", "USB_RX2_N"),
]
ZREF = 45
FREQUENCIES = range(5, 2501, 5)
THRESHOLDS = (12, -25, 10)
# Points between the actual launch pads, in signal order.
# These polylines only supply electrical lengths to the model.
CASES = {
    "through": [
        [(8.60, 22.70), (10.70, 25.95), (11.85, 25.80), (16.85, 19.35)],
        [(8.60, 21.85), (11.55, 25.95), (12.70, 25.80), (17.70, 19.35)],
    ],
    "tee_direct": [
        [(8.55, 22.70), (11.0, 22.35), (16.85, 19.35)],
        [(8.55, 21.85), (11.85, 22.35), (17.70, 19.35)],
    ],
    "tee_near_clamp": [
        [(8.55, 22.70), (11.25, 25.75), (16.85, 19.35)],
        [(8.55, 21.85), (12.10, 25.75), (17.70, 19.35)],
    ],
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def plane_projection(board):
    """Sample centerlines against the saved In1 ground fill."""
    zones = board.split("\n\t(zone\n")[1:]
    ground = next(zone for zone in zones if zone.startswith(
        '\t\t(net "GND")\n\t\t(layer "In1.Cu")'))
    polygon = ground.split("(filled_polygon", 1)[1]
    points = [tuple(map(float, xy)) for xy in re.findall(r"\(xy ([\d.]+) ([\d.]+)\)", polygon)]
    edges = list(zip(points, points[1:] + points[:1]))

    def covered(x, y):
        crossings = sum((ay > y) != (by > y) and x < ax + (y-ay)*(bx-ax)/(by-ay)
                        for (ax, ay), (bx, by) in edges)
        return bool(crossings % 2)

    result = {}
    for case, lanes in CASES.items():
        result[case] = []
        for lane, points in enumerate(lanes):
            j, clamp, mux = PADS[lane]
            routes = ([[j, *points[:2], clamp, *points[2:], mux]] if case == "through"
                      else [[j, *points, mux], [points[1], clamp]])
            segments = []
            for route in routes:
                for a, b in zip(route, route[1:]):
                    steps = math.ceil(math.dist(a, b) / 0.05)
                    gaps = [step / steps for step in range(steps + 1)
                            if not covered(*(u + (v-u)*step/steps for u, v in zip(a, b)))]
                    segments.append({"from_mm": a, "to_mm": b, "samples": steps + 1,
                                     "uncovered_fractions": gaps})
            result[case].append(segments)
    return result


def read_inputs():
    assert all(sha(ROOT / name) == digest for name, digest in HASHES.items())
    manifest = json.loads((ROOT / MANIFEST).read_text())
    board = ROOT / manifest["board"]
    run = board.parent
    files = [board, *[board.with_suffix(s) for s in (".kicad_pro", ".kicad_dru")],
             *[run / name for name in ("drc.json", "verification.json", "usb.json")]]
    hashes = {path.name: sha(path) for path in files}
    assert hashes[board.name] == manifest["sha256"]
    with tempfile.TemporaryDirectory(prefix="phoenix-rx2-") as directory:
        copy = Path(directory)
        for path in files:
            shutil.copyfile(path, copy / path.name)
        drc = json.loads((copy / "drc.json").read_text())
        audit = json.loads((copy / "verification.json").read_text())
        usb = json.loads((copy / "usb.json").read_text())
        rules = json.loads((copy / files[1].name).read_text())
        default = rules["net_settings"]["classes"][0]
        assert (default["diff_pair_width"], default["diff_pair_gap"]) == (0.20, 0.25)
        assert (default["via_diameter"], default["via_drill"]) == (0.60, 0.30)
        text = (copy / board.name).read_text()
        projection = plane_projection(text)
        assert text.count('(net "USB_RX2_P")') == text.count('(net "USB_RX2_N")') == 3
        assert 'TPD4EUSB30DQAR' in text.split('(property "Reference" "U8"', 1)[1][:700]
        found = []
        for index, (a, pa, b, pb, net) in enumerate(EXPECTED):
            items = next(record["items"] for record in drc["unconnected_items"]
                         if all(any(f"{pad} [{net}] di {ref} su F.Cu" in item["description"]
                                    for item in record["items"])
                                for ref, pad in ((a, pa), (b, pb))))
            positions = {tuple(item["pos"][k] for k in ("x", "y")) for item in items}
            assert positions == set(PADS[index // 2][index % 2:index % 2 + 2])
            assert all(item["uuid"] in text for item in items)
            found.append({"net": net, "pads": [f"{a}.{pa}", f"{b}.{pb}"], "drc_items": items})
        assert len(drc["unconnected_items"]) == audit["open_joins"] == 289
        assert len(drc["violations"]) == 121
        assert all(v["type"] == "via_dangling" for v in drc["violations"])
        assert audit["layout_pairs"] == usb["validated_layout_pairs"] == 917
        assert audit["selector_pairs"] == usb["validated_selector_pairs"] == 4
        assert audit["pcb_sha256"] == usb["layout_sha256"] == hashes[board.name]
        assert not usb["introduced_drc"]
        assert all(sha(copy / name) == digest for name, digest in hashes.items())
    assert all(sha(path) == hashes[path.name] for path in files)
    return hashes, found, projection, json.loads((ROOT / STACK).read_text())["stacks"]


def multiply(left, right):
    a, b, c, d = left
    e, f, g, h = right
    return a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h


def line(omega, length, z, delay):
    phase = omega * length * delay
    cosine, sine = math.cos(phase), 1j * math.sin(phase)
    return cosine, z*sine, sine/z, cosine


def shunt(admittance):
    return 1, 0, admittance, 1


def transition(omega, inductance, stub_mm):
    # Lumped local excess series L and pad C, plus unused PTH barrel.
    barrel = line(omega, stub_mm, 60, 7.0)
    admittance = 1j * omega * 0.10 + barrel[2] / barrel[0]
    half_series = (1, 0.5j * omega * inductance * 1000, 0, 1)
    return multiply(multiply(half_series, shunt(admittance)), half_series)


def geometry(case, lane):
    j, clamp, mux = PADS[lane]
    points = CASES[case][lane]
    assert all(7 <= x <= 19 and 18 <= y <= 27 for x, y in (j, clamp, mux, *points))
    if case == "through":
        a, b, c, d = points
        return [math.dist(j, a), math.dist(a, b), math.dist(b, clamp),
                math.dist(clamp, c), math.dist(c, d), math.dist(d, mux)]
    a, b, c = points
    return [math.dist(j, a), math.dist(a, b), math.dist(b, c),
            math.dist(c, mux), math.dist(b, clamp)]


def network(f, layer, case, lengths, cap, mismatch, stub_mm, offset_ps):
    # omega in radians/ps, capacitance in pF and inductance in pH.
    omega = 2 * math.pi * f / 1e6
    front, inner = layer
    via = transition(omega, 0.30 + mismatch, stub_mm)
    # Pad/land contribution is an assumed 0.10 pF in addition to the TVS.
    load = 1j * omega * (cap + 0.10)
    if case == "through":
        a, b, c, d, e, g = lengths
        elements = [line(omega, a, *front), via, line(omega, b, *inner), via,
                    line(omega, c, *front), shunt(load), line(omega, d, *front),
                    via, line(omega, e, *inner), via, line(omega, g, *front)]
    else:
        a, b, c, d, branch = lengths
        # The T is on In2. The branch returns to the fixed F.Cu pad via its own PTH.
        stub = multiply(via, line(omega, branch, *front))
        sa, sb, sc, sd = stub
        elements = [line(omega, a, *front), via, line(omega, b, *inner),
                    shunt((sc + sd*load)/(sa + sb*load)),
                    line(omega, c, *inner), via, line(omega, d, *front)]
    matrix = line(omega, offset_ps, ZREF, 1)
    for element in elements:
        matrix = multiply(matrix, element)
    return scattering(matrix)


def scattering(matrix):
    a, b, c, d = matrix
    denominator = a + b/ZREF + c*ZREF + d
    return ((a + b/ZREF - c*ZREF - d)/denominator, 2/denominator,
            (-a + b/ZREF - c*ZREF + d)/denominator)


def evaluate(layer, case, lengths, cap, delta_l, barrel, delay_ps=0, cap_delta=0,
             frequencies=FREQUENCIES):
    for f in frequencies:
        def response(freq):
            return [network(freq, layer, case, lengths[lane],
                            max(0, cap + sign*cap_delta/2), sign*delta_l/2,
                            barrel, delay_ps if lane == 0 else 0)
                    for lane, sign in enumerate((1, -1))]

        p, n = response(f)
        lower_p, lower_n = response(f - 0.1)
        upper_p, upper_n = response(f + 0.1)
        phase_step = cmath.phase((upper_p[1]/upper_n[1]) / (lower_p[1]/lower_n[1]))
        skew = -phase_step / (2 * math.pi * 0.2 / 1e6)
        forward, reverse = (p[0]+n[0])/2, (p[2]+n[2])/2
        converted = ((p[0]-n[0])/2, (p[1]-n[1])/2, (p[2]-n[2])/2)

        def db(value):
            return 20 * math.log10(max(abs(value), 1e-15))

        yield (f, -db(forward), -db(reverse), *(db(s) for s in converted), skew)


def summary(rows):
    rows = list(rows)
    return {
        "min_return_loss_db": min(min(row[1:3]) for row in rows),
        "max_conversion_db": max(max(row[3:6]) for row in rows),
        "max_abs_skew_ps": max(abs(row[6]) for row in rows),
        "at_2500_MHz": rows[-1],
    }


def passes(result):
    return (result["min_return_loss_db"] >= THRESHOLDS[0]
            and result["max_conversion_db"] <= THRESHOLDS[1]
            and result["max_abs_skew_ps"] <= THRESHOLDS[2])


def first_limit(test, maximum):
    """First failed step from zero, refined by bisection. No later pass islands."""
    if not test(0):
        return {"limit": None, "status": "fails_at_zero"}
    previous = 0
    for step in range(1, 41):
        next_value = maximum * step / 40
        if not test(next_value):
            low, high = previous, next_value
            for _ in range(13):
                middle = (low + high) / 2
                if test(middle):
                    low = middle
                else:
                    high = middle
            return {"limit": low, "status": "first_failure_bracket", "first_fail": high}
        previous = next_value
    return {"limit": maximum, "status": "at_least"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    # Compare against a shunt capacitor on an otherwise ideal matched line.
    omega = 2 * math.pi * 2500 / 1e6
    expected = 2 / (2 + 1j * omega * 0.9 * ZREF)
    reflection, through, reverse = scattering(shunt(1j * omega * 0.9))
    assert abs(expected - through) < 1e-12
    assert abs(reflection - reverse) < 1e-12
    assert abs(abs(through)**2 + abs(reflection)**2 - 1) < 1e-12
    ideal = scattering(line(omega, 1, ZREF, 6))
    assert abs(ideal[1] - cmath.exp(-1j*omega*6)) < 1e-12
    hashes, joins, projection, stacks = read_inputs()
    result = {"sha256": HASHES | hashes, "open_joins": joins,
              "unchanged_In1_fill_projection": projection,
              "screen": dict(zip(("return_loss_min_db", "conversion_max_db",
                                  "skew_max_ps"), THRESHOLDS)), "stacks": {}}
    with (output / "frequency.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["stack", "topology", "case", "MHz", "RL_J1_dB", "RL_U6_dB",
                         "Scd11_dB", "Scd21_dB", "Scd22_dB", "skew_P_minus_N_ps"])
        for stack, values in stacks.items():
            layer = []
            for side in ("outside", "inner"):
                row = next(r for r in values[side] if (r["width_mm"], r["gap_mm"]) == (.2, .25))
                layer.append((row["ohms"]/2, math.sqrt(row["effective_er"])/.299792458))
            a = values["assumptions"]
            barrel = 1.6 - a["outer_h"] - a["core_h"]
            stack_result = {"Zodd_ohm_and_ps_per_mm": layer, "PTH_stub_mm": barrel, "cases": {}}
            result["stacks"][stack] = stack_result
            for case in CASES:
                raw = [geometry(case, lane) for lane in (0, 1)]
                # Length matching idealized by padding each section up to the longer lane.
                matched = [max(pair) for pair in zip(*raw)]
                def run(lengths, cap=.8, dl=0, delay=0, dc=0):
                    return list(evaluate(layer, case, lengths, cap, dl, barrel, delay, dc))
                sweeps = {
                    "raw_nominal": run(raw),
                    "matched_nominal": run([matched]*2),
                    "matched_stress": run([matched]*2, dl=.05, delay=3, dc=.05),
                    "matched_0p50_pF_stress": run([matched]*2, cap=.50, dl=.05, delay=3, dc=.05),
                    "matched_screen_reference": run([matched]*2, cap=.35),
                }
                stats = {"polyline_points_mm": CASES[case], "raw_lengths_mm": raw,
                         "matched_lengths_mm": matched, "sweeps": {}}
                stack_result["cases"][case] = stats
                for label, rows in sweeps.items():
                    stats["sweeps"][label] = summary(rows)
                    for row in rows:
                        writer.writerow([stack, case, label, row[0],
                                         *(round(value, 8) for value in row[1:])])

                def test(cap, dl=0, branch=None, delay=0, dc=0):
                    lengths = matched if branch is None else [*matched[:-1], branch]
                    # Check either sign relative to the introduced line/cap mismatch.
                    return all(passes(summary(run([lengths]*2, cap, sign*dl, delay, dc)))
                               for sign in ((1, -1) if dl and (delay or dc) else (1,)))

                limits = {
                    "cap_pF_fixed_geometry": first_limit(test, 1.5),
                    "cap_pF_fixed_geometry_with_0p05_nH_3_ps_0p05_pF_mismatch":
                        first_limit(lambda cap: test(cap, dl=.05, delay=3, dc=.05), 1.5),
                }
                for cap, label in ((.8, "nominal"), (.35, "reference")):
                    limits[label] = {
                        "coherent_delta_L_nH_per_via_fixed_geometry":
                            first_limit(lambda dl: test(cap, dl), .6),
                        "extra_lane_delay_ps_fixed_geometry":
                            first_limit(lambda delay: test(cap, delay=delay), 20),
                    }
                    if case != "through":
                        limits[label]["branch_mm_symmetric"] = first_limit(
                            lambda branch: test(cap, branch=branch), 7)
                    else:
                        limits[label]["branch_mm_symmetric"] = {
                            "limit": 0, "status": "through_pad_by_definition"}
                if case != "through":
                    limits["cap_pF_zero_length_branch"] = first_limit(
                        lambda cap: test(cap, branch=0), 1.5)
                stats["limits"] = limits
    (output / "screen.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
