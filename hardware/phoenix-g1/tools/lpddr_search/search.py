"""Finite two-signal screening. All scores are advisory. Does not create PCB files."""

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import distance_transform_edt
from skimage.graph import MCP_Geometric

from model import AXES, HALF, WINDOWS, LineString, box, math, sensitive, sh
from regions import solve


@dataclass(frozen=True)
class Grid:
    bounds: tuple
    step: float

    @property
    def size(self):
        x, y, a, b = self.bounds
        return (round((b - y) / self.step) + 1, round((a - x) / self.step) + 1)

    def cell(self, p):
        x, y = [(v - self.bounds[j]) / self.step for j, v in enumerate(p)]
        row, col = round(y), round(x)
        if abs(row - y) + abs(col - x) > 1e-6 or not (
            0 <= row < self.size[0] and 0 <= col < self.size[1]
        ):
            raise ValueError(f"Off grid: {p}")
        return row, col

    def point(self, c):
        return [round(self.bounds[j] + self.step * c[1 - j], 6) for j in (0, 1)]

    def pixels(self, g):
        if g.is_empty:
            return (np.empty(0, dtype=int),) * 2
        a, b, c, d = g.bounds
        x, y = self.bounds[:2]
        ny, nx = self.size
        ix = np.arange(
            max(0, math.floor((a - x) / self.step)), min(nx, math.ceil((c - x) / self.step) + 1)
        )
        iy = np.arange(
            max(0, math.floor((b - y) / self.step)), min(ny, math.ceil((d - y) / self.step) + 1)
        )
        if not (ix.size and iy.size):
            return (np.empty(0, dtype=int),) * 2
        sh.prepare(g)
        rows, cols = np.nonzero(
            sh.intersects_xy(g, x + self.step * ix[None, :], y + self.step * iy[:, None])
        )
        return iy[rows], ix[cols]


def compact(path):
    if len(path) < 3:
        return path
    p = np.asarray(path)
    turns = np.any(np.diff(p, n=2, axis=0) != 0, axis=1)
    return p[np.r_[True, turns, True]].tolist()


def find(cost, a, b):
    if not (np.isfinite(cost[a]) and np.isfinite(cost[b])):
        return None
    engine = MCP_Geometric(cost, fully_connected=True)
    dist, _ = engine.find_costs([a], [b])
    if not np.isfinite(dist[b]):
        return None
    return compact(engine.traceback(b))


def impact(board, s):
    if s.kind != "T":
        return "fixed"
    if sensitive(s.net):
        return "reserved"
    if board.ledger(s.net) is not None and board.ledger(s.net) < 1:
        return "limited"
    return "track"


class Field:
    def __init__(self, board, node, layer, grid, study=False):
        self.board, self.node, self.layer, self.grid = board, node, layer, grid
        self.study = study
        self.a, self.b = map(grid.cell, node.ends)
        self.window = box(*grid.bounds).buffer(0.25)
        self.voids = board.voids(node, layer, self.window)
        self.ref = grid.pixels(self.voids.buffer(HALF + 0.0008))
        self.objects = {}
        self.fixed = np.zeros(grid.size, dtype=bool)
        self.halo = np.zeros(grid.size, dtype=bool)
        for s in board.near(layer, self.window):
            if s.net == node.net:
                continue
            # Grid points guide the search only. Continuous checks follow for each result.
            g = s.axis.buffer(s.radius + 0.0008, quad_segs=24)
            ix = grid.pixels(g)
            if not len(ix[0]):
                continue
            cat = impact(board, s)
            if cat == "fixed" or board.locked(s):
                self.fixed[ix] = True
            else:
                self.objects[s.uuid] = (ix, s.net, cat)
        self.halo[self.ref] = True
        # A separate, always flagged sensitivity study can look inside G9.
        # All other windows, reservations by UUID and fixed shapes still apply.
        for zone, g in WINDOWS.items():
            if study and zone == "U2_G9":
                continue
            self.fixed[grid.pixels(g.buffer(HALF + 0.0008))] = True
        if not study and board.missing(node, layer):
            self.fixed[:] = True

    def cuts(self, mode="protected", extra=0, avoid=None, within=None, credit=frozenset()):
        blocked = self.fixed | self.halo
        if avoid is not None:
            blocked[self.grid.pixels(avoid.buffer(AXES + 0.001))] = True
        obs = []
        for uid, (ix, n, kind) in self.objects.items():
            if (mode == "protected" and kind == "reserved") or (
                within is not None and n not in within
            ):
                blocked[ix] = True
            elif (uid if within is not None else n) not in credit:
                obs.append((uid if within is not None else n, ix))
        return solve(self.grid.size, obs, blocked, self.a, self.b, extra)

    def guide(self, allowed, mode="protected", avoid=None, bias=0, penalty=3, permit=None):
        mat = np.ones(self.grid.size)
        mat[self.fixed | self.halo] = np.inf
        for uid, (ix, n, kind) in self.objects.items():
            if (
                n not in allowed
                or (mode == "protected" and kind == "reserved")
                or (permit is not None and uid not in permit)
            ):
                mat[ix] = np.inf
            else:
                mat[ix] += penalty
        if avoid is not None:
            mat[self.grid.pixels(avoid.buffer(AXES + 0.001))] = np.inf
        route = find(mat, self.a, self.b)
        if route is None:
            return None
        if bias:
            # Try opposite sides of the preferred corridor before declaring a pinch.
            initial = LineString(list(map(self.grid.point, route)))
            mask = np.ones(mat.shape, dtype=bool)
            mask[self.grid.pixels(initial.buffer(self.grid.step * 0.8))] = False
            idx = distance_transform_edt(mask, return_distances=False, return_indices=True)
            dominant = int(abs(self.b[1] - self.a[1]) > abs(self.b[0] - self.a[0]))
            j = 1 - dominant
            axis = np.arange(mat.shape[j])
            delta = ((axis if j else axis[:, None]) - idx[j]) * self.grid.step
            mat[np.isfinite(mat)] = 1.0
            mat += 5.0 * (0.30 + bias * np.clip(delta, -0.30, 0.30))
            route = find(mat, self.a, self.b)
        return list(map(self.grid.point, route))


def clearance_tree(f, allowed, other=None, permitted=None):
    """Oversize buffers are for accelerating visibility queries only."""
    blockers = []
    for s in f.board.near(f.layer, f.window):
        if s.net == f.node.net:
            continue
        if (
            s.kind == "T"
            and not f.board.locked(s)
            and s.net in allowed
            and (permitted is None or s.uuid in permitted)
        ):
            continue
        blockers.append(s.axis.buffer(s.radius + 0.00045, quad_segs=48))
    for k, g in WINDOWS.items():
        if f.study and k == "U2_G9":
            continue
        blockers.append(g.buffer(HALF + 0.00045))
    if other is not None:
        blockers.append(other.buffer(AXES + 0.00045, quad_segs=48))
    blockers.append(f.voids.buffer(HALF + 0.00045, quad_segs=24))
    return sh.STRtree(blockers)


def smooth(points, tree):
    """Shortcuts on the guide, then clip steep corners only inside visible space."""
    if points is None:
        return None

    def clear(a, b):
        return not len(tree.query(LineString([a, b]), predicate="intersects"))

    # Subdivide obscured spans. Only the continuous recheck can accept a shortcut.
    def span(i, j):
        if i + 1 == j or clear(points[i], points[j]):
            return [points[i], points[j]]
        m = (i + j) // 2
        return span(i, m)[:-1] + span(m, j)

    pts = span(0, len(points) - 1)
    for _ in range(3):
        path = [pts[0]]
        for k in range(1, len(pts) - 1):
            if not clear(path[-1], pts[k + 1]):
                path.append(pts[k])
        pts = path + [pts[-1]]
        pts.reverse()
    pts.reverse()
    for _ in range(4):
        out = [pts[0]]
        for a, b, c in zip(pts, pts[1:], pts[2:]):
            ab, bc = math.dist(a, b), math.dist(b, c)
            dot = sum((j - i) * (k - j) for i, j, k in zip(a, b, c)) / (ab * bc)
            if dot < math.cos(math.radians(44.8)):
                w = 0.40 * min(ab, bc)
                for _ in range(9):
                    u = [round(y + (x - y) * w / ab, 6) for x, y in zip(a, b)]
                    v = [round(y + (x - y) * w / bc, 6) for x, y in zip(c, b)]
                    if w >= 0.0005 and clear(u, v):
                        out.extend([u, v])
                        break
                    w *= 0.5
                else:
                    out.append(b)
            else:
                out.append(b)
        pts = out + [pts[-1]]
    return pts


def screen(f, allowed, bias=0, avoid=None, penalty=3, permit=None):
    mode = "protected"
    raw = f.guide(allowed, mode, avoid, bias, penalty, permit)
    if not raw:
        return None
    guide = f.board.evaluate(f.node, f.layer, raw, f.voids)
    # Smoothing must not silently add another obstacle of the same net.
    permitted = {v["uuid"] for v in guide["hits"]}
    pts = smooth(raw, clearance_tree(f, allowed, avoid, permitted))
    r = f.board.evaluate(f.node, f.layer, pts, f.voids)
    r.update(bias=bias, penalty=penalty, raw_bends=len(raw) - 2)
    if avoid is not None:
        r["separation_um"] = round(1000 * avoid.distance(LineString(pts)), 5)
    r["failures"] = reasons(r, allowed, f.study)
    if {v["uuid"] for v in r["hits"]} - permitted:
        r["failures"].append("new obstacle")
    if permit is not None and permitted - set(permit):
        r["failures"].append("grid leakage")
    return r


def reasons(r, allowed, study):
    # 'study' is diagnostic only. It never authorizes a track on the board.
    out = []
    if not r["simple"]:
        out.append("self intersection")
    if r["max_turn"] > 45.00001:
        out.append("turn")
    if r.get("separation_um", 1e6) < AXES * 1000:
        out.append("spacing")
    if r["uncovered_um2"] > 0:
        out.append("reference")
    if any(v["net"] not in allowed or v["kind"] != "T" or sensitive(v["net"]) for v in r["hits"]):
        out.append("unexpected obstacle")
    if r["locked"]:
        out.append("frozen segment")
    if r["missing"] and not study:
        out.append("missing ring")
    if set(r["windows"]) - ({"U2_G9"} if study else set()):
        out.append("window")
    return out
