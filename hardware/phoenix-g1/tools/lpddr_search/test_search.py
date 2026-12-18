"""Small test oracles independent of the optimiser. The CAD fixture is optional."""

import unittest
from itertools import combinations
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.ndimage import label as flood

from joint import CASES, baseline, benchmark, block_reasons
from model import Board, LineString
from regions import fronts, solve
from search import Field, Grid, find, reasons, screen, smooth


def exhaustive(blocked, masks, a, b):
    for k in range(len(masks) + 1):
        solutions = []
        for allowed in combinations(sorted(masks), k):
            free = ~blocked
            for n, m in masks.items():
                if n not in allowed:
                    free &= ~m
            labels, _ = flood(free, structure=np.ones((3, 3)))
            if labels[a] and labels[a] == labels[b]:
                solutions.append(list(allowed))
        if solutions:
            return solutions
    return []


class Limits(unittest.TestCase):
    def test_compare_to_exhaustive(self):
        random = np.random.default_rng(6256)
        for _ in range(160):
            size = tuple(random.integers(3, 10, size=2))
            blocked = random.random(size) < 0.24
            masks = {n: random.random(size) < 0.25 for n in "ABCDE"}
            a = (0, 0)
            b = (size[0] - 1, size[1] - 1)
            out = solve(size, [(n, np.nonzero(m)) for n, m in masks.items()], blocked, a, b)
            self.assertFalse(out["truncated"])
            self.assertEqual(out["options"], exhaustive(blocked, masks, a, b))

    def test_duplicates_and_multiword(self):
        shape = (2, 5)
        mask = np.zeros(shape, dtype=bool)
        mask[:, [1, 3]] = True
        ix = np.where(mask)
        obstacles = [(f"c{i}", ix) for i in range(75)]
        r = solve(shape, obstacles + obstacles, np.zeros(shape, bool), (0, 0), (0, 4))
        self.assertEqual(r["minimum"], 75)
        self.assertEqual(len(r["options"]), 1)

    def test_cutoff_is_not_a_proof(self):
        hits, n, limited = fronts([set(), set(), set()], [set(), {2}, {1}], 1, 2, limit=1)
        self.assertEqual(hits, [])
        self.assertEqual(n, 1)
        self.assertTrue(limited)

    def test_open_or_impossible(self):
        shape = (5, 6)
        blocked = np.zeros(shape, bool)
        self.assertEqual(solve(shape, [], blocked, (0, 0), (4, 5))["options"], [[]])
        blocked[2] = True
        self.assertEqual(solve(shape, [], blocked, (0, 0), (4, 5))["options"], [])
        cost = np.where(blocked, np.inf, 1.0)
        self.assertIsNone(find(cost, (0, 0), (4, 5)))
        self.assertIsNone(find(cost, (2, 1), (4, 5)))

    def test_exact_endpoints(self):
        g = Grid((29, 3, 41, 17), 0.0125)
        for t in [[33.2, 5.75], [35.7, 14.25]]:
            self.assertEqual(g.point(g.cell(t)), t)
        with self.assertRaises(ValueError):
            g.cell((33.202, 5.75))

    def test_shortcut_must_preserve_hole(self):
        disk = sh.Point(1, 1).buffer(0.25)
        path = smooth([[0.0, 0.0], [1.0, 0.0], [2.0, 1.0], [2.0, 2.0]], sh.STRtree([disk]))
        self.assertFalse(LineString(path).intersects(disk))
        self.assertEqual(path[0], [0.0, 0.0])
        self.assertEqual(path[-1], [2.0, 2.0])

    def test_continuous_rejection(self):
        p = {
            "simple": True,
            "hits": [],
            "locked": [],
            "windows": [],
            "missing": [],
            "max_turn": 45.0,
            "uncovered_um2": 0.0,
        }
        self.assertFalse(reasons(p, set(), False))
        for kw in [
            {"separation_um": 152.39},
            {"max_turn": 46},
            {"uncovered_um2": 0.01},
            {"simple": False},
            {"locked": ["id"]},
            {"missing": ["ring"]},
            {"windows": ["U2_G9"]},
            {"hits": [{"net": "GND", "kind": "T"}]},
            {"hits": [{"net": "data", "kind": "V"}]},
        ]:
            self.assertTrue(reasons(dict(p, **kw), {"data", "GND"}, False))
        self.assertTrue(reasons(dict(p, windows=["U2_T9"]), set(), True))


ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "results/phase1-89"


@unittest.skipUnless((DATA / "SHA256SUMS").exists(), "local phase 1 snapshot missing")
class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board = Board(DATA, ROOT / "hardware/phoenix-g1/migration-rk3562")

    def test_parent(self):
        self.assertEqual(self.board.identity["controls"], 3382)
        self.assertEqual(self.board.ledger("EXP_GPIO3"), 0)
        self.assertAlmostEqual(self.board.ledger("LPDDR4_A1_A"), 0.001)
        self.assertEqual(self.board.ledger("VDD_NPU"), 14)
        for bad in ["E00", "E34", "E65", "E89", "XX"]:
            with self.assertRaises(ValueError):
                self.board.node(bad)

    def test_frozen_windows_and_lands(self):
        for key in ("E56", "E57"):
            node = self.board.node(key)
            for l in (2, 3, 5):
                self.assertIn("U2_G9", block_reasons(self.board, node, l)["windows"])
            self.assertEqual(len(self.board.missing(node, 3)), int(key == "E56"))
            self.assertTrue(all(v["mm"] < 1.8 for v in self.board.returns(node)))
            f = Field(self.board, node, 3, Grid(CASES["dq10-dq11"][1], 0.025))
            self.assertIsNone(f.cuts()["minimum"])

    def test_replay_old_paths(self):
        for name, expected in [
            ("dq10-dq11", (7, 15)),
            ("dq0-dq4", (14, 33)),
            ("dm1-dq13", (24, 61)),
        ]:
            keys, w = CASES[name]
            b = baseline(self.board, list(map(self.board.node, keys)), Grid(w, 0.025))
            self.assertEqual((len(b["best"]["nets"]), len(b["best"]["objects"])), expected)
            if name == "dq10-dq11":
                self.assertEqual(b["separated"], 0)

    def test_joint_diagnostic_never_overrides_guard(self):
        study = benchmark(self.board, "dq10-dq11", 0.025)
        self.assertEqual(study["scope"], "G9-conditional")
        self.assertFalse(study["integrable"])
        self.assertFalse(study["fixed_copper_solution_found"])
        self.assertEqual(study["cad_closures"], 0)
        self.assertEqual(study["best"]["windows"], ["U2_G9"])
        self.assertGreaterEqual(study["best"]["distance_um"], 152.4)
        self.assertLess(len(study["best"]["nets"]), len(study["baseline"]["best"]["nets"]))
        self.assertEqual(len(study["best"]["missing"]), 1)
        for t in study["best"]["paths"]:
            self.assertEqual(t["failures"], [])
            self.assertEqual(t["uncovered_um2"], 0)
            self.assertLessEqual(t["max_turn"], 45)

    def test_routing_is_not_implied_by_a_path(self):
        f = Field(self.board, self.board.node("E57"), 3, Grid(CASES["dq10-dq11"][1], 0.025), True)
        cut = f.cuts()
        self.assertFalse(cut["truncated"])
        self.assertEqual(cut["minimum"], 3)
        self.assertIsNone(f.guide(set()))
        r = screen(f, cut["options"][0])
        self.assertTrue(r["hits"])
        self.assertEqual(r["windows"], ["U2_G9"])
        self.assertFalse(r["locked"])
        self.assertFalse(r["failures"])


if __name__ == "__main__":
    unittest.main()
