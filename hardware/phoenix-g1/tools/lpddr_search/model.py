"""Read-only millimetre geometry for paired LPDDR4 search. No pcbnew writes."""

import json
import math
import re
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely as sh
from shapely import LineString, Point, Polygon, box

LAYERS = {2: "In2.Cu", 3: "In3.Cu", 5: "B.Cu"}
HALF = 0.0762 / 2
GAP = 0.0762
AXES = GAP + 2 * HALF
# Scope of the frozen guard.py. Its true_separation() tests all layers.
GUARD_HASH = "3b45cc48c8f040820062bf0f99ec00e47494e1230a63b926936984b81c25a997"
WINDOWS = {
    "U2_G9": box(31.75, 4.90, 34.60, 7.10),
    "U2_T9": box(29.10, 9.90, 32.75, 12.65),
    "AON_West": box(9.55, 21.35, 10.15, 22.25),
}
LOCKED = ("8253a795", "97c86a3e", "a2c3f105", "a72bb677")
DRILL = 0.250
UNIT = 1_000_000


def xy(p):
    return tuple(i / UNIT for i in p)


def poly(p):
    return np.asarray(p, dtype=float) / UNIT


def region(values):
    return sh.union_all([Polygon(poly(r[0]), [poly(i) for i in r[1:]]) for r in values])


def verify(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Hash mismatch: {path.name}")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


@dataclass(frozen=True)
class Node:
    id: str
    net: str
    launch: tuple
    ends: tuple
    pads: tuple


@dataclass(frozen=True)
class Shape:
    uuid: str
    net: str
    kind: str
    axis: object
    # clearance from the centre of a new signal trace to this object's geometry
    radius: float


def sensitive(net):
    return (
        net.startswith(
            (
                "LPDDR4_DQS",
                "LPDDR4_CLK",
                "+",
                "VDD",
                "VCC",
                "PMIC_",
                "USB_",
                "WIFI_RF",
                "WIFI_ANT",
                "EMMC_IO_1V8",
                "EMMC_3V3",
                "PHY_X",
                "ETH_RXCLK",
                "ETH_TXCLK",
            )
        )
        or net == "GND"
    )


class Board:
    def __init__(self, dataset, migration):
        # A matched snapshot is mandatory. Never use a stale export after an adoption.
        self.dataset = Path(dataset)
        sums = {}
        for line in (self.dataset / "SHA256SUMS").read_text().splitlines():
            h, f = line.split("  ", 1)
            sums[f] = h

        def data(name):
            rel = "data/" + name + ".json"
            verify(self.dataset / rel, sums[rel])
            return read(self.dataset / rel)

        self.identity = data("identity")
        migration = Path(migration)
        current = (
            (migration / "README.md")
            .read_text()
            .split("## Checkpoint corrente", 1)[1]
            .split("\n## ", 1)[0]
        )
        if "(" + self.identity["checkpoint"] + ")" not in current:
            raise ValueError("The extraction does not describe the adopted checkpoint")
        manifest = migration / self.identity["checkpoint"]
        verify(manifest, self.identity["manifest"])
        meta = read(manifest)
        pcb = manifest.parent / meta["board"]
        verify(pcb, self.identity["pcb"])
        for ext, key in [(".kicad_dru", "rules_sha256"), (".kicad_pro", "project_sha256")]:
            verify(pcb.with_suffix(ext), meta[key])
        self.budget = read(pcb.parent / "budget.json")
        verify(pcb.parent / "guard.py", GUARD_HASH)
        self.guard = read(pcb.parent / "guard.json")
        if self.guard["sha256"] != self.identity["pcb"]:
            raise ValueError("Wrong guard")
        held = [
            row
            for row in (migration / "BACKLOG.md").read_text().splitlines()
            if row.startswith("| ")
            and ("| In lavorazione |" in row or "| Pronto per integrazione |" in row)
        ]
        self.hold_sha = sha256(chr(10).join(held).encode()).hexdigest()
        self.held = set(re.findall(r"[0-9a-f]{8}-[0-9a-f-]{27}", chr(10).join(held)))
        if self.budget["sha256"] != self.identity["pcb"] or meta["sha256"] != self.identity["pcb"]:
            raise ValueError("Mismatch in budget or manifest")
        self.o = data("objects")
        self.server = data("server-screen")
        self.probes = data("probes")
        self.shapes = {l: [] for l in LAYERS}
        self.vias = {}
        self.control = defaultdict(list)
        for net, pairs in data("controls").items():
            for a, b, source, group in pairs:
                self.control[net].append([a, b, source])
        for uid, t in self.o.items():
            kind, n = t[:2]
            if kind == "V":
                self.vias[uid] = t
                for l in LAYERS:
                    clearance = max(t[4] / UNIT + DRILL, t[3] / UNIT + GAP if l in t[5] else 0)
                    self.shapes[l].append(Shape(uid, n, kind, Point(xy(t[2])), clearance + HALF))
            elif kind == "T" and t[5] in LAYERS:
                self.shapes[t[5]].append(
                    Shape(uid, n, kind, LineString(poly(t[2:4])), t[4] / UNIT + GAP + HALF)
                )
            elif kind == "P":
                for l in LAYERS.keys() & set(t[5]):
                    g = (
                        sh.union_all([Polygon(poly(p)).buffer(0) for p in t[4]])
                        if t[4]
                        else Point(xy(t[2]))
                    )
                    self.shapes[l].append(
                        Shape(uid, n, kind, g, HALF + (0.17 if t[3].startswith("J3.") else GAP))
                    )
        for v in data("extras"):
            is_hole = v["kind"] == "hole"
            for l in LAYERS.keys() & set(v["layers"]):
                self.shapes[l].append(
                    Shape(
                        v["uuid"] + ("/hole" if is_hole else ""),
                        v["net"],
                        "H" if is_hole else "G",
                        region(v["shapes"]),
                        HALF + (DRILL if is_hole else GAP),
                    )
                )
        for j, z in enumerate(data("zones")):
            if z["rule"] and z["blocks"]:
                g = sh.union_all([Polygon(poly(p)).buffer(0) for p in z["contours"]])
                for l in LAYERS.keys() & set(z["layers"]):
                    self.shapes[l].append(Shape(f"keepout-{j}", "", "K", g, HALF))
        for v in self.guard["future"]:
            self.shapes[3].append(
                Shape(
                    v["uuid"] + "/reserve",
                    v["net"],
                    "K",
                    LineString(v["axis"]),
                    v["width_mm"] / 2 + 0.2 + HALF,
                )
            )
        self.planes = {l: region(data("plane-" + str(l))) for l in (1, 4)}
        for plane in self.planes.values():
            sh.prepare(plane)
        self.gnd = [
            (uid, xy(t[2]))
            for uid, t in self.vias.items()
            if t[1] == "GND"
            and all(l in t[5] and sh.intersects_xy(p, *xy(t[2])) for l, p in self.planes.items())
        ]
        self.index = {l: sh.STRtree([s.axis for s in rows]) for l, rows in self.shapes.items()}

    def node(self, key):
        if not re.fullmatch("E[0-9]{2}", key) or not 1 <= int(key[1:]) <= len(self.server):
            raise ValueError(f"Unknown ID: {key}")
        row = self.server[int(key[1:]) - 1]
        if row["vias"] != [1, 1] or not re.fullmatch("LPDDR4_D(Q[0-9]+|M[01])_[AB]", row["net"]):
            raise ValueError(f"{key}: expected one data signal with two via launches")
        ends = tuple(xy(t) for t in row["ends_nm"])
        for uid, pt in zip(row["launch"], ends):
            t = self.vias[uid]
            if t[1] != row["net"] or xy(t[2]) != pt:
                raise ValueError("Wrong launch")
        return Node(
            key, row["net"], tuple(row["launch"]), ends, tuple(tuple(a) for a in row["pads"])
        )

    def near(self, l, g, r=1.6):
        return [
            self.shapes[l][j]
            for j in sorted(self.index[l].query(g, predicate="dwithin", distance=r))
        ]

    def ledger(self, n):
        mm = [
            self.budget[k][n] * 1000
            for k in ("maximum_growth_mm", "incremental_caps_mm")
            if n in self.budget[k]
        ]
        um = [
            self.budget[k][n]
            for k in ("remaining_growth_um", "incremental_spare_um")
            if n in self.budget[k]
        ]
        return round(min(mm + um), 5) if mm + um else None

    def locked(self, s):
        return s.uuid.startswith(LOCKED) or s.uuid in self.held

    def missing(self, node, l):
        return [uid for uid in node.launch if l not in self.vias[uid][5]]

    def returns(self, node):
        result = []
        for uid, p in zip(node.launch, node.ends):
            d, g = min((math.dist(q, p), g) for g, q in self.gnd)
            result.append(
                {"uuid": uid, "ground": g, "mm": round(d, 6), "flashed": self.vias[uid][5]}
            )
        return result

    def voids(self, node, l, window):
        # Same circumscribed local antipad mask as the inherited projection check.
        ref = 1 if l == 2 else 4
        gap = window.difference(self.planes[ref])
        for uid in node.launch:
            t = self.vias[uid]
            r = (
                max(t[4] / UNIT + 0.2505, t[3] / UNIT + 0.2005 if ref in t[5] else 0)
                / math.cos(math.pi / 24)
                + 0.00001
            )
            x, y = xy(t[2])
            gap = gap.difference(
                Polygon(
                    [
                        (
                            x + r * math.cos((j + 0.5) * math.pi / 12),
                            y + r * math.sin((j + 0.5) * math.pi / 12),
                        )
                        for j in range(24)
                    ]
                )
            )
        return gap

    def evaluate(self, node, l, pts, voids):
        line = LineString(pts)
        if (
            max(math.dist(line.coords[0], node.ends[0]), math.dist(line.coords[-1], node.ends[1]))
            > 1e-8
        ):
            raise ValueError("Unanchored path")
        hit = []
        minimum = math.inf
        for s in self.near(l, line):
            if s.net == node.net:
                continue
            delta = s.axis.distance(line) - s.radius
            if delta < -1e-8:
                hit.append(
                    {
                        "uuid": s.uuid,
                        "net": s.net,
                        "kind": s.kind,
                        "deficit_um": round(-1000 * delta, 4),
                    }
                )
            else:
                minimum = min(minimum, delta)
        ref_gap = line.buffer(HALF, quad_segs=32).intersection(voids).area * 1e6
        vec = np.diff(np.asarray(pts), axis=0)
        angles = np.arctan2(vec[:, 1], vec[:, 0])
        turn = max(np.abs(np.diff(np.unwrap(angles))), default=0)
        windows = [k for k, g in WINDOWS.items() if line.distance(g) <= HALF]
        held = [s["uuid"] for s in hit if s["uuid"] in self.held or s["uuid"].startswith(LOCKED)]
        return {
            "id": node.id,
            "net": node.net,
            "layer": LAYERS[l],
            "points": pts,
            "missing": self.missing(node, l),
            "windows": windows,
            "locked": held,
            "length_mm": round(line.length, 6),
            "bends": len(pts) - 2,
            "max_turn": round(float(np.degrees(turn)), 5),
            "simple": bool(line.is_simple),
            "hits": hit,
            "min_other_margin_um": round(minimum * 1000, 4),
            "uncovered_um2": round(ref_gap, 4),
        }
