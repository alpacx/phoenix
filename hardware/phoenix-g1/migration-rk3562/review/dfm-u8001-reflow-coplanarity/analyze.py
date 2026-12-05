"""Replay the U8001 hot-warpage screen from native KiCad exports."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

HW = Path(__file__).resolve().parents[3]
BASE = HW / "migration-rk3562/experiments/phy-power-parallel"
MANIFEST = BASE / "layout-eth-cfg-ext-lcsc.json"
PCB_HASH = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
MANIFEST_HASH = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
DATUM = (38, 9)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def fingerprints(report, key):
    return Counter(
        (v["type"], v["severity"], tuple(sorted(
            (i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in v["items"])))
        for v in report[key]
    )


def gerber(path):
    apertures = {}
    flashes = []
    fab = []
    aperture = ref = pin = None
    plot = path.read_text()
    require("%FSLAX46Y46*%" in plot and "%MOMM*%" in plot, path.name)
    for line in plot.splitlines():
        if match := re.fullmatch(r"%ADD(\d+)(.*)\*%", line):
            apertures[match[1]] = match[2]
        elif match := re.fullmatch(r"D(\d+)\*", line):
            aperture = match[1]
        elif line.startswith("%TO.P,"):
            ref, pin = line[6:-2].split(",")[:2]
        elif line.startswith("%TO.C,"):
            ref, pin = line[6:-2], None
        elif line == "%TD*%":
            ref = pin = None
        elif ref == "U8001" and (match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D0([123])\*", line)):
            x, y = int(match[1]) / 1e6, -int(match[2]) / 1e6
            if match[3] == "3":
                flashes.append((pin, x, y, apertures[aperture]))
            else:
                fab.append((x, y))
    return flashes, fab


def levels(pads, coeff):
    return {p: sum(c * f for c, f in zip(coeff, data["basis"]))
            for p, data in pads.items()}


def evaluate(pads, coeff):
    z = levels(pads, coeff)
    low, high = min(z.values()), max(z.values())
    return {
        "coeff_um": coeff, "low_um": low, "high_um": high,
        "span_um": high - low,
        "compressed": [p for p in z if abs(z[p] - low) < 1e-8],
        "open": [p for p in z if abs(z[p] - high) < 1e-8],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("copy", type=Path, help="directory with PCB, gerber/ and drc.json")
    parser.add_argument("output", type=Path)
    parser.add_argument("--window", type=float, help="usable joint window in µm")
    parser.add_argument("--uncertainty", type=float, default=5,
                        help="assumed additive bound per land in µm")
    args = parser.parse_args()
    require(args.uncertainty >= 0 and (args.window is None or args.window > 0),
            "invalid process bounds")
    manifest = json.loads(MANIFEST.read_text())
    source = BASE / manifest["board"]
    pcb = args.copy / source.name
    require(digest(MANIFEST) == MANIFEST_HASH, "unexpected manifest")
    require(digest(source) == digest(pcb) == manifest["sha256"] == PCB_HASH, "PCB hash mismatch")
    parent = json.loads((BASE / manifest["parent_checkpoint"]).read_text())
    require(digest(BASE / parent["board"]) == parent["sha256"] == manifest["parent_sha256"],
            "parent PCB hash mismatch")
    for suffix in (".kicad_pro", ".kicad_dru"):
        require(digest(source.with_suffix(suffix)) == digest(pcb.with_suffix(suffix)), suffix)
    baseline = json.loads((BASE / manifest["drc"]).read_text())
    replay = json.loads((args.copy / "drc.json").read_text())
    require(fingerprints(baseline, "violations") == fingerprints(replay, "violations"),
            "DRC violation fingerprints differ")

    def open_nets(report):
        return Counter(
            tuple(sorted({re.search(r"\[([^\]]+)\]", i["description"])[1]
                          for i in v["items"]}))
            for v in report["unconnected_items"]
        )

    by_net = open_nets(replay)
    require(by_net == open_nets(baseline), "open groups differ by net")
    counts = {
        "violations": len(replay["violations"]),
        "unconnected_items": len(replay["unconnected_items"]),
        "open_nets": len(by_net),
    }

    copper, _ = gerber(args.copy / "gerber/phy-joint-B_Cu.gbl")
    mask, _ = gerber(args.copy / "gerber/phy-joint-B_Mask.gbs")
    paste, _ = gerber(args.copy / "gerber/phy-joint-B_Paste.gbp")
    _, fab = gerber(args.copy / "gerber/phy-joint-B_Fab.gbr")
    require(len(fab) == 7, "unexpected B.Fab primitive endpoints")
    body = [min(x for x, _ in fab), max(x for x, _ in fab),
            min(y for _, y in fab), max(y for _, y in fab)]
    require(body == [32.25, 43.75, 2.5, 15.5], "B.Fab body mismatch")
    require(Counter((x, y, ap) for _, x, y, ap in copper)
            == Counter((x, y, ap) for _, x, y, ap in mask)
            == Counter((x, y, ap) for _, x, y, ap in paste), "flash mismatch")
    footprints = re.split(r"(?m)^\t\(footprint ", pcb.read_text())
    footprint, = [f for f in footprints if '(property "Reference" "U8001"' in f]
    require(re.search(r'(?m)^\t\t\(at 38 9\)$', footprint), "changed datum or orientation")
    pads = {}
    for block in re.split(r'(?m)^\t\t\(pad ', footprint)[1:]:
        pin = re.match(r'"([^"]+)" smd circle', block)[1]
        x, y = map(float, re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', block).groups())
        require('(size 0.25 0.25)' in block and '(layers "B.Cu" "B.Mask" "B.Paste")' in block,
                pin)
        net = re.search(r'\(net "([^"]+)"\)', block.split("\n\t\t)")[0])
        pads[pin] = {"x_mm": x + DATUM[0], "y_mm": y + DATUM[1],
                     "net": net[1] if net else ""}
    require(len(pads) == len(copper) == 153 and
            {pin: (x, y, ap) for pin, x, y, ap in copper} ==
            {pin: (p["x_mm"], p["y_mm"], "C,0.250000") for pin, p in pads.items()},
            "PCB vs copper land identity/coordinate mismatch")
    require(len({(p["x_mm"], p["y_mm"]) for p in pads.values()}) == 153, "duplicate XY")
    for p in pads.values():
        x, y = p["x_mm"], p["y_mm"]
        require(27 <= x - .125 <= x + .125 <= 49 and 0 <= y - .125 <= y + .125 <= 20,
                "land outside window")
        u, v = (x - DATUM[0]) / 3.25, (y - DATUM[1]) / 3.25
        p["basis"] = (u*u, v*v, u*v)

    hypotheses = {
        "flat": (0, 0, 0), "x_bow": (25, 0, 0), "y_bow": (0, 25, 0),
        "twist": (0, 0, 25), "dome": (25, 25, 0), "saddle": (25, -25, 0),
        "combined_example": (25, 25, 25), "half_x_sensitivity": (12.5, 25, 25),
    }
    vertices = list(product((-25, 25), repeat=3))
    combined = [evaluate(pads, c) for c in vertices]
    worst_span = max(s["span_um"] for s in combined)
    # Independent bound via the exact pairwise support function of the coefficient box.
    pairwise = max(25 * sum(abs(a - b) for a, b in zip(p["basis"], q["basis"]))
                   for p in pads.values() for q in pads.values())
    require(abs(pairwise - worst_span) < 1e-8, "pairwise and vertex span disagree")
    worst = [s for s in combined if abs(s["span_um"] - worst_span) < 1e-8]
    required = worst_span + 2 * args.uncertainty
    window = required if args.window is None else args.window
    opening, compression = {p: 0. for p in pads}, {p: 0. for p in pads}
    for scenario in combined:
        midpoint = (scenario["high_um"] + scenario["low_um"]) / 2
        for pin, z in levels(pads, scenario["coeff_um"]).items():
            opening[pin] = max(opening[pin], z - midpoint)
            compression[pin] = max(compression[pin], midpoint - z)

    rows = []
    for pin, p in pads.items():
        local = 25 * sum(abs(f) for f in p["basis"])
        rows.append({
            "land": f"U8001.{pin}", **{k: p[k] for k in ("x_mm", "y_mm", "net")},
            "datum_min_um": -local, "datum_max_um": local,
            "opening_um": opening[pin], "compression_um": compression[pin],
            "opening_margin_um": window/2 - opening[pin] - args.uncertainty,
            "compression_margin_um": window/2 - compression[pin] - args.uncertainty,
        })
    coords = {p: [pads[p]["x_mm"], pads[p]["y_mm"]] for s in worst
              for p in s["compressed"] + s["open"]}
    sensitivity = [
        {"bounds_um": bounds,
         "required_window_um": max(evaluate(pads, c)["span_um"] for c in
                                   product(*[(-b, b) for b in bounds])) + 2*args.uncertainty}
        for bounds in [(25, 25, 25), (12.5, 25, 25), (25, 12.5, 25),
                       (25, 25, 12.5), (12.5, 12.5, 12.5)]
    ]
    report = {
        "manifest_sha256": MANIFEST_HASH, "pcb_sha256": PCB_HASH,
        "parent_pcb_sha256": manifest["parent_sha256"], "drc": counts,
        "saved_pairs_layout": len(manifest["verified_pairs"]), "closed": 0,
        "land_count": len(pads), "fab_xy_bounds_mm": body,
        "aperture_diameter_mm": dict.fromkeys(("B.Cu", "B.Mask", "B.Paste"), .25),
        "fixed_datum_span_across_scenarios_um": 2 * max(row["datum_max_um"] for row in rows),
        "scenario_span_um": worst_span, "uncertainty_per_land_um": args.uncertainty,
        "required_window_centered_um": required,
        "required_window_fixed_datum_um":
            2 * (max(row["datum_max_um"] for row in rows) + args.uncertainty),
        "evaluated_window_um": window,
        "hypotheses": {name: evaluate(pads, c) for name, c in hypotheses.items()},
        "combined_vertices": combined, "limiting_pad_xy_mm": coords,
        "sensitivity": sensitivity,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    with (args.output / "lands.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: (round(v, 6) or 0.) if isinstance(v, float) else v for k, v in row.items()}
                         for row in rows)
    require(digest(source) == digest(pcb) == PCB_HASH, "PCB changed during analysis")


if __name__ == "__main__":
    main()
