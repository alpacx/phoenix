"""Generate reproducible paired path studies, never an authorization to lay copper."""

import argparse
import json
from itertools import product
from pathlib import Path
from time import perf_counter

from model import AXES, HALF, LAYERS, WINDOWS, Board, LineString, Point
from search import Field, Grid, screen

CASES = {
    "dq10-dq11": (("E56", "E57"), (29, 3, 41, 17)),
    "dq0-dq4": (("E59", "E68"), (25, 2, 41, 17)),
    "dm1-dq13": (("E51", "E67"), (24, 9, 52, 19)),
}


def hit_ids(path):
    return {v["uuid"] for v in path["hits"]}


def netlist(path):
    return {v["net"] for v in path["hits"]}


def separation(a, b):
    if a["layer"] != b["layer"]:
        return None
    return round(1000 * LineString(a["points"]).distance(LineString(b["points"])), 5)


def pair(a, b):
    nets = sorted(netlist(a) | netlist(b))
    hits = sorted(hit_ids(a) | hit_ids(b))
    gap = separation(a, b)
    return {
        "order": [a["id"], b["id"]],
        "nets": nets,
        "objects": hits,
        "shared": sorted(hit_ids(a) & hit_ids(b)),
        "distance_um": gap,
        "length_mm": round(a["length_mm"] + b["length_mm"], 6),
        "bends": a["bends"] + b["bends"],
        "windows": sorted(set(a["windows"] + b["windows"])),
        "missing": a["missing"] + b["missing"],
        "paths": [a, b],
    }


def score(candidate):
    return (
        len(candidate["nets"]),
        len(candidate["objects"]),
        candidate["length_mm"],
        candidate["bends"],
    )


def baseline(board, nodes, grid):
    # Re-evaluate the exact Phase 1 shapes with the same continuous evaluator.
    groups = []
    for node in nodes:
        voids = board.voids(node, 3, grid_window(grid))
        data = []
        for key, o in board.probes.items():
            if o["edge"] != node.id or o["layer"] != "In3.Cu":
                continue
            val = board.evaluate(node, 3, o["corners"], voids)
            if hit_ids(val) != set(o["hits"]):
                raise ValueError("Mismatch on " + key)
            val["legacy"] = key
            data.append(val)
        if len(data) != 2:
            raise ValueError("Expected two legacy shapes per net")
        groups.append(data)
    combos = [pair(x, y) for x, y in product(*groups)]
    return {
        "best": min(combos, key=score),
        "tested": len(combos),
        "separated": sum(p["distance_um"] >= AXES * 1000 for p in combos),
    }


def grid_window(grid):
    from shapely import box

    return box(*grid.bounds).buffer(0.25)


def block_reasons(board, node, layer):
    pts = [Point(p) for p in node.ends]
    windows = [k for k, zone in WINDOWS.items() if any(zone.distance(p) <= HALF for p in pts)]
    return {
        "windows": windows,
        "missing": board.missing(node, layer),
        "protected_via": [u for u in node.launch if u in board.held],
    }


def layer_scan(board, node, grid, layer):
    blocks = block_reasons(board, node, layer)
    if any(blocks.values()):
        return {"precheck": blocks, "status": "blocked-before-search"}
    f = Field(board, node, layer, grid)
    cut = f.cuts()
    # Individual routes with hypothetical removals are diagnostics, never closures.
    return {
        "precheck": blocks,
        "status": "bounded" if cut["truncated"] else "measured",
        "cuts": cut,
    }


def first_guides(f, options, stats):
    for nets in options[:2]:
        subset = f.cuts(within=nets)
        if subset["truncated"]:
            stats["limited"] += 1
            continue
        for ids in subset["options"][:2]:
            for bias in (0, -1, 1):
                yield screen(f, nets, bias, permit=set(ids))
        # Trade one or more extra segments on allowed nets for space for the partner.
        for bias in (-1, 1):
            yield screen(f, nets, bias, penalty=2)


def valid(p):
    return p is not None and not p["failures"]


def negotiate(f, g, options, stats):
    seen = set()
    for a in first_guides(f, options, stats):
        stats["first_trials"] += 1
        if not valid(a):
            stats["rejected_guides"] += 1
            continue
        key = tuple(map(tuple, a["points"]))
        if key in seen:
            continue
        seen.add(key)
        other = LineString(a["points"])
        # Existing conflicts have already been counted. Charge new nets, then UUIDs.
        added = g.cuts(avoid=other, credit=netlist(a))
        if added["truncated"]:
            stats["limited"] += 1
            continue
        if not added["options"]:
            stats["no_partner"] += 1
        for extra in added["options"][:2]:
            merged = netlist(a) | set(extra)
            ids = g.cuts(avoid=other, within=merged, credit=hit_ids(a))
            if ids["truncated"]:
                stats["limited"] += 1
                continue
            for v in ids["options"][:2]:
                b = screen(g, merged, avoid=other, permit=hit_ids(a) | set(v))
                stats["second_trials"] += 1
                if not valid(b) or separation(a, b) < AXES * 1000:
                    stats["rejected_guides"] += 1
                    continue
                yield pair(a, b)
                break


def improve(candidate, fields):
    """Polish the pair in alternating order. Accept only strict score improvements."""
    winner = candidate
    for _ in range(2):
        before = score(winner)
        for f in fields:
            keep = next(p for p in winner["paths"] if p["id"] != f.node.id)
            avoid = LineString(keep["points"])
            nets = set(winner["nets"])
            ids = f.cuts(avoid=avoid, within=nets, credit=hit_ids(keep))
            if ids["truncated"]:
                continue
            for option in ids["options"][:2]:
                available = hit_ids(keep) | set(option)
                r = screen(f, nets, avoid=avoid, permit=available, penalty=1)
                if valid(r):
                    choice = pair(r, keep)
                    if score(choice) < score(winner):
                        winner = choice
        if before == score(winner):
            break
    return winner


def benchmark(board, name, step):
    start = perf_counter()
    keys, bounds = CASES[name]
    grid = Grid(bounds, step)
    nodes = [board.node(k) for k in keys]
    report = {
        "name": name,
        "step_mm": step,
        "bounds": bounds,
        "baseline": baseline(board, nodes, grid),
        "launches": {
            n.id: {"pads": n.pads, "net": n.net, "returns": board.returns(n)} for n in nodes
        },
    }
    report["layers"] = {
        n.id: {LAYERS[l]: layer_scan(board, n, grid, l) for l in LAYERS} for n in nodes
    }
    # The only exception allowed for diagnosis is G9 with the E56/E57 launch pair.
    # This branch is explicitly separated from eligibility. Neither code path writes CAD.
    study = keys == ("E56", "E57")
    if any(t["precheck"]["protected_via"] for v in report["layers"].values() for t in v.values()):
        raise ValueError("An endpoint is reserved by UUID")
    report["scope"] = "G9-conditional" if study else "current-windows"
    fs = [Field(board, n, 3, grid, study) for n in nodes]
    cuts = {f.node.id: f.cuts() for f in fs}
    report["in3"] = cuts
    trials = []
    for f, g in (fs, fs[::-1]):
        stats = {
            "first": f.node.id,
            "first_trials": 0,
            "second_trials": 0,
            "limited": 0,
            "rejected_guides": 0,
            "no_partner": 0,
        }
        if not cuts[f.node.id]["truncated"]:
            candidates = list(negotiate(f, g, cuts[f.node.id]["options"], stats))
            stats["pairs"] = len(candidates)
            trials.extend(candidates)
        report.setdefault("orders", []).append(stats)
    report["best"] = None
    if trials:
        chosen = min(trials, key=score)
        report["before_polish"] = {"first": chosen["order"][0], "score": score(chosen)}
        report["best"] = improve(chosen, fs)
    report["separated_trials"] = len(trials)
    report["integrable"] = False
    report["fixed_copper_solution_found"] = any(
        not p["objects"] and not p["windows"] and not p["missing"] for p in trials
    )
    report["strict_status"] = (
        "blocked by launch guard"
        if study
        else "study only, unresolved conflicts"
        if report["best"]
        else "no paired guide"
    )
    if report["fixed_copper_solution_found"]:
        report["strict_status"] = "geometry only, requires full CAD review"
    report["diagnostic_only"] = True
    report["cad_closures"] = 0
    if report["best"]:
        best = report["best"]
        report["required_review"] = {
            n: {
                "growth_ceiling_um": board.ledger(n),
                "previous_checks": board.control[n],
                "objects": [u for u in best["objects"] if board.o[u][1] == n],
            }
            for n in best["nets"]
        }
    report["elapsed_s"] = round(perf_counter() - start, 3)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, nargs="+", default=list(CASES))
    parser.add_argument(
        "--step-um", type=float, choices=(25.0, 12.5), nargs="+", default=[25.0, 12.5]
    )
    parser.add_argument("--output", default="phase2-89", help="local subdirectory of results/")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[4]
    target = (root / "results" / args.output).resolve()
    if not target.is_relative_to((root / "results").resolve()) or target.is_relative_to(
        (root / "results/phase1-89").resolve()
    ):
        raise ValueError("Choose a separate output directory below results/")
    target.mkdir(exist_ok=True, parents=True)
    b = Board(root / "results/phase1-89", root / "hardware/phoenix-g1/migration-rk3562")
    for case, step in product(args.case, args.step_um):
        result = benchmark(b, case, step / 1000)
        result.update(identity=b.identity, reservations_sha256=b.hold_sha)
        filename = target / f"{case}-{step:g}um.json"
        filename.write_text(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
        p = result["best"]
        print(
            filename.name,
            result["scope"],
            result["elapsed_s"],
            "s",
            score(result["baseline"]["best"])[:2],
            "->",
            score(p) if p else None,
            "um",
            p["distance_um"] if p else None,
            flush=True,
        )


if __name__ == "__main__":
    main()
