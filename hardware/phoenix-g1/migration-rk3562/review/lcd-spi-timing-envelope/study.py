"""Generate the LCD SPI geometry and timing envelope using Python's standard library."""
from collections import defaultdict
from hashlib import sha256
from heapq import heappop, heappush
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import math
import re
import shutil

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
CHECKPOINT = PROJECT / "experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json"
MANIFEST_HASH = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
CHANNELS = {
    "MOSI": ("U1.T3", "U21.2", "R1811.1", "U21.18", "DS1.3"),
    "SCLK": ("U1.N3", "U21.3", "R1812.1", "U21.17", "DS1.4"),
    "CS": ("U1.M3", "U21.6", "R1815.1", "U21.14", "DS1.7"),
}
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]


def parse_sexp(data):
    stack = [[]]
    for match in re.finditer(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', data):
        token = match[0]
        if token == "(":
            stack.append([])
        elif token == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    return stack[0][0]


def children(node, key):
    return [child for child in node if isinstance(child, list) and child[0] == key]


def field(node, key, default=()):
    return next(iter(children(node, key)), [key, *default])[1:]


def xy(node, key):
    return tuple(map(float, field(node, key)[:2]))


def net(node, names):
    return names.get(field(node, "net")[0], field(node, "net")[0])


def point(x, y, layer):
    return round(x, 6), round(y, 6), layer


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_board():
    assert digest(CHECKPOINT) == MANIFEST_HASH
    manifest = json.loads(CHECKPOINT.read_text())
    source = CHECKPOINT.parent / manifest["board"]
    with TemporaryDirectory(prefix="phoenix-lcd-") as directory:
        copy = Path(directory) / source.name
        shutil.copyfile(source, copy)
        assert digest(copy) == manifest["sha256"]
        board = parse_sexp(copy.read_text())
    assert digest(source) == manifest["sha256"]
    return board, manifest


def footprints(board, names):
    pads = {}
    datums = {}
    for footprint in children(board, "footprint"):
        props = {key: value for _, key, value, *_ in children(footprint, "property")}
        ref = props["Reference"]
        x, y = xy(footprint, "at")
        datums[ref] = (x, y)
        at = field(footprint, "at")
        angle = math.radians(float(at[2]) if len(at) > 2 else 0)
        c, s = math.cos(angle), math.sin(angle)
        for pad in children(footprint, "pad"):
            if not field(pad, "net"):
                continue
            u, v = xy(pad, "at")
            layer = field(pad, "layers")[0]
            size = tuple(map(float, field(pad, "size")))
            pad_at = field(pad, "at")
            pad_angle = float(pad_at[2]) if len(pad_at) > 2 else 0
            if pad_angle % 180 == 90:
                size = size[::-1]
            rr = field(pad, "roundrect_rratio", [0.5])[0]
            pads[f"{ref}.{pad[1]}"] = (
                net(pad, names), point(x + c*u + s*v, y - s*u + c*v, layer),
                size, pad[3], float(rr)
            )
    return pads, datums


def graph(board, name, names, pads, heights):
    edges = defaultdict(list)

    def edge(a, b, layer, length, width):
        edges[a].append((b, layer, length, width))
        edges[b].append((a, layer, length, width))

    segments = [seg for seg in children(board, "segment") if net(seg, names) == name]
    vias = [via for via in children(board, "via") if net(via, names) == name]
    nodes = {p for n, p, *_ in pads.values() if n == name}
    assert not any(net(arc, names) == name for arc in children(board, "arc"))
    for seg in segments:
        layer, = field(seg, "layer")
        nodes.update(point(*xy(seg, key), layer) for key in ("start", "end"))
    for via in vias:
        assert field(via, "layers") == ["F.Cu", "B.Cu"]
        columns = [point(*xy(via, "at"), layer) for layer in LAYERS]
        nodes.update(columns)
        size, = map(float, field(via, "size"))
        for i, (a, b) in enumerate(zip(columns, columns[1:])):
            edge(a, b, "PTH", heights[i+1] - heights[i], size)
    # Split tracks at exact copper centreline junctions, including vias and pads.
    for seg in segments:
        layer, = field(seg, "layer")
        a, b = [point(*xy(seg, key), layer) for key in ("start", "end")]
        length = math.dist(a[:2], b[:2])
        if length == 0:
            continue
        junctions = sorted(
            (math.dist(a[:2], p[:2]), p) for p in nodes if p[2] == layer
            and abs(math.dist(a[:2], p[:2]) + math.dist(b[:2], p[:2]) - length) < 1e-10
        )
        for (u, start), (v, end) in zip(junctions, junctions[1:]):
            edge(start, end, layer, v-u, float(field(seg, "width")[0]))
    # Some stubs enter pads or via lands away from their centre.
    # Measure the centre-to-contact proxy separately from drawn track length.
    ends = [node for node, links in edges.items() if len(links) == 1 and links[0][1] != "PTH"]
    for i, end in enumerate(ends):
        trace_radius = edges[end][0][3]/2
        for other in ends[i+1:]:
            distance = math.dist(end[:2], other[:2])
            if end[2] == other[2] and distance <= trace_radius + edges[other][0][3]/2:
                edge(end, other, "contact", distance, trace_radius*2)
        x, y, layer = end
        for pad_net, center, (w, h), shape, ratio in pads.values():
            if pad_net != name or center[2] != layer or center == end:
                continue
            if shape not in ("circle", "oval", "roundrect"):
                continue
            dx, dy = abs(x-center[0]), abs(y-center[1])
            radius = min(w, h)*ratio
            clearance = math.hypot(max(0, dx-w/2+radius), max(0, dy-h/2+radius))
            if clearance <= radius + trace_radius:
                edge(end, center, "contact", math.hypot(dx, dy), w)
        for via in vias:
            vx, vy = xy(via, "at")
            center = point(vx, vy, layer)
            distance = math.dist(center[:2], end[:2])
            diameter = float(field(via, "size")[0])
            if 0 < distance <= diameter/2:
                edge(end, center, "contact", distance, diameter)
    return edges, vias


def path(graph, start, end):
    pending = [(0., start, [])]
    seen = set()
    while pending:
        distance, a, steps = heappop(pending)
        if a in seen:
            continue
        if a == end:
            return steps
        seen.add(a)
        for b, layer, length, width in graph[a]:
            if b not in seen:
                heappush(pending, (distance + length, b, steps + [(a, b, layer, length, width)]))
    return None


def ground_polygons(board, names):
    polygons = defaultdict(list)
    for zone in children(board, "zone"):
        if not field(zone, "net") or net(zone, names) != "GND":
            continue
        for fill in children(zone, "filled_polygon"):
            layer, = field(fill, "layer")
            coords = [tuple(map(float, item[1:])) for item in field(fill, "pts")]
            polygons[layer].append(list(zip(coords, coords[1:] + coords[:1])))
    assert set(polygons) == {"In1.Cu", "In4.Cu"}
    return polygons


def covered(polygons, layer, x, y):
    return any(sum((a[1] > y) != (b[1] > y) and
                   x < a[0] + (b[0]-a[0])*(y-a[1])/(b[1]-a[1])
                   for a, b in polygon) % 2 for polygon in polygons[layer])


def audit_reference(steps, polygons):
    refs = {"F.Cu": "In1.Cu", "In2.Cu": "In1.Cu", "In3.Cu": "In4.Cu"}
    coverage = defaultdict(lambda: {"samples": 0, "missing": 0, "outside_window": 0})
    for a, b, layer, length, _ in steps:
        if layer not in refs:
            continue
        n = math.ceil(length/0.1)
        stats = coverage[layer]
        for i in range(n):
            t = (i+0.5)/n
            x, y = (a[k]+t*(b[k]-a[k]) for k in (0, 1))
            if not (18 <= x <= 39 and 18 <= y <= 33):
                stats["outside_window"] += 1
                continue
            stats["samples"] += 1
            if not covered(polygons, refs[layer], x, y):
                stats["missing"] += 1
    return dict(coverage)


def flight(mm):
    # F.Cu effective permittivity sweep. Inner/PTH use laminate sweep.
    eps = {"F.Cu": (2.8, 3.8), "contact": (2.8, 3.8),
           "In2.Cu": (4.1, 4.6), "In3.Cu": (4.1, 4.6), "PTH": (4.1, 4.6)}
    return [sum(length*math.sqrt(eps[layer][corner])/299.792458
                for layer, length in mm.items()) for corner in (0, 1)]


def envelope(geometry, load_pf, driver_ohm, buffer_ohm, cs_cycles, bmax, extra_ns=0):
    # Named, editable sensitivities. C is external per output, including PCB/flex.
    # Absolute late RC allowance to 70/30%; early timing uses pure flight.
    k = -math.log(0.3)*1e-3
    arrivals = {}
    for channel, data in geometry.items():
        main, _, branch = data["routes"].values()
        lo, hi = main["flight_ns"]
        # Add the resistor stub only when it is off the path to U21.
        stub_ns = 0 if channel == "CS" else branch["flight_ns"][1]
        c_pf = 4 + 1000*(hi + stub_ns)/40
        arrivals[channel] = (lo, hi + k*driver_ohm*c_pf + bmax +
                             k*buffer_ohm*load_pf + extra_ns)
    d, kclk, cs = (arrivals[c] for c in ("MOSI", "SCLK", "CS"))
    losses = {
        "setup": max(0, d[1]-kclk[0]), "hold": max(0, kclk[1]-d[0]),
        "CS_setup": max(0, cs[1]-kclk[0]), "CS_hold": max(0, kclk[1]-cs[0]),
        "SCLK_pulse": kclk[1]-kclk[0], "CS_high": cs[1]-cs[0],
    }
    # Sitronix 4-wire write example. Use the same allocation for CS high time.
    required = {"setup": 10, "hold": 10, "CS_setup": 45, "CS_hold": 45,
                "SCLK_pulse": 15, "CS_high": 40}
    allocation = {key: cs_cycles if key.startswith("CS_") else 0.5 for key in losses}
    periods = {key: (required[key]+loss)/allocation[key] for key, loss in losses.items()}
    periods["receiver_cycle"] = 66
    limit = max(periods, key=periods.get)
    period = periods[limit]
    return {
        "output_external_pf": load_pf, "driver_ohm": driver_ohm, "buffer_ohm": buffer_ohm,
        "cs_intervals_in_periods": cs_cycles, "buffer_late_ns": bmax, "extra_late_ns": extra_ns,
        "arrival_ns": arrivals, "loss_ns": losses,
        "limit": limit, "maximum_mhz": 1000/period,
        "margin_at_maximum_ns": {key: allocation[key]*period - required[key] - loss
                                  for key, loss in losses.items()},
        "receiver_allowance_at_66ns_ns": {key: allocation[key]*66-loss for key, loss in losses.items()},
        "output_rc_30_70_ns": math.log(0.7/0.3)*buffer_ohm*load_pf*1e-3,
    }


def geometry():
    board, manifest = read_board()
    names = {n[1]: n[2] for n in children(board, "net") if len(n) == 3}
    pads, datums = footprints(board, names)
    stack = json.loads((PROJECT.parent / "review/stackup-3313-candidate.json").read_text())
    copper = stack["copper_layers_mm"]
    heights = [0.]
    for i, dielectric in enumerate(stack["dielectrics_top_to_bottom"]):
        heights.append(heights[-1] + dielectric["mm"] + (copper[i] + copper[i+1])/2)
    polygons = ground_polygons(board, names)
    ground_vias = [xy(v, "at") for v in children(board, "via")
                   if net(v, names) == "GND" and field(v, "layers") == ["F.Cu", "B.Cu"]]
    result = {}
    assert datums["U21"] == (25., 25.)
    assert not children(field(board, "setup"), "stackup")
    validated = {frozenset(pair) for pair in manifest["verified_pairs"]}
    assert len(validated) == 917
    for signal, (driver, receiver, resistor, output, panel) in CHANNELS.items():
        name, start, *_ = pads[driver]
        assert name == pads[receiver][0] == pads[resistor][0]
        assert frozenset((driver, resistor)) in validated
        assert frozenset((receiver, resistor)) in validated
        assert start[:2] == (37.5, {"MOSI": 21., "SCLK": 19.5, "CS": 19.}[signal])
        edges, vias = graph(board, name, names, pads, heights)
        # Negative control on the extracted graph. Removing only the first BGA
        # segment must break the route while leaving U21-to-bias connected.
        broken = {node: links.copy() for node, links in edges.items()}
        neighbor = broken[start][0][0]
        broken[start] = []
        broken[neighbor] = [link for link in broken[neighbor] if link[0] != start]
        assert path(broken, start, pads[receiver][1]) is None
        assert path(broken, pads[receiver][1], pads[resistor][1])
        routes = {}
        for a, b in ((driver, receiver), (driver, resistor), (receiver, resistor)):
            steps = path(edges, pads[a][1], pads[b][1])
            assert steps, (a, b)
            totals = defaultdict(float)
            for _, _, layer, length, _ in steps or ():
                totals[layer] += length
            routes[f"{a}–{b}"] = {"mm": dict(totals), "flight_ns": flight(totals),
                                      "reference": audit_reference(steps, polygons), "steps": steps}
        out_net, out_pos, *_ = pads[output]
        out_graph, _ = graph(board, out_net, names, pads, heights)
        result[signal] = {
            "net": name, "driver": pads[driver][1], "resistor": pads[resistor][1],
            "receiver": pads[receiver][1], "routes": routes,
            "bga_edge_removal_detected": True,
            "vias": [{"xy_mm": xy(v, "at"), "size_mm": float(field(v, "size")[0]),
                      "drill_mm": float(field(v, "drill")[0]),
                      "nearest_ground_pth_mm": min(math.dist(xy(v, "at"), g) for g in ground_vias)}
                     for v in vias],
            "output": {"pad": output, "xy": out_pos, "net": out_net,
                       "track_or_via_at_pad": bool(out_graph[out_pos]),
                       "track_or_via_on_net": any(out_graph.values()),
                       "panel_pad": panel, "panel_present": any(k.startswith(panel.rsplit(".", 1)[0]+".") for k in pads)},
        }
    return result, manifest


if __name__ == "__main__":
    result, manifest = geometry()
    for item in result.values():
        assert not item["output"]["panel_present"] and not item["output"]["track_or_via_on_net"]
    print(json.dumps({
        "manifest_sha256": MANIFEST_HASH, "board_sha256": manifest["sha256"],
        "nominal_3313_PTH_unused_to_B_mm": {"from_In2": 0.8137, "from_In3": 0.6897},
        "geometry": result,
        "flight_relative_to_clock_ns": {
            signal: [data["routes"][f"{driver}–{receiver}"]["flight_ns"][0] -
                     result["SCLK"]["routes"]["U1.N3–U21.3"]["flight_ns"][1],
                     data["routes"][f"{driver}–{receiver}"]["flight_ns"][1] -
                     result["SCLK"]["routes"]["U1.N3–U21.3"]["flight_ns"][0]]
            for signal, (driver, receiver, *_) in CHANNELS.items() if signal != "SCLK"
            for data in [result[signal]]
        },
        "scenarios": [envelope(result, load, rd, rb, cs, bmax, extra)
                      for load in (8, 30, 50)
                      for rd, rb, bmax, extra in ((25, 25, 5.1, 0), (100, 50, 5.6, 2))
                      for cs in (0.5, 1)],
    }, indent=2))
