"""Generate SVG envelopes from the screening CSV (Python standard library)."""
from collections import defaultdict
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENARIOS = {
    "flow_fixed_pad_chords": ("In linea, corde a pad fissi", "#2056a0"),
    "flow_historical_jack_only": ("Solo coupon U22–J2", "#525c60"),
    "tee_straight_trunk": ("T, dorsale rettilinea", "#ba5217"),
    "tee_steered_balanced": ("T, rami 0,75 / 0,75 mm", "#147960"),
    "tee_steered_unequal": ("T, rami 0,75 / 0,25 mm", "#92368c"),
}


def plot():
    data = defaultdict(lambda: [-180, -180])
    with (HERE / "curves.csv").open() as stream:
        for row in csv.DictReader(stream):
            stack = row["stack"]
            family = "7628" if stack.startswith("7628") else "3313"
            key = row["pair"], family, row["scenario"], int(row["MHz"])
            reflection = max(float(row[key]) for key in ("Sdd11_dB", "Sdd22_dB"))
            common = max(float(row[key]) for key in ("Scd11_dB", "Scd21_dB", "Scd22_dB"))
            previous = data[key]
            data[key] = [max(previous[0], reflection), max(previous[1], common)]

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="920" viewBox="0 0 1000 920">',
           '<title>Riflessione differenziale e conversione in modo comune</title>',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g font-family="sans-serif" font-size="12" fill="#172533">']
    for i, (name, color) in enumerate(SCENARIOS.values()):
        lx, ly = 48 + (i % 3)*308, 25 + (i // 3)*21
        svg.append(f'<path d="M{lx} {ly-4} h21" stroke="{color}" stroke-width="2"/>')
        svg.append(f'<text x="{lx+27}" y="{ly}">{name}</text>')
    for row, (pair, stack) in enumerate(
            [("MDI0", "3313"), ("MDI0", "7628"), ("MDI1", "3313"), ("MDI1", "7628")]):
        for metric, title in enumerate(("Riflessione differenziale", "Conversione in modo comune")):
            x, y = 55 + metric*495, 82 + row*207
            svg.append(f'<text x="{x}" y="{y-10}">{pair} · {stack} · {title} (dB)</text>')
            for level in (0, -15, -30, -45, -60, -75):
                yy = y-2*level
                stroke = "#b83c39" if level == (-15, -30)[metric] else "#d7dce0"
                svg.append(f'<path d="M{x} {yy} h390" stroke="{stroke}"/>')
                svg.append(f'<text x="{x-9}" y="{yy+4}" text-anchor="end">{level}</text>')
            for f in (0, 125, 250, 375, 500):
                xx = x+390*f/500
                svg.append(f'<text x="{xx}" y="{y+166}" text-anchor="middle">{f}</text>')
            svg.append(f'<text x="{x+407}" y="{y+166}">MHz</text>')
            for scenario, (_, color) in SCENARIOS.items():
                points = [(f, values[metric]) for (p, s, sc, f), values in data.items()
                          if (p, s, sc) == (pair, stack, scenario)]
                coordinates = " ".join(f"{x+390*f/500:.2f},{y-2*max(-75,v):.2f}"
                                       for f, v in sorted(points))
                svg.append(f'<polyline points="{coordinates}" fill="none" stroke="{color}" stroke-width="1.7"/>')
    svg.append('</g></svg>')
    (HERE / "curves.svg").write_text("\n".join(svg)+"\n")


if __name__ == "__main__":
    plot()
