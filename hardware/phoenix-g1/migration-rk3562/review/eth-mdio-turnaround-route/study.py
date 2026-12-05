"""Read-only geometric and timing screen. Run with Python 3.9+."""
from collections import defaultdict, deque
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

OUT = Path(__file__).resolve().parent
PROJECT = OUT.parents[1]
RUNS = PROJECT / "experiments/phy-power-parallel"
MANIFEST = "layout-eth-cfg-ext-lcsc.json"
LAYERS = ("F.Cu", "In2.Cu", "In3.Cu")
REFERENCES = dict(zip(LAYERS, ("In1.Cu", "In1.Cu", "In4.Cu")))
CAP = dict(zip(LAYERS, (0.10, 0.10, 0.10)))  # pF/mm, screening estimate
DELAY = dict(zip(LAYERS, (0.006, 0.0071, 0.0071)))  # ns/mm
PADS = ("U1.AC1", "U1.AC2", "U5.13", "U5.14", "R514.1", "R514.2")
NETS = ("ETH_MDC", "ETH_MDIO")
VIA_CAP, VIA_DELAY = 0.4, 0.012  # pF, ns per PTH
PULL = 1515  # ohm, +1% tolerance
VDD = 3.3
STEP = 0.05  # mm
# Round-trip flight <= 20% of a 1 ns assumed edge, excluding PTH delay.
LUMPED_EDGE_NS = 1.0


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_board(path):
    stack = []
    for token in re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+', path.read_text()):
        if token == "(":
            node = []
            if stack:
                stack[-1].append(node)
            stack.append(node)
        elif token == ")":
            root = stack.pop()
        else:
            stack[-1].append(token.strip('"'))
    if root[0] != "kicad_pcb":
        raise ValueError("Expected KiCad PCB")
    return root


def entries(node, key):
    return [item for item in node if isinstance(item, list) and item[0] == key]


def field(node, key, default=()):
    return next((item[1:] for item in entries(node, key)), default)


def number(node, key):
    return tuple(map(float, field(node, key)))


def rotate(x, y, angle):
    a = math.radians(angle)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def segment_distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length_sq = dx * dx + dy * dy
    t = min(1, max(0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length_sq)) if length_sq else 0
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def samples(a, b):
    count = max(1, math.ceil(math.dist(a, b) / STEP))
    for i in range(count + 1):
        yield tuple(x + (y - x) * i / count for x, y in zip(a, b))


def inside(p, polygon):
    x, y = p
    return sum((a[1] > y) != (b[1] > y) and
               x < a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
               for a, b in polygon.get(math.floor(y * 10), ())) % 2


def inventory(board):
    pads, copper, holes = {}, [], []
    for footprint in entries(board, "footprint"):
        reference = next(p[2] for p in entries(footprint, "property") if p[1] == "Reference")
        x, y, *angle = number(footprint, "at")
        for pad in entries(footprint, "pad"):
            px, py, *pad_angle = number(pad, "at")
            dx, dy = rotate(px, py, angle[0] if angle else 0)
            center = x + dx, y + dy
            w, h = number(pad, "size")
            net = field(pad, "net", [""])[0]
            uuid = field(pad, "uuid")[0]
            layers = field(pad, "layers")
            clearance = 0.0762 if reference == "U1" or net.startswith("LPDDR4_") else 0.2
            name = reference + "." + pad[1]
            if name in PADS:
                pads[name] = dict(xy=center, net=net, uuid=uuid, layers=layers)
            if pad[2] == "np_thru_hole":
                continue
            if pad[3] == "circle":
                distance = lambda p, c=center, r=w / 2: math.dist(p, c) - r
            else:
                def distance(p, c=center, w=w, h=h, a=pad_angle[0] if pad_angle else 0):
                    rx, ry = rotate(p[0] - c[0], p[1] - c[1], -a)
                    return math.hypot(max(0, abs(rx) - w / 2), max(0, abs(ry) - h / 2))
            copper.append((layers, net, clearance, center, max(w, h), uuid, distance))
    for item in entries(board, "segment") + entries(board, "via"):
        net = field(item, "net")[0]
        uuid = field(item, "uuid")[0]
        if item[0] == "via":
            a = b = number(item, "at")
            radius = number(item, "size")[0] / 2
            layers = ("*.Cu",)
            holes.append((a, number(item, "drill")[0] / 2, uuid))
        else:
            a, b = number(item, "start"), number(item, "end")
            radius = number(item, "width")[0] / 2
            layers = field(item, "layer")
        center = tuple((x + y) / 2 for x, y in zip(a, b))
        clearance = 0.0762 if net.startswith("LPDDR4_") else 0.2
        distance = lambda p, a=a, b=b, r=radius: segment_distance(p, a, b) - r
        copper.append((layers, net, clearance, center, math.dist(a, b) / 2 + radius, uuid, distance))
    references = {}
    for zone in entries(board, "zone"):
        layer = field(zone, "layer", [""])[0]
        if field(zone, "net") != ["GND"] or layer not in REFERENCES.values():
            continue
        polygons = []
        for filled in entries(zone, "filled_polygon"):
            points = [tuple(map(float, xy[1:])) for xy in field(filled, "pts")]
            bins = defaultdict(list)
            for a, b in zip(points, points[1:] + points[:1]):
                low, high = sorted((math.floor(a[1] * 10), math.floor(b[1] * 10)))
                for band in range(low, high + 1):
                    bins[band].append((a, b))
            polygons.append(bins)
        references.setdefault(layer, []).extend(polygons)
    return pads, copper, holes, references


def trial(pads, topology, mdc_layer, mdio_layer):
    ac1, ac2, mdc, mdio, pull, _ = [pads[key]["xy"] for key in PADS]
    # Explicit centre lines. These are comparison hypotheses inside the reservation.
    def run(layer, points):
        return [(layer, a, b) for a, b in zip(points, points[1:])]

    def channel(layer, points, first_via, last_via):
        if layer == "F.Cu":
            return run(layer, points), []
        body = [first_via, *points[1:-1], last_via]
        lines = run("F.Cu", [points[0], first_via])
        lines += run(layer, body)
        lines += run("F.Cu", [last_via, points[-1]])
        return lines, [first_via, last_via]

    clock, cv = channel(mdc_layer, [ac1, (44, 26.0), (59, 29.5), mdc],
                        (36.5, 25.1), (65.9, 32.0))
    tee = (62.0, 31.0)
    if topology == "in-line":
        left, lv = channel(mdio_layer, [ac2, (44, 27.1), (59, 33.5), pull],
                           (37.1, 25.6), (62.1, 37.55))
        right, rv = channel(mdio_layer, [pull, (63.8, 35.6), mdio],
                            (62.28, 38.65), (65.9, 31.5))
        return clock, cv, left + right, lv + rv, [], []
    data, dv = channel(mdio_layer, [ac2, (44, 26.7), (59, 30.3), tee, mdio],
                       (37.1, 25.6), (65.9, 31.5))
    if mdio_layer == "F.Cu":
        return clock, cv, data, dv, run(mdio_layer, [tee, pull]), []
    stub_via = (62.28, 38.65)
    branch = run(mdio_layer, [tee, stub_via]) + run("F.Cu", [stub_via, pull])
    return clock, cv, data, dv, branch, [stub_via]


def annulus_inside_reservation(p):
    x, y = p
    return 36.225 <= x <= 65.775 and 24.225 <= y <= 38.775


def screen(lines, vias, net, foreign, foreign_vias, copper, holes, references):
    details = []
    for layer, a, b in lines:
        nearby = [item for item in copper if item[1] != net and
                  (layer in item[0] or "*.Cu" in item[0]) and
                  segment_distance(item[3], a, b) < item[4] + 0.4]
        nearby_lines = [(c, d) for other_layer, c, d in foreign if layer == other_layer]
        blockers = set()
        missing, count = 0, 0
        for p in samples(a, b):
            blockers.update(item[5] for item in nearby if item[6](p) < 0.1 + item[2] - 1e-8)
            if any(segment_distance(p, c, d) < 0.4 - 1e-8 for c, d in nearby_lines):
                blockers.add("other_virtual_trace")
            if any(math.dist(p, v) < 0.525 - 1e-8 for v in foreign_vias):
                blockers.add("other_virtual_via")
            count += 1
            if not any(inside(p, polygon) for polygon in references[REFERENCES[layer]]):
                missing += 1
        details.append(dict(layer=layer, endpoints_mm=[a, b], blockers=sorted(blockers),
                            reference_layer=REFERENCES[layer], samples=count, missing=missing))
    via_details = []
    for p in vias:
        blockers = {item[5] for item in copper if item[1] != net and
                    math.dist(p, item[3]) < item[4] + 0.55 and item[6](p) < 0.225 + item[2]}
        if not annulus_inside_reservation(p):
            blockers.add("annulus_outside_reservation")
        blockers.update(uuid for q, radius, uuid in holes if math.dist(p, q) < 0.35 + radius)
        if any(math.dist(p, q) < 0.65 for q in foreign_vias):
            blockers.add("other_virtual_via")
        via_details.append(dict(xy_mm=p, blockers=sorted(blockers)))
    return dict(segments=details, pth=via_details)


def screen_front_launch(pad, copper, holes, window, step):
    """Sample an independent front-layer exit with all prior copper fixed."""
    x0, y0 = pad["xy"]
    xmin, ymin, xmax, ymax = window
    left = math.ceil((xmin - x0) / step - 1e-8)
    right = math.floor((xmax - x0) / step + 1e-8)
    low = math.ceil((ymin - y0) / step - 1e-8)
    high = math.floor((ymax - y0) / step + 1e-8)
    radius = max(math.dist((x0, y0), (x, y))
                 for x in (xmin, xmax) for y in (ymin, ymax))
    obstacles = [item for item in copper if item[1] != pad["net"] and
                 math.dist(item[3], pad["xy"]) < item[4] + radius + 0.425]
    source_land = next(item[6] for item in copper if item[5] == pad["uuid"])
    front = [item for item in obstacles if "F.Cu" in item[0] or "*.Cu" in item[0]]
    queue = deque([(0, 0)])
    seen = {(0, 0)}
    reachable, exits, vias = [], [], []
    rejected = set()
    while queue:
        x, y = queue.popleft()
        p = x0 + x * step, y0 + y * step
        blocked_by = {item[5] for item in front if item[6](p) < 0.1 + item[2] - 1e-8}
        if blocked_by:
            rejected.update(blocked_by)
            continue
        reachable.append(p)
        if x in (left, right) or y in (low, high):
            exits.append(p)
        # Keep the entire annulus within the reservation and off the source land.
        if (annulus_inside_reservation(p)
                and source_land(p) >= 0.225
                and all(item[6](p) >= 0.225 + item[2] for item in obstacles)
                and all(math.dist(p, q) >= 0.35 + radius for q, radius, _ in holes)):
            vias.append(p)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = x + dx, y + dy
            if left <= q[0] <= right and low <= q[1] <= high and q not in seen:
                queue.append(q)
                seen.add(q)
    return dict(step_mm=step, window_mm=window,
                reachable_points=len(reachable),
                reachable_xy_bounds_mm=[[min(p[i] for p in reachable),
                                         max(p[i] for p in reachable)] for i in range(2)] if reachable else [],
                frontier_blocker_uuids=sorted(rejected), sample_exit_points_mm=exits,
                hypothetical_via_sites_mm=vias)


def timing(clock, cv, data, dv, branch, bv, period, coupling, phy_valid, release):
    def total(lines, coeff):
        return sum(math.dist(a, b) * coeff[layer] for layer, a, b in lines)

    dc = total(clock, DELAY) + len(cv) * VIA_DELAY
    dd = total(data, DELAY) + len(dv) * VIA_DELAY
    stub = total(branch, dict.fromkeys(LAYERS, 1))
    cb = total(branch, CAP) + len(bv) * VIA_CAP
    base = 12 + total(data, CAP) + len(dv) * VIA_CAP  # 2 x 5 pF + 2 pF fixed
    cm = coupling
    # Charge sharing for an instantaneous full-swing aggressor. Use the base
    # capacitance alone to bound the kick while varying the stub loading.
    fraction = cm / (base + cm)
    high_log = -math.log(0.30 - fraction)
    # Include the 1.515 kohm pull-up while the 75 ohm low driver is active.
    low_final = 75 / (PULL + 75)
    low_tau = 0.001 / (1 / PULL + 1 / 75)
    low_log = -math.log((0.8 / VDD - fraction - low_final) / (1 - low_final))
    driven_per_pf = max(0.075 * high_log, low_tau * low_log)
    recovery_per_pf = 0.001 * PULL * high_log
    capacitance = base + cb + cm
    driven = capacitance * driven_per_pf
    recovery = capacitance * recovery_per_pf
    skew = dd - dc
    ta_window = period / 2 - release - dd - 10
    write_window = period / 2 - skew - 10
    read_window = period - dc - phy_valid - dd - 10
    write_hold = period / 2 + skew - 10
    # PHY t6 minimum is zero. No credit for positive flight time in hold.
    read_hold = 0.0
    extra_limit = min(ta_window / recovery_per_pf,
                      write_window / driven_per_pf,
                      read_window / driven_per_pf) - base - cm
    extra = max(0, extra_limit)
    stub_pth_cap = len(bv) * VIA_CAP
    length_limit = max(0, extra_limit - stub_pth_cap) / CAP["F.Cu"]
    lumped_limit = max(0, 0.1 * LUMPED_EDGE_NS - len(bv) * VIA_DELAY) / max(DELAY.values())
    return dict(period_ns=period, coupling_pf=cm, phy_valid_ns=phy_valid,
                release_after_fall_ns=release, clock_flight_ns=dc, mdio_flight_ns=dd,
                branch_mm=stub, branch_pf=cb, base_pf=base, disturbance_mv=1000 * VDD * fraction,
                write_setup_margin_ns=write_window-driven, write_hold_margin_ns=write_hold,
                read_setup_margin_ns=read_window-driven, read_hold_margin_ns=read_hold,
                turnaround_high_margin_ns=ta_window-recovery, recovery_ns=recovery,
                mac_setup_max_ns=read_window + 10 - driven, mac_hold_max_ns=read_hold,
                mac_hold_nominal_flight_only_ns=dc + dd,
                mac_release_max_after_fall_ns=period / 2 - dd - 10 - recovery,
                extra_cap_budget_signed_pf=extra_limit, max_branch_cap_pf=extra,
                feasible_with_zero_length_branch=extra_limit >= stub_pth_cap,
                max_branch_mm=length_limit,
                max_branch_mm_within_lumped_assumption=min(length_limit, lumped_limit),
                max_branch_pf_within_lumped_assumption=min(
                    extra, stub_pth_cap + lumped_limit * CAP["F.Cu"]))


def main():
    manifest = RUNS / MANIFEST
    expected_manifest = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
    data = json.loads(manifest.read_text())
    source = RUNS / data["board"]
    parent_commit = subprocess.check_output(
        ["git", "rev-parse", "5077933^"], cwd=PROJECT, text=True).strip()
    if parent_commit != "cd71b1c5566ff936b5fa1dc051734d1ad0a6322b":
        raise ValueError("Unexpected reservation parent")
    parent_manifest = json.loads((RUNS / data["parent_checkpoint"]).read_text())
    parent_board = RUNS / parent_manifest["board"]
    if (digest(manifest) != expected_manifest or digest(source) != data["sha256"]
            or digest(parent_board) != data["parent_sha256"]):
        raise ValueError("Checkpoint SHA mismatch")

    with tempfile.TemporaryDirectory(prefix="phoenix-mdio-") as directory:
        private = Path(directory) / source.name
        shutil.copyfile(source, private)
        pads, copper, holes, references = inventory(read_board(private))
        drc = json.loads((RUNS / data["drc"]).read_text())
        by_uuid = {pad["uuid"]: name for name, pad in pads.items()}
        joins = [[by_uuid[item["uuid"]] for item in finding["items"]]
                 for finding in drc["unconnected_items"]
                 if all(item["uuid"] in by_uuid for item in finding["items"])]
        expected = [frozenset(pair) for pair in (
            ("U1.AC1", "U5.13"), ("U1.AC2", "R514.1"), ("R514.1", "U5.14"))]
        pullup_pair = ["C515.1", "R514.2"]
        if pullup_pair not in data["verified_pairs"]:
            raise ValueError("Missing prior +3V3_PHY connection for R514")
        if set(map(frozenset, joins)) != set(expected):
            raise ValueError("Unexpected MDIO/MDC opening inventory")

        windows = {
            "U1.AC1": (36, 24, 39, 27),
            "U1.AC2": (36, 24, 39, 27),
            "U5.13": (64, 30, 66, 33),
            "U5.14": (64, 30, 66, 33),
            "R514.1": (61, 36, 64, 39),
        }
        launches = {name: [screen_front_launch(pads[name], copper, holes, window, step)
                           for step in (0.05, 0.025)]
                    for name, window in windows.items()}
        experiments, rows = [], []
        for topology in ("in-line", "branch"):
            for mdc_layer, mdio_layer in (("F.Cu", "F.Cu"), ("In2.Cu", "In3.Cu"),
                                         ("In3.Cu", "In2.Cu")):
                clock, cv, mdio, dv, branch, bv = trial(pads, topology, mdc_layer, mdio_layer)
                all_points = [p for _, a, b in clock + mdio + branch for p in (a, b)]
                if not all(36 <= x <= 66 and 24 <= y <= 39 for x, y in all_points):
                    raise ValueError("Trial outside reservation")
                name = f"{topology} {mdc_layer}/{mdio_layer}"
                c = screen(clock, cv, NETS[0], mdio + branch, dv + bv, copper, holes, references)
                m = screen(mdio + branch, dv + bv, NETS[1], clock, cv, copper, holes, references)
                experiments.append(dict(name=name, mdc=c, mdio=m, branch_start_index=len(mdio)))
                for period in (80, 320, 400):
                    for cm, phy, release in ((0.15, 60, 0), (0.60, 60, 0),
                                             (0.60, 60, 20), (0.60, 300, 20)):
                        rows.append(dict(trial=name, **timing(
                            clock, cv, mdio, dv, branch, bv, period, cm, phy, release)))

        if digest(private) != data["sha256"] or digest(source) != data["sha256"]:
            raise ValueError("PCB changed during screen")

    evidence = dict(parent_commit=parent_commit, manifest_sha256=expected_manifest,
                    pcb_sha256=data["sha256"], parent_pcb_sha256=data["parent_sha256"],
                    project_rule_sha256=digest(source.with_suffix(".kicad_dru")),
                    project_settings_sha256=digest(source.with_suffix(".kicad_pro")),
                    drc_sha256=digest(RUNS / data["drc"]),
                    saved_baseline_counts=dict(open_joins=len(drc["unconnected_items"]),
                                               other_findings=len(drc["violations"])),
                    pads=pads, saved_baseline_joins=joins,
                    saved_pullup_supply_pair=pullup_pair, physical_closures=0,
                    front_launch_screen=launches, geometries=experiments)
    (OUT / "geometry.json").write_text(json.dumps(evidence, indent=2) + "\n")
    with (OUT / "timing.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: round(v, 6) if isinstance(v, float) else v
                          for k, v in row.items()} for row in rows)


if __name__ == "__main__":
    main()
