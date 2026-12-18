"""Generate the comparison sheet from verified local JSON, without invoking KiCad."""

import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.patches import Rectangle

from model import WINDOWS

ROOT = Path(__file__).resolve().parents[4]
NAMES = ["dq10-dq11", "dq0-dq4", "dm1-dq13"]
INK = "#133633"
GREEN = "#007758"
BLUE = "#2B50AB"
ORANGE = "#B84320"
CREAM = "#FCFBF8"


def load(folder):
    reports = {}
    native = json.loads((folder / "native-check.json").read_text())
    for fname, check in native["results"].items():
        raw = (folder / fname).read_bytes()
        if sha256(raw).hexdigest() != check["digest"]:
            raise ValueError(fname)
        reports[fname] = json.loads(raw)
    return reports


def table(source, folder):
    with (folder / "confronto.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "studio",
                "passo_um",
                "ambito",
                "reti_prima",
                "reti_dopo",
                "uuid_prima",
                "uuid_dopo",
                "distanza_assi_um",
                "lunghezza_sommata_mm",
                "limiti_di_ricerca_raggiunti",
                "secondi",
                "chiusure_cad",
            ]
        )
        for r in source.values():
            a, b = r["baseline"]["best"], r["best"]
            writer.writerow(
                [
                    r["name"],
                    1000 * r["step_mm"],
                    r["scope"],
                    len(a["nets"]),
                    len(b["nets"]),
                    len(a["objects"]),
                    len(b["objects"]),
                    b["distance_um"],
                    b["length_mm"],
                    sum(i["limited"] for i in r["orders"]),
                    r["elapsed_s"],
                    r["cad_closures"],
                ]
            )


def figure(source, folder):
    tracks = json.loads((ROOT / "results/phase1-89/data/objects.json").read_text())
    fig = plt.figure(figsize=(14, 11), facecolor=CREAM)

    def text(x, y, s, size=11, weight="normal", color=INK, align="left"):
        fig.text(x, y, s, ha=align, va="top", fontsize=size, weight=weight, color=color)

    text(
        0.045,
        0.97,
        "PHOENIX   /   RK3562                  FASE  2     •     RICERCA CONGIUNTA",
        11,
        "bold",
        GREEN,
    )
    text(0.955, 0.97, "7cf1e0c7   /   17.12.2026", 10, "bold", align="right")
    text(0.043, 0.929, "Tre coppie di segnali, prima e dopo la ricerca", 24, "bold")
    text(
        0.045,
        0.875,
        "Confronto su In3.Cu fra gli stessi centri via. Gli assi colorati sono ipotesi. Il rame esistente resta invariato.",
        12,
    )
    text(0.235, 0.825, "01    Due tratti per segnale", 15, "bold")
    text(0.607, 0.825, "02    Ricerca congiunta a 12,5 µm", 15, "bold", GREEN)
    for row, name in enumerate(NAMES):
        r = source[name + "-12.5um.json"]
        a, b = r["baseline"]["best"], r["best"]
        y = 0.789 - row * 0.221
        ids = sorted(r["launches"])
        names = [r["launches"][i]["net"].split("LPDDR4_")[1] for i in ids]
        text(0.045, y, names[0] + "  /  " + names[1], 13, "bold")
        text(0.045, y - 0.038, "Reti interferenti", 10)
        text(0.045, y - 0.06, f"{len(a['nets'])}  →  {len(b['nets'])}", 18, "bold", GREEN)
        text(0.045, y - 0.103, f"Oggetti   {len(a['objects'])} → {len(b['objects'])}", 11)
        text(
            0.045, y - 0.133, "Vincolo G9" if row == 0 else "Piste da spostare", 10, "bold", ORANGE
        )
        x0, y0, x1, y1 = r["bounds"]
        for j, q in enumerate([a, b]):
            ax = fig.add_axes([0.232 + j * 0.373, y - 0.175, 0.34, 0.175])
            ax.set_facecolor("#EFF2EF")
            ax.set_xlim(x0, x1)
            ax.set_ylim(y1, y0)
            ax.set_aspect("equal")
            ax.tick_params(length=2, labelsize=8, colors="#43625F")
            for spine in ax.spines.values():
                spine.set_visible(False)
            background = [
                np.array(t[2:4]) / 1e6 for u, t in tracks.items() if t[0] == "T" and t[5] == 3
            ]
            ax.add_collection(
                LineCollection(background, linewidths=0.7, colors="#CEDAD7", alpha=0.8)
            )
            if row == 0:
                x, ymin, xend, yend = WINDOWS["U2_G9"].bounds
                ax.add_patch(Rectangle((x, ymin), xend - x, yend - ymin, color=ORANGE, alpha=0.16))
            for u in q["objects"]:
                obj = tracks[u]
                if obj[0] == "T":
                    ax.plot(*(np.asarray(obj[2:4]).T / 1e6), lw=1.5, color="#DC896D", alpha=0.9)
                elif obj[0] == "V":
                    ax.scatter(*np.divide(obj[2], 1e6), color=ORANGE, s=16)
            for path in q["paths"]:
                color = [GREEN, BLUE][ids.index(path["id"])]
                x, yv = np.asarray(path["points"]).T
                ax.plot(x, yv, color=color, linewidth=1.95)
                ax.scatter(
                    x[[0, -1]],
                    yv[[0, -1]],
                    s=21,
                    facecolor=CREAM,
                    edgecolor=color,
                    linewidth=1.5,
                    zorder=6,
                )
    text(0.045, 0.112, "●  Primo segnale", 11, "bold", GREEN)
    text(0.22, 0.112, "●  Secondo segnale", 11, "bold", BLUE)
    text(0.42, 0.112, "●  Rame interferente", 11, "bold", ORANGE)
    text(0.955, 0.112, "Assi in mm   ·   Vista schematica", 10, align="right")
    text(
        0.045,
        0.073,
        "DQ10_A e DQ11_A attraversano G9 solo nello studio condizionale. Nessuna delle tre coppie è libera dal rame esistente.",
        11,
    )
    text(
        0.045,
        0.044,
        "I conteggi riguardano le singole coppie. Alcune reti compaiono in più studi.",
        10,
    )
    fig.savefig(folder / "confronto.png", dpi=155, facecolor=CREAM)
    plt.close(fig)


if __name__ == "__main__":
    folder = (ROOT / "results" / sys.argv[1]).resolve()
    if not folder.is_relative_to((ROOT / "results").resolve()):
        raise ValueError("invalid directory")
    reports = load(folder)
    table(reports, folder)
    figure(reports, folder)
