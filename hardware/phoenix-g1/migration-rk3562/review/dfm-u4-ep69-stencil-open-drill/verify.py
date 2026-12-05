#!/usr/bin/env python3
"""Verify the U4.69 stencil study against KiCad CAM on a private PCB copy."""
import argparse
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re
from decimal import Decimal as D

BASE = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
MANIFEST = BASE / "layout-eth-cfg-ext-lcsc.json"
PCB_HASH = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"

PAD = tuple(map(D, ("57.25", "6.25", "62.75", "11.75")))
APERTURES = {
    "A": tuple(map(D, ("57.35", "6.35", "58.70", "11.65"))),
    "B": tuple(map(D, ("61.30", "6.35", "62.65", "11.65"))),
    "C": tuple(map(D, ("58.97", "6.35", "61.03", "7.70"))),
    "D": tuple(map(D, ("58.97", "10.30", "61.03", "11.65"))),
}
MARGIN = D("0.10")
THICKNESS = D("0.10")
HOLES = list(product(map(D, (59, 60, 61)), map(D, (8, 9, 10))))


def require(condition, description):
    if not condition:
        raise ValueError(description)


def gap(left, right):
    x = max(left[0] - right[2], right[0] - left[2], 0)
    y = max(left[1] - right[3], right[1] - left[3], 0)
    return (D(x)**2 + D(y)**2).sqrt()


def gerber(path):
    data = path.read_text()
    require("%FSLAX46Y46*%" in data and "%MOMM*%" in data, "Unexpected Gerber format")
    require("%LPC*%" not in data, "Unexpected clear Gerber polarity command")
    tools = {}
    flashes = []
    tool = component = pad = None
    for line in data.splitlines():
        if match := re.fullmatch(r"%ADD(\d+)(\w+),([^*]+)\*%", line):
            tools[match[1]] = (match[2], match[3])
        elif match := re.fullmatch(r"D(\d+)\*", line):
            tool = match[1]
        elif match := re.fullmatch(r"%TO\.C,([^*]+)\*%", line):
            component = match[1]
        elif match := re.fullmatch(r"%TO\.P,([^*]+)\*%", line):
            component, pad, *_ = match[1].split(",")
        elif line == "%TD*%":
            component = pad = None
        elif match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
            flashes.append((D(match[1]) / 10**6, -D(match[2]) / 10**6,
                            tools[tool], component, pad))
    return flashes


def local_drills(path):
    data = path.read_text()
    require("absolute / metric / decimal" in data and "\nMETRIC\n" in data,
            "Unexpected Excellon format")
    tools = {}
    local = []
    tool = None
    for line in data.splitlines():
        if match := re.fullmatch(r"(T\d+)C([\d.]+)", line):
            tools[match[1]] = D(match[2])
        elif re.fullmatch(r"T\d+", line):
            tool = line
        elif line.startswith("X"):
            # KiCad alternate oval syntax emits X...Y...G85X...Y... .
            coordinates = re.findall(r"X(-?[\d.]+)Y(-?[\d.]+)", line)
            require(coordinates and ("G85" in line or len(coordinates) == 1),
                    "Unexpected Excellon coordinates")
            points = [(D(x), -D(y)) for x, y in coordinates]
            xs, ys = zip(*points)
            if gap(PAD, (min(xs), min(ys), max(xs), max(ys))) <= tools[tool] / 2 + MARGIN:
                require(len(points) == 1, "Slot near U4.69 needs separate clearance analysis")
                local.append((*points[0], tools[tool]))
    return sorted(local)


def drawing(path):
    def xy(x, y):
        return 55 + (x - PAD[0]) * 60, 40 + (y - PAD[1]) * 60

    items = ['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="420" viewBox="0 0 840 420">',
             '<rect width="840" height="420" fill="white"/>',
             '<g font-family="sans-serif" font-size="14" fill="#192b3b">',
             '<text x="55" y="24" font-size="18">U4.69 · Stencil da 0,10 mm</text>',
             '<rect x="55" y="40" width="330" height="330" fill="#f3f5f8" stroke="#394a59"/>']
    for name, (x0, y0, x1, y1) in APERTURES.items():
        x, y = xy(x0, y0)
        w, h = (x1 - x0) * 60, (y1 - y0) * 60
        items += [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#bce6f5" stroke="#205d7b"/>',
                  f'<text x="{x + w/2}" y="{y + h/2 + 5}" text-anchor="middle">{name}</text>']
    for x, y in HOLES:
        cx, cy = xy(x, y)
        items += [f'<circle cx="{cx}" cy="{cy}" r="15" fill="none" stroke="#b0462b" stroke-dasharray="3 2"/>',
                  f'<circle cx="{cx}" cy="{cy}" r="9" fill="#b0462b"/>']
    notes = ["Quote in mm · X verso destra, Y verso il basso",
             "F.Cu e apertura F.Mask · da (57,25; 6,25) a (62,75; 11,75)",
             "Nove PTH Ø0,30 · tratteggio Ø0,50 con margine",
             "Centri X = 59,00 / 60,00 / 61,00",
             "Centri Y = 8,00 / 9,00 / 10,00",
             "Apertura   (X min; Y min) → (X max; Y max)"]
    for name, (x0, y0, x1, y1) in APERTURES.items():
        notes.append(f"{name}   ({x0}; {y0}) → ({x1}; {y1})".replace(".", ","))
    notes += ["Ponte minimo 0,27 · margine oltre il cerchio Ø0,50: 0,05"]
    for index, note in enumerate(notes):
        items.append(f'<text x="405" y="{62 + index * 27}">{note}</text>')
    items.append('</g>\n</svg>')
    path.write_text("\n".join(items) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("copy", type=Path, help="directory with private PCB and cam subdirectory")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    require(args.copy.resolve() != (BASE / "runs/eth-cfg-ext-lcsc").resolve(),
            "Use a private copy")
    manifest = json.loads(MANIFEST.read_text())
    source = BASE / manifest["board"]
    private = args.copy / source.name
    require(all(sha256(path.read_bytes()).hexdigest() == PCB_HASH
                for path in (source, private)) and manifest["sha256"] == PCB_HASH, "PCB hash mismatch")
    archive = json.loads((BASE / manifest["verification"]).read_text())
    require(archive["pcb_sha256"] == PCB_HASH, "Verification archive hash mismatch")
    cam = args.copy / "cam"
    layers = {layer: gerber(cam / f"phy-joint-{suffix}") for layer, suffix in
              {"F.Cu": "F_Cu.gtl", "F.Mask": "F_Mask.gts", "F.Paste": "F_Paste.gtp"}.items()}
    land = (D(60), D(9), ("R", "5.500000X5.500000"))
    require([flash[:3] for flash in layers["F.Cu"] if flash[3:] == ("U4", "69")].count(land) == 1,
            "F.Cu EP flash mismatch")
    annuli = sorted((x, y) for x, y, shape, ref, pin in layers["F.Cu"]
                    if (ref, pin, shape) == ("U4", "69", ("C", "0.600000")))
    require(annuli == HOLES, "F.Cu PTH land mismatch")
    for layer in ("F.Mask", "F.Paste"):
        hits = [flash[:3] for flash in layers[layer] if PAD[0] <= flash[0] <= PAD[2]
                and PAD[1] <= flash[1] <= PAD[3]]
        require(hits == [land], f"{layer} EP flash mismatch")
    drills = local_drills(cam / "phy-joint-PTH.drl")
    require(drills == [(x, y, D("0.30")) for x, y in HOLES], "PTH pattern mismatch")
    require(not local_drills(cam / "phy-joint-NPTH.drl"), "Unexpected nearby NPTH")

    min_web = min(gap(a, b) for a, b in combinations(APERTURES.values(), 2))
    min_pin_web = None
    for x, y, (shape, size), ref, _ in layers["F.Paste"]:
        if ref != "U4" or (x, y) == land[:2]:
            continue
        require(shape == "O", "Unexpected perimeter paste shape")
        dx, dy = (D(v) / 2 for v in size.split("X"))
        box = (x - dx, y - dy, x + dx, y + dy)
        web = min(gap(aperture, box) for aperture in APERTURES.values())
        min_pin_web = web if min_pin_web is None else min(web, min_pin_web)
    require(min_web >= D("0.25") and min_pin_web >= D("0.25"), "Stencil web too small")

    entries = {}
    for name, rect in APERTURES.items():
        x0, y0, x1, y1 = rect
        w, h = x1 - x0, y1 - y0
        require(PAD[0] <= x0 < x1 <= PAD[2] and PAD[1] <= y0 < y1 <= PAD[3],
                f"{name} outside exposed land")
        area = w * h
        ratio = area / (2 * (w + h) * THICKNESS)
        clear = min(gap(rect, (x, y, x, y)) - dia / 2 for x, y, dia in drills)
        require(ratio >= D("0.66") and clear > MARGIN, f"{name} fails release or drill clearance")
        entries[name] = dict(bounds_mm=rect, width_mm=w, height_mm=h, area_mm2=area,
                             area_ratio=round(ratio, 6), min_drill_edge_mm=clear,
                             min_beyond_expanded_drill_mm=clear - MARGIN)

    pad_area = (PAD[2] - PAD[0]) * (PAD[3] - PAD[1])
    area = sum(entry["area_mm2"] for entry in entries.values())
    coverage = area / pad_area * 100
    require(D(50) <= coverage <= D(70), "Coverage outside target")
    report = dict(pcb_sha256=PCB_HASH, pad="U4.69", net="GND", land_bounds_mm=PAD,
                  land_area_mm2=pad_area, baseline_fpaste_mm2=pad_area,
                  baseline_fpaste_drill_intersections=len(drills), pth_xy_diameter_mm=drills,
                  stencil_mm=THICKNESS, radial_margin_mm=MARGIN, apertures=entries,
                  total_aperture_area_mm2=area, coverage_pct=round(coverage, 6),
                  min_internal_web_mm=min_web, min_u4_perimeter_web_lower_bound_mm=min_pin_web,
                  expanded_drill_intersections=0, net_joins_closed=0,
                  checkpoint_archive={key: archive[key] for key in
                                      ("open_joins", "open_nets", "drc_counts", "layout_pairs",
                                       "selector_pairs")})
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "verification.json").write_text(json.dumps(report, indent=2, default=str) + "\n")
    drawing(args.output / "stencil.svg")


if __name__ == "__main__":
    main()
