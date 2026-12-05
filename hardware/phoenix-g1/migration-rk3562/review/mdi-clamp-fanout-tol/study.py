"""Read-only KiCad geometry and mixed-mode screening. Python 3 standard library."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from heapq import heappop, heappush
from itertools import product
import json
from math import cos, dist, log10, pi, radians, sin, sqrt
from pathlib import Path
import re
import shutil
import tempfile

OUT = Path(__file__).resolve().parent
EXP = OUT.parents[1] / "experiments" / "phy-power-parallel"
PAIRS = (("1", "2", "P2", "P3"), ("4", "5", "P4", "P7"))
FREQ = (1, *range(5, 501, 5))
RL, CM = 10 ** (-15 / 20), 10 ** (-30 / 20)
CAPS = ((0.3, 0.3), (0.5, 0.5), (0.8, 0.8), (0.3, 0.4), (0.7, 0.8))
COPPER = ("F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def sexpr(path):
    """Read KiCad atoms, including escaped quotes inside strings."""
    stack = []
    for token in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', path.read_text()):
        if token == "(":
            stack.append([])
        elif token == ")":
            node = stack.pop()
            if not stack:
                return node
            stack[-1].append(node)
        else:
            stack[-1].append(token[1:-1] if token.startswith('"') else token)
    raise ValueError(path)


def nodes(node, key):
    return (x for x in node if isinstance(x, list) and x[0] == key)


def field(node, key):
    return next(nodes(node, key))[1:]


def xy(data):
    return tuple(map(float, data[:2]))


def within(point):
    x, y = point
    return 60 <= x <= 78 and 17 <= y <= 38


def board_data(board):
    pads, holes = {}, []
    for fp in nodes(board, "footprint"):
        ref = next(x[2] for x in nodes(fp, "property") if x[1] == "Reference")
        pose = field(fp, "at")
        x, y = xy(pose)
        angle = radians(float(pose[2]) if len(pose) == 3 else 0)
        for pad in nodes(fp, "pad"):
            dx, dy = xy(field(pad, "at"))
            point = (round(x + dx*cos(angle) + dy*sin(angle), 6),
                     round(y - dx*sin(angle) + dy*cos(angle), 6))
            drills = list(nodes(pad, "drill"))
            net = next(nodes(pad, "net"), [None, None])[1]
            record = {"xy": point, "net": net, "layers": field(pad, "layers"),
                      "drill": drills[0][1:] if drills else None}
            if ref in ("U5", "U22", "J2"):
                pads[f"{ref}.{pad[1]}"] = record
            if drills and within(point):
                holes.append({"pad": f"{ref}.{pad[1]}", "kind": pad[2], **record})
    return pads, holes


def paths(board, start, end):
    """Shortest centerline using shared track endpoints and via transitions."""
    graph = defaultdict(list)

    def edge(a, b, weight, description):
        graph[a].append((b, weight, description))
        graph[b].append((a, weight, description))

    assert start["net"] == end["net"]
    for segment in nodes(board, "segment"):
        if field(segment, "net")[0] == start["net"]:
            a = xy(field(segment, "start"))
            b = xy(field(segment, "end"))
            layer = field(segment, "layer")[0]
            edge((a, layer), (b, layer), dist(a, b), layer)
    for via in nodes(board, "via"):
        if field(via, "net")[0] == start["net"]:
            point = xy(field(via, "at"))
            first, last = map(COPPER.index, field(via, "layers"))
            for layer in COPPER[first:last+1]:
                edge((point, "via"), (point, layer), 0, "via")
    queue = [(0, (start["xy"], start["layers"][0]), ())]
    seen = set()
    while queue:
        length, vertex, steps = heappop(queue)
        if vertex in seen:
            continue
        seen.add(vertex)
        if vertex[0] == end["xy"] and vertex[1] in COPPER:
            per_layer = Counter()
            for layer, mm in steps:
                per_layer[layer] += mm
            return {"mm": length, "by_layer_mm": dict(per_layer),
                    "vias": sum(layer == "via" for layer, _ in steps)//2}
        for neighbor, mm, layer in graph[vertex]:
            heappush(queue, (length + mm, neighbor, (*steps, (layer, mm))))
    raise ValueError((start, end))


def geometry(parent, coupon, drc):
    pads, holes = board_data(parent)
    old, _ = board_data(coupon)
    in_window = Counter()
    for key in ("segment", "arc"):
        for t in nodes(parent, key):
            a, b = xy(field(t, "start")), xy(field(t, "end"))
            if (min(a[0], b[0]) <= 78 and max(a[0], b[0]) >= 60
                    and min(a[1], b[1]) <= 38 and max(a[1], b[1]) >= 17):
                in_window[field(t, "layer")[0]] += 1
    result = {"tracks_bbox_by_layer": {layer: in_window[layer] for layer in COPPER},
              "via_centers": sum(within(xy(field(v, "at"))) for v in nodes(parent, "via")),
              "filled_ground_layers": sorted(field(z, "layer")[0] for z in nodes(parent, "zone")
                                             if next(nodes(z, "net"), []) == ["net", "GND"]
                                             and list(nodes(z, "filled_polygon"))),
              "drilled_pads": holes, "window_mm": [60, 78, 17, 38], "pairs": {}}
    for i, (p, n, jp, jn) in enumerate(PAIRS):
        real, chord, tap, pre, post, historical = [], [], [], [], [], []
        for u, j in ((p, jp), (n, jn)):
            a, b, c = (pads[k] for k in (f"U5.{u}", f"U22.{u}", f"J2.{j}"))
            assert a["net"] == b["net"] == c["net"]
            real.extend((a, b, c))
            axy, bxy, cxy = (v["xy"] for v in (a, b, c))
            pre.append(dist(axy, bxy))
            post.append(dist(bxy, cxy))
            dx, dy = cxy[0] - axy[0], cxy[1] - axy[1]
            fraction = ((bxy[0]-axy[0])*dx + (bxy[1]-axy[1])*dy)/(dx*dx+dy*dy)
            fraction = min(1, max(0, fraction))
            tap.append(fraction)
            chord.append(dist(bxy, (axy[0]+fraction*dx, axy[1]+fraction*dy)))
            historical.append(paths(coupon, old[f"U22.{u}"], old[f"J2.{j}"]))
        nets = {r["net"] for r in real}
        opens = [item["items"] for item in drc["unconnected_items"]
                 if any(f"[{net}]" in node["description"]
                        for node in item["items"] for net in nets)]
        assert len(opens) == 4
        for pad in real:
            assert any(xy([n["pos"]["x"], n["pos"]["y"]]) == pad["xy"]
                       for group in opens for n in group)
        result["pairs"][f"MDI{i}"] = {
            "pads": dict(zip([f"U5.{p}", f"U22.{p}", f"J2.{jp}",
                              f"U5.{n}", f"U22.{n}", f"J2.{jn}"], real)),
            "chord_offset_mm": chord, "chord_tap_fraction": tap, "phy_to_clamp_mm": pre,
            "clamp_to_jack_mm": post, "coupon_paths": historical,
            "unconnected": [[n["description"] for n in group] for group in opens],
        }
    return result


def line(theta, z):
    return (cos(theta), 1j*z*sin(theta), 1j*sin(theta)/z, cos(theta))


def cascade(left, right):
    a, b, c, d = left
    e, f, g, h = right
    return a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h


def leg(f, preset, pre, post, stub, cap):
    zdiff, er = preset
    z = zdiff/2
    omega = 2*pi*f*1e6
    beta = omega*sqrt(er)/299792458000
    a, b, c, d = line(beta*stub, z)
    yc = 1j*omega*cap*1e-12
    y = (c+d*yc)/(a+b*yc)
    network = cascade(line(beta*pre, z), cascade((1, 0, y, 1), line(beta*post, z)))
    a, b, c, d = network
    den = a+b/50+c*50+d
    return (a+b/50-c*50-d)/den, 2/den, (-a+b/50-c*50+d)/den


def mixed(f, preset, pre, post, stub, caps):
    rp, tp, qp = leg(f, preset, pre[0], post[0], stub[0], caps[0])
    rn, tn, qn = leg(f, preset, pre[1], post[1], stub[1], caps[1])
    return ((rp+rn)/2, (qp+qn)/2, (rp-rn)/2, (tp-tn)/2, (qp-qn)/2)


def db(value):
    return 20*log10(max(abs(value), 1e-9))


def passes(values):
    return max(map(abs, values[:2])) <= RL and max(map(abs, values[2:])) <= CM


def sweep(preset, pre, post, step=0.25, stop=500):
    """First-failure grid intercepts and a joint box with up to 0.50 mm of skew."""
    @lru_cache(maxsize=None)
    def safe(length, skew):
        # Higher-frequency samples first to reject outlying scenarios early.
        for f in (*range(stop, 0, -25), *range(1, stop+1, 5)):
            for caps, sign, section in product(CAPS, (-1, 1), (0, 1)):
                offsets = (skew, 0) if sign > 0 else (0, skew)
                a = tuple(pre+d for d in offsets) if section == 0 else (pre, pre)
                b = tuple(post+d for d in offsets) if section == 1 else (post, post)
                s = (length, max(0, length-skew))
                # Exchange the longer branch independently of main-line skew.
                stubs = (s,) if s[0] == s[1] else (s, s[::-1])
                for stub in stubs:
                    if not passes(mixed(f, preset, a, b, stub, caps)):
                        return False
        return True

    def axis(test, count):
        for k in range(count+1):
            if not test(k*step):
                return None if k == 0 else (k-1)*step
        raise RuntimeError("increase sweep extent")

    length = axis(lambda x: safe(x, 0), 240)
    skew = axis(lambda x: safe(0, x), 240)
    joint = None
    if length is not None and skew is not None:
        budget = min(skew, 0.5)
        # A corner can pass even when an interior point fails.
        joint_length = axis(lambda x: all(safe(x, k*step)
                                          for k in range(round(budget/step)+1)), 240)
        joint = [joint_length, budget]
    return {"branch_at_zero_skew_mm": length, "skew_at_zero_branch_mm": skew,
            "joint_branch_and_skew_mm": joint, "step_mm": step, "band_MHz": stop}


def main():
    checkpoint = read(EXP / "layout-eth-cfg-ext-lcsc.json")
    history = read(EXP / "mdi-353-u22-flowthrough-ground-cleanup.json")
    transfer = read(EXP / "mdi-320-u22-mdi01-cumulative-transfer.json")
    parent, coupon = EXP / checkpoint["board"], EXP / history["board"]
    with tempfile.TemporaryDirectory(prefix="phoenix-mdi-readonly-") as directory:
        local = [Path(shutil.copyfile(source, Path(directory)/name))
                 for source, name in [(parent, "checkpoint.pcb"), (coupon, "coupon.pcb")]]
        assert digest(local[0]) == checkpoint["sha256"]
        assert digest(local[1]) == history["sha256"]
        transferred = Path(shutil.copyfile(EXP / transfer["board"],
                                           Path(directory)/"transfer.pcb"))
        assert digest(transferred) == transfer["trial_sha256"]
        transfer_board = sexpr(transferred)
        transfer_counts = Counter(field(x, "net")[0] for key in ("segment", "via")
                                  for x in nodes(transfer_board, key))
        drc = read(EXP / checkpoint["drc"])
        report = geometry(sexpr(local[0]), sexpr(local[1]), drc)
    assert digest(parent) == checkpoint["sha256"]
    assert len(drc["unconnected_items"]) == checkpoint["remaining_minimum_joins"]
    assert dict(Counter(x["type"] for x in drc["violations"])) == checkpoint["drc_counts"]
    verification = read(EXP / checkpoint["verification"])
    usb = read(EXP / checkpoint["usb"])
    assert verification["pcb_sha256"] == usb["layout_sha256"] == checkpoint["sha256"]
    assert verification["layout_pairs"] == usb["validated_layout_pairs"] == 917
    assert verification["selector_pairs"] == usb["validated_selector_pairs"] == 4
    report["transfer_mdi_tracks_vias"] = {net: transfer_counts[net]
                                          for net in ("ETH_MDI0_P", "ETH_MDI0_N",
                                                      "ETH_MDI1_P", "ETH_MDI1_N")}
    report["source"] = {"checkpoint_sha256": digest(parent), "coupon_sha256": digest(coupon),
                        "native_archive": {k: checkpoint[k] for k in
                                           ("remaining_minimum_joins", "open_nets", "drc_counts")},
                        "archived_layout_pairs": 917, "archived_usb_pairs": 4}
    data = read(EXP / "outer-pair-impedance-simulation.json")
    sample = next(s for s in data["samples"] if s["width_mm"] == .2 and s["gap_mm"] == .25)
    presets = {"3313_w020": sample}
    for sample in data["alternative_7628_sensitivity"]:
        if sample["width_mm"] == .24:
            presets[f"7628_w024_er{sample['substrate_er']}"] = sample
    assert all(passes(mixed(f, (100, 3), (3, 3), (15, 15), (0, 0), (0, 0)))
               for f in (1, 500))
    for f in (125, 500):
        values = mixed(f, (100, 3), (3, 3), (15, 15), (0, 0), (.5, .5))
        y = 2j*pi*f*1e6*.5e-12*50
        assert abs(abs(values[0])-abs(y/(2+y))) < 1e-12
        assert not any(values[2:])
        swapped = mixed(f, (100, 3), (3, 3.2), (15, 15), (1, .7), (.8, .7))
        original = mixed(f, (100, 3), (3.2, 3), (15, 15), (.7, 1), (.7, .8))
        assert swapped[:2] == original[:2]
        assert all(a == -b for a, b in zip(swapped[2:], original[2:]))
    with (OUT / "curves.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["pair", "stack", "scenario", "cap_p_pF", "cap_n_pF",
                         "MHz", "Sdd11_dB", "Sdd22_dB", "Scd11_dB", "Scd21_dB", "Scd22_dB"])
        for name, pair in report["pairs"].items():
            pre, post = pair["phy_to_clamp_mm"], pair["clamp_to_jack_mm"]
            historic = [p["mm"] for p in pair["coupon_paths"]]
            pads = list(pair["pads"].values())
            direct = [dist(pads[i]["xy"], pads[i+2]["xy"]) for i in (0, 3)]
            mid = max(a+b for a, b in zip(pre, post))/2
            tap_pre = [f*d for f, d in zip(pair["chord_tap_fraction"], direct)]
            tap_post = [d-a for d, a in zip(direct, tap_pre)]
            pair["matched_screening_trunk_mm"] = 2*mid
            pair["budgets"] = {}
            for stack, sample in presets.items():
                preset = sample["differential_ohms"], sample["effective_er"]
                pair["budgets"][stack] = [sweep(preset, mid, mid, stop=f) for f in (250, 500)]
                scenarios = {
                    "flow_fixed_pad_chords": (pre, post, (0, 0)),
                    "flow_historical_jack_only": ((0, 0), historic, (0, 0)),
                    "tee_straight_trunk": (tap_pre, tap_post, pair["chord_offset_mm"]),
                    "tee_steered_balanced": ((mid, mid), (mid, mid), (0.75, 0.75)),
                    "tee_steered_unequal": ((mid, mid+.5), (mid, mid), (.75, .25)),
                }
                for scenario, (a, b, stub) in scenarios.items():
                    for caps in CAPS:
                        for f in FREQ:
                            values = mixed(f, preset, a, b, stub, caps)
                            writer.writerow([name, stack, scenario, *caps, f,
                                             *(round(db(x), 6) for x in values)])
    report["stack_presets"] = presets
    report["limits_dB"] = {"reflection": db(RL), "conversion": db(CM)}
    report["clamp_capacitance_corners_pF"] = CAPS
    (OUT / "geometry-and-budgets.json").write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    main()
