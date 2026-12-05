"""Read-only checkpoint inventory and distributed RF sensitivity study."""
import cmath
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import tempfile


ROOT = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
CHECKPOINT = "layout-eth-cfg-ext-lcsc.json"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
FREQ = [2.4 + i * .002 for i in range(42)] + [2.4835]
PORT = 50
C = 299.792458  # mm/ns
NOMINAL = (.65, .20, .12)  # PTH loop nH, PTH pF, each end launch pF


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((ROOT / name).read_text())


def children(node, name):
    return [item for item in node if isinstance(item, list) and item[0] == name]


def field(node, name, default=()):
    return next((item[1:] for item in children(node, name)), default)


def parse(path):
    tokens = re.finditer(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', path.read_text())
    stack = [[]]
    for match in tokens:
        token = match[0]
        if token == "(":
            stack.append([])
        elif token == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(token.strip('"'))
    assert len(stack) == len(stack[0]) == 1
    return stack[0][0]


def xy(values):
    return tuple(map(float, values[:2]))


def load_board():
    assert digest(ROOT / CHECKPOINT) == MANIFEST_SHA
    manifest = read(CHECKPOINT)
    source = ROOT / manifest["board"]
    parent = ROOT / read(manifest["parent_checkpoint"])["board"]
    assert digest(parent) == manifest["parent_sha256"]
    assert digest(source) == manifest["sha256"]
    with tempfile.TemporaryDirectory(prefix="wifi-rf-") as directory:
        copy = Path(directory) / source.name
        shutil.copyfile(source, copy)
        copy.chmod(0o400)
        board = parse(copy)
        assert digest(copy) == digest(source) == manifest["sha256"]
    return board, manifest


def pad_inventory(board):
    pads, values = {}, {}
    selected = {"U25": {"1", "2"}, "R2001": {"1", "2"}, "J2001": {"1", "2", "3"}}
    for fp in children(board, "footprint"):
        props = {
            item[1]: item[2] for item in children(fp, "property")
        }
        ref = props["Reference"]
        if ref not in selected:
            continue
        values[ref] = props["Value"]
        at = field(fp, "at")
        x, y = xy(at)
        angle = math.radians(float(at[2]) if len(at) > 2 else 0)
        for pad in children(fp, "pad"):
            if pad[1] not in selected[ref]:
                continue
            u, v = xy(field(pad, "at"))
            position = (x + u * math.cos(angle) + v * math.sin(angle),
                        y - u * math.sin(angle) + v * math.cos(angle))
            pads[f"{ref}.{pad[1]}"] = {
                "xy_mm": tuple(round(coordinate, 6) for coordinate in position),
                "layer": field(pad, "layers")[0], "size_mm": xy(field(pad, "size")),
                "net": field(pad, "net")[0], "uuid": field(pad, "uuid")[0],
            }
    return pads, values


def geometry(board, manifest):
    pads, values = pad_inventory(board)
    drc = read(manifest["drc"])
    verify = read(manifest["verification"])
    usb = read(manifest["usb"])
    assert verify["pcb_sha256"] == usb["layout_sha256"] == manifest["sha256"]
    assert len(drc["violations"]) == verify["drc_counts"]["via_dangling"] == 121
    assert len(drc["unconnected_items"]) == verify["open_joins"] == 289
    by_id = {v["uuid"]: name for name, v in pads.items()}
    opens = [sorted(by_id[item["uuid"]] for item in entry["items"])
             for entry in drc["unconnected_items"]
             if all(item["uuid"] in by_id for item in entry["items"])]
    assert opens == [["R2001.1", "U25.2"], ["J2001.1", "R2001.2"]]
    copper = [item for kind in ("segment", "arc", "via") for item in children(board, kind)]
    assert not any(field(item, "net") in (["WIFI_RF"], ["WIFI_ANT"]) for item in copper)
    gnd = [item for item in copper if field(item, "net") == ["GND"]]
    vias = [(xy(field(item, "at")), field(item, "uuid")[0]) for item in gnd
            if item[0] == "via" and not any(token in ("blind", "micro") for token in item[1:])]
    returns = {}
    for key in ("J2001.2", "J2001.3", "U25.1"):
        at = pads[key]["xy_mm"]
        segments = [item for item in gnd if item[0] == "segment"
                    and field(item, "layer") == [pads[key]["layer"]]]
        sx, sy = pads[key]["size_mm"]

        def lands_inside(point):
            return abs(point[0]-at[0]) < sx/2 and abs(point[1]-at[1]) < sy/2

        witnesses = []
        for segment in segments:
            start, end = (xy(field(segment, key)) for key in ("start", "end"))
            for head, tail in ((start, end), (end, start)):
                if lands_inside(head):
                    witnesses.extend(
                        {"xy_mm": point, "via_uuid": uid, "track_mm": math.dist(head, tail),
                         "track_uuid": field(segment, "uuid")[0]}
                        for point, uid in vias if point == tail
                    )
        returns[key] = {"direct_pth": witnesses,
                        "nearest_pth": sorted((math.dist(at, p), p, uid) for p, uid in vias)[:2]}
    polygons = {side: [] for side in ("In1.Cu", "In4.Cu")}
    for zone in children(board, "zone"):
        if field(zone, "net") == ["GND"]:
            for polygon in children(zone, "filled_polygon"):
                side = field(polygon, "layer")[0]
                if side in polygons:
                    polygons[side].append([xy(point[1:]) for point in field(polygon, "pts")])
    assert all(polygons.values())
    return pads, values, opens, returns, vias, polygons, {
        key: verify[key] for key in ("layout_pairs", "selector_pairs", "open_joins",
                                     "open_nets", "drc_counts")
    }


def contains(point, polygon):
    x, y = point
    inside = False
    x0, y0 = polygon[-1]
    for x1, y1 in polygon:
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
        x0, y0 = x1, y1
    return inside


def shape_screen(path, width, polygons):
    misses = []
    total = 0
    for side, start, end in path:
        length = math.dist(start, end)
        count = math.ceil(length / .2)
        dx, dy = ((end[i] - start[i]) / length for i in range(2))
        for i in range(count + 1):
            t = i / count
            for offset in (-width / 2, 0, width / 2):
                at = (start[0] + t * length * dx - offset * dy,
                      start[1] + t * length * dy + offset * dx)
                total += 1
                if not any(contains(at, polygon) for polygon in polygons[side]):
                    misses.append([side, *map(lambda n: round(n, 4), at)])
    return {"samples": total, "outside_reference": len(misses), "outside_xy": misses}


def multiply(m, n):
    a, b, c, d = m
    e, f, g, h = n
    return a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h


def line(freq, stack, length, side):
    z0, er, attenuation = stack
    # Nominal outer geometry mirrored; dB/mm is a scenario, not an extracted stack loss.
    loss = attenuation * math.sqrt(freq / 2.45) * (1 if side == "In4.Cu" else .85)
    gamma_l = length * (loss * math.log(10)/20 + 2j*math.pi*freq*math.sqrt(er)/C)
    a, b = cmath.cosh(gamma_l), cmath.sinh(gamma_l)
    return a, b*z0, b/z0, a


def matrix(freq, stack, path, selector_index, lengths, transition, zerr=0):
    l, cap, launch = transition
    w = 2j * math.pi * freq
    shunt = lambda p: (1, 0, w * p / 1000, 1)
    series = lambda z: (1, z, 0, 1)
    pth = multiply(multiply(shunt(cap/2), series(w*l)), shunt(cap/2))
    match = multiply(multiply(shunt(.08), series(.10 + w*.20)), shunt(.08))
    m = shunt(launch)
    for i, (side, _, _) in enumerate(path):
        m = multiply(m, line(freq, (stack[0]+zerr, *stack[1:]), lengths[i], side))
        if i == selector_index:
            m = multiply(m, match)
        if i+1 < len(path) and side != path[i+1][0]:
            m = multiply(m, pth)
    return multiply(m, shunt(launch))


def metrics(m, load=50, source=50):
    a, b, c, d = m
    numerator, denominator = a*load+b, c*load+d
    reflection = (numerator-source.conjugate()*denominator)/(numerator+source*denominator)
    gain = 4*source.real*load.real / abs(numerator+source*denominator)**2
    return -20*math.log10(max(abs(reflection), 1e-15)), -10*math.log10(gain)


def band(matrices, load=50, source=50):
    values = [metrics(m, load, source) for m in matrices]
    return {"RL_min_dB": min(r for r, _ in values),
            "RL_max_dB": max(r for r, _ in values),
            "IL_min_dB": min(i for _, i in values),
            "IL_max_dB": max(i for _, i in values)}


def boundary(test, hi, step):
    """First failed grid point, refined within its preceding grid interval."""
    if not test(0):
        return {"last_pass": None, "scan_ceiling": hi}
    lo = 0
    for i in range(1, round(hi/step)+1):
        right = i * step
        if not test(right):
            left = lo
            for _ in range(16):
                mid = (left+right)/2
                if test(mid):
                    left = mid
                else:
                    right = mid
            return {"last_pass": left, "first_fail": right, "scan_ceiling": hi}
        lo = right
    return {"last_pass": lo, "scan_ceiling": hi}


def model(stack, path, index):
    chords = [math.dist(a, b) for _, a, b in path]

    def sweep(scale=1, transition=NOMINAL, zerr=0, extra_leg=None, extra_mm=0):
        lengths = [scale*length + (extra_mm if i == extra_leg else 0)
                   for i, length in enumerate(chords)]
        return [matrix(f, stack, path, index, lengths, transition, zerr) for f in FREQ]

    def passes(matrices, load):
        return all(metrics(m, load)[0] >= 10 for m in matrices)

    loads = (50, 35-20j, 35+20j, 75-20j, 75+20j)
    envelopes = {}
    for load in loads:
        # Scan from the geometric lower bound, retaining the first passing interval.
        stretch = boundary(lambda delta: passes(sweep(1+delta), load), 4, .025)
        envelopes[str(load)] = {
            "added_scale": stretch,
            "max_segment_mm": None if stretch["last_pass"] is None else [
                (1+stretch["last_pass"])*math.dist(a, b) for _, a, b in path
            ],
            "single_leg_added_mm": [
                boundary(lambda extra: passes(sweep(extra_leg=i, extra_mm=extra), load), 70, .25)
                for i in range(len(path))
            ],
            "pth_nH_at_nominal_pF": boundary(
                lambda l: passes(sweep(transition=(l, *NOMINAL[1:])), load), 5, .05),
            "pth_pF_at_nominal_nH": boundary(
                lambda cap: passes(sweep(transition=(NOMINAL[0], cap, NOMINAL[2])), load), 2, .02),
        }
    variations = []
    for scale, l, cap, end, zerr in itertools.product(
            (1, 1.25, 1.5), (.25, .65, 1.25), (.08, .20, .40), (.04, .12, .25), (-5, 0, 5)):
        scores = band(sweep(scale, (l, cap, end), zerr))
        variations.append({"scale": scale, "loop_nH": l, "pth_pF": cap,
                           "launch_pF_each": end, "line_delta_ohms": zerr, **scores})
    nominal = sweep()
    return {"nominal_band": band(nominal), "nominal_curve": [
        {"GHz": f, "RL_dB": rl, "IL_dB": il}
        for f, m in zip(FREQ, nominal) for rl, il in [metrics(m)]],
        "limits": envelopes, "sensitivity_50ohm": variations}, nominal


def validate_math():
    ideal = (50, 3.4, 0)
    for freq in FREQ:
        m = line(freq, ideal, 37, "In4.Cu")
        assert abs(metrics(m)[1]) < 1e-12
        assert abs(metrics(m, 25)[0] - 20*math.log10(3)) < 1e-12
        m = (1, 1j*50, 0, 1)
        rl, il = metrics(m)
        assert abs(10**(-rl/10) + 10**(-il/10) - 1) < 1e-12


def main():
    validate_math()
    board, manifest = load_board()
    pads, values, opens, returns, vias, polygons, baseline = geometry(board, manifest)
    a, r1, r2, j = (pads[k]["xy_mm"] for k in ("U25.2", "R2001.1", "R2001.2", "J2001.1"))
    legacy = (32.5, 34.0)
    ufl = (54.65, 15.025)
    rear, front = "In4.Cu", "In1.Cu"
    cases = {
        "attuale": ([(rear, a, legacy), (front, legacy, r1), (front, r2, j)], 1, legacy),
        "modulo": ([(rear, a, (68.0, 16.4)), (rear, (68.0, 17.42), ufl),
                    (front, ufl, j)], 0, ufl),
        "connettore": ([(rear, a, ufl), (front, ufl, (54.8, 19.65)),
                        (front, (53.78, 19.65), j)], 1, ufl),
    }
    impedance = read("wifi-selector-impedance-model.json")
    archive_dir = ROOT / Path(manifest["board"]).parent
    rules = {
        file.name: digest(file)
        for file in sorted(archive_dir.glob("*.kicad_*")) if file.suffix != ".kicad_pcb"
    }
    historical = {}
    for family in ("3313", "7628"):
        archive = read(f"wifi-external-path-{family}.json")
        historical[family] = {key: archive[key] for key in
                              ("source_sha256", "transition_options", "reached_transitions")}
    result = {"project_rule_hashes": rules, "historical_route_search": historical,
              "manifest_sha256": MANIFEST_SHA, "pcb_sha256": manifest["sha256"],
              "parent_pcb_sha256": manifest["parent_sha256"], "baseline_archived": baseline,
              "pad": pads, "footprint_values": values, "open_rf_pairs": opens,
              "returns": returns, "frequency_GHz": FREQ, "nominal_L_nH_C_pF_launch_pF": NOMINAL,
              "stacks": {}}
    for name, data in impedance["stacks"].items():
        width = data["stack_specific_width_mm"]
        er = data["solutions"][-1]["effective_er"]
        stack = (data["stack_specific_fine_mesh_ohms"], er,
                 .012 if name.endswith("3313") else .009)
        output = {"width_mm": width, "effective_er_proxy": er, "z0_ohm": stack[0],
                  "loss_rear_dB_mm_at_2p45": stack[2], "cases": {}, "loads": []}
        matrices = {}
        for case, (path, idx, via) in cases.items():
            entry, matrices[case] = model(stack, path, idx)
            entry.update(path_reference_and_endpoints=path, selector_after_segment=idx,
                         chord_lengths_mm=[math.dist(a, b) for _, a, b in path],
                         transition_xy_mm=via,
                         reference_screen=shape_screen(path, width, polygons),
                         nearest_existing_gnd_pth=sorted(
                             (math.dist(via, p), p, uid) for p, uid in vias)[:4])
            output["cases"][case] = entry
        for source, resistance, reactance in itertools.product(
                (50, 35+15j, 65-15j), range(20, 101, 5), range(-60, 61, 5)):
            load = complex(resistance, reactance)
            scores = {case: band(m, load, source) for case, m in matrices.items()}
            ranking = sorted(scores, key=lambda case: (
                scores[case]["RL_min_dB"] < 10, scores[case]["IL_max_dB"]))
            output["loads"].append({"source_ohm": [source.real, source.imag],
                                    "load_ohm": [resistance, reactance],
                                    "preferred": ranking[0],
                                    "passes_10_dB": scores[ranking[0]]["RL_min_dB"] >= 10,
                                    "scores": scores})
        result["stacks"][name] = output
    print(json.dumps(result, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    main()
