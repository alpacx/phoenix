#!/usr/bin/env python3
"""Read saved KiCad 10 copper and intersect it with LCD_RESET_N cross-sections."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re

NET = "LCD_RESET_N"
REF = {"F.Cu": "In1.Cu", "In2.Cu": "In1.Cu", "In3.Cu": "In4.Cu"}
HASHES = {
    "eth-cfg-ext": "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0",
    "batch10": "1fe6896052b0771863760eadd5e8562b5b30747fc8ce7b2e832145d4bc7fabf4",
    "batch9": "98349181ef9526c58e81d855c31c91de07206d53e1698a1434c8754d805f4745",
}
EPS = 1e-10
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+')
LOT = Path("hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel")


def parse(source):
    stack = []
    for hit in TOKEN.finditer(source):
        token = hit[0]
        if token == "(":
            stack.append([])
        elif token == ")":
            node = stack.pop()
            if not stack:
                return node
            stack[-1].append(node)
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else token)
    raise ValueError("Incomplete KiCad board")


def children(node, key):
    return [child for child in node if isinstance(child, list) and child[0] == key]


def item(node, key, default=None):
    result = children(node, key)
    return result[0][1:] if result else default


def point(node, key):
    return tuple(map(float, item(node, key)[:2]))


def load(root, run):
    data = (root / LOT / "runs" / run / "phy-joint.kicad_pcb").read_bytes()
    assert hashlib.sha256(data).hexdigest() == HASHES[run], run
    board = parse(data.decode())
    assert item(board, "version") == ["20260206"]
    assert [row[1] for row in item(board, "layers") if row[1].endswith(".Cu")] == [
        "F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
    net_items = [obj for obj in board if isinstance(obj, list)
                 and obj[0] in ("segment", "via", "arc") and item(obj, "net") == [NET]]
    assert all(obj[0] != "arc" for obj in net_items)
    planes = defaultdict(list)
    for zone in children(board, "zone"):
        if item(zone, "net") == ["GND"]:
            for polygon in children(zone, "filled_polygon"):
                layer, = item(polygon, "layer")
                if layer in REF.values():
                    pts = [tuple(map(float, row[1:])) for row in item(polygon, "pts")]
                    planes[layer].append(list(zip(pts, pts[1:] + pts[:1])))
    assert set(planes) == set(REF.values())
    pads = {}
    for fp in children(board, "footprint"):
        reference = next(prop[2] for prop in children(fp, "property") if prop[1] == "Reference")
        x, y = point(fp, "at")
        angle = math.radians(float((item(fp, "at") + ["0"])[2]))
        for pad in children(fp, "pad"):
            if item(pad, "net") != [NET]:
                continue
            px, py = point(pad, "at")
            xy = (round(x + math.cos(angle)*px + math.sin(angle)*py, 6),
                  round(y - math.sin(angle)*px + math.cos(angle)*py, 6))
            pads[reference + "." + pad[1]] = {
                "xy": xy, "shape": pad[3], "size": point(pad, "size"), "layer": item(pad, "layers")[0]}
    return net_items, planes, pads


def cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def vec(a, b):
    return b[0]-a[0], b[1]-a[1]


def at(a, delta, t):
    return a[0]+delta[0]*t, a[1]+delta[1]*t


def polygon_gaps(a, b, groups):
    """Split at contour crossings, test parity within each fractured polygon."""
    d = vec(a, b)
    limits = {0., 1.}
    bounds = [(min(x, y)-EPS, max(x, y)+EPS) for x, y in zip(a, b)]
    norm2 = d[0]**2+d[1]**2
    for polygon in groups:
        for p, q in polygon:
            if any(max(x, y) < lo or min(x, y) > hi for (lo, hi), x, y in zip(bounds, p, q)):
                continue
            e = vec(p, q)
            v = vec(a, p)
            denom = cross(d, e)
            if abs(denom) > EPS:
                t, u = cross(v, e)/denom, cross(v, d)/denom
                if EPS < t < 1-EPS and -EPS <= u <= 1+EPS:
                    limits.add(t)
            elif abs(cross(v, d)) <= EPS:
                for r in (p, q):
                    t = sum(k*i for k, i in zip(vec(a, r), d))/norm2
                    if EPS < t < 1-EPS:
                        limits.add(t)
    limits = sorted(limits)
    gaps = []
    for t, u in zip(limits, limits[1:]):
        if u-t > EPS and not any(contains(at(a, d, (t+u)/2), poly) for poly in groups):
            if gaps and t - gaps[-1][1] < EPS:
                gaps[-1][1] = u
            else:
                gaps.append([t, u])
    return gaps


def contains(point, edges):
    x, y = point
    inside = False
    for (px, py), (qx, qy) in edges:
        if (py > y) != (qy > y) and x < px+(qx-px)*(y-py)/(qy-py):
            inside = not inside
    return inside


def measure(a, b, gaps):
    return math.dist(a, b)*sum(v-u for u, v in gaps)


def intersection(a, b):
    return [(max(u, s), min(v, t)) for u, v in a for s, t in b if min(v, t) > max(u, s)]


def via_disc(a, b, c, radius):
    d, w = vec(a, b), vec(a, c)
    length = math.dist(a, b)
    t = sum(i*j for i, j in zip(d, w))/length**2
    offset = abs(cross(d, w))/length
    if offset >= radius:
        return []
    dt = math.sqrt(radius**2-offset**2)/length
    return intersection([(t-dt, t+dt)], [(0., 1.)])


def segment_record(a, b, layer, width, planes, vias):
    d = vec(a, b)
    length = math.dist(a, b)
    shift = (-d[1]/length*width/2, d[0]/length*width/2)
    ref = REF[layer]
    gaps = [polygon_gaps(a, b, fill[ref]) for fill in planes]
    antipads = [part for xy, diameter in vias for part in via_disc(a, b, xy, diameter/2 + .2)]
    assert sum(v-u for u, v in antipads) <= 1+EPS
    both_old = intersection(gaps[0], gaps[2])
    transition = intersection(gaps[0], antipads)
    transition_old = intersection(both_old, antipads)
    edges = [polygon_gaps(at(a, shift, sign), at(b, shift, sign), planes[0][ref]) for sign in (-1, 1)]
    return dict(
        length=length, gap=measure(a, b, gaps[0]), batch10=measure(a, b, gaps[1]),
        batch9=measure(a, b, gaps[2]), parent_only=measure(a, b, gaps[0])-measure(a, b, intersection(*gaps[:2])),
        batch10_only=measure(a, b, gaps[1])-measure(a, b, intersection(*gaps[:2])),
        transition=measure(a, b, transition), transition_old=measure(a, b, transition_old),
        preexisting_outside_transition=measure(a, b, both_old)-measure(a, b, transition_old),
        edge_minus=measure(a, b, edges[0]), edge_plus=measure(a, b, edges[1]),
        intervals=[(u, v) for u, v in gaps[0]], before_intervals=gaps[2],
        batch10_intervals=gaps[1], flank_intervals=edges,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    base = args.repo / LOT
    current, planes, pads = load(args.repo, "eth-cfg-ext")
    batch10, planes10, pads10 = load(args.repo, "batch10")
    batch9, planes9, _ = load(args.repo, "batch9")
    assert current == batch10 and pads == pads10
    assert {obj[0] for obj in current} == {"segment", "via"}
    historical = json.loads((base / "layout-batch10.json").read_text())["closed_joins"][0]
    assert historical["net"] == NET
    order = [(layer, tuple(a), tuple(b)) for layer, a, b in historical["segments"]]
    groups = defaultdict(list)
    vias = []
    records = {tag: [obj for obj in current if obj[0] == tag] for tag in ("segment", "via")}
    previous_ids = {item(obj, "uuid")[0] for obj in batch9}
    for obj in records["via"]:
        xy, diameter, drill = point(obj, "at"), float(item(obj, "size")[0]), float(item(obj, "drill")[0])
        vias.append((xy, diameter))
        print("via", xy, diameter, drill, item(obj, "layers"))
    assert set(xy for xy, _ in vias) == {tuple(xy) for xy in historical["vias"]}
    print("pads", json.dumps(pads))
    totals = defaultdict(Counter)
    details = {}
    for obj in records["segment"]:
        a, b = point(obj, "start"), point(obj, "end")
        layer, = item(obj, "layer")
        width = float(item(obj, "width")[0])
        assert width == .2
        key = (layer, min(a, b), max(a, b))
        groups[key].append(item(obj, "uuid")[0])
    # Four planned segments differ by one source-coordinate unit (1 nm).
    saved_order = []
    deviations = []
    for layer, a, b in order:
        match = [(u, v) for lay, p, q in groups if lay == layer
                 for u, v in ((p, q), (q, p))
                 if max(math.dist(a, u), math.dist(b, v)) <= 1.01e-6]
        assert len(match) == 1, (layer, a, b, match)
        u, v = match[0]
        if (u, v) != (a, b):
            deviations.append((layer, a, b, u, v))
        saved_order.append((layer, u, v))
    order = saved_order
    print("plan vs board coordinate deviations", deviations)
    for prev, nxt in zip(order, order[1:]):
        assert prev[2] == nxt[1]
        if prev[0] != nxt[0]:
            assert prev[2] in {xy for xy, _ in vias}
    launch = order[0][1]
    launch_offset = math.dist(launch, pads["U1.N2"]["xy"])
    overlap = pads["U1.N2"]["size"][0]/2 + .1 - launch_offset
    assert overlap > 0
    assert not polygon_gaps(pads["U1.N2"]["xy"], launch, planes["In1.Cu"])
    print("launch", launch, f"pad_center_offset_mm={launch_offset:.6f}", f"circle_overlap_mm={overlap:.6f}")
    extra = set(groups) - {(layer, min(a, b), max(a, b)) for layer, a, b in order}
    ordered = [("raccordo", item) for item in order]
    ordered += [("resto", item) for item in sorted(extra)]
    assert len({(layer, min(a, b), max(a, b)) for layer, a, b in order}) == len(order)
    for group, (layer, a, b) in ordered:
        ids = groups[layer, min(a, b), max(a, b)]
        data = segment_record(a,b,layer,.2,(planes,planes10,planes9),vias)
        totals[group, layer].update({k: v for k, v in data.items() if isinstance(v,float)})
        totals[group, layer].update(dict(unique=1, raw=len(ids), already_batch9=sum(uid in previous_ids for uid in ids)))
        details[group, layer, a, b] = data
    for (group, layer), counts in sorted(totals.items()):
        print(group, layer, " ".join(f"{key}={value:.6f}" for key, value in counts.items()))
    print("duplicate endpoints", [(k, v) for k,v in groups.items() if len(v)>1])
    print("ordered gaps by segment")
    distance = 0.
    for (group, layer, a, b), row in details.items():
        d = vec(a, b)
        started = distance if group == "raccordo" else None
        if row["intervals"]:
            for u, v in row["intervals"]:
                values = [tuple(round(x, 6) for x in at(a, d, t)) for t in (u,v)]
                stations = [round(started+t*row["length"], 6) for t in (u,v)] if started is not None else []
                print(group, layer, values, stations, f"{(v-u)*row['length']:.6f}",
                      "prev_overlap_mm", f"{measure(a,b,intersection([(u,v)],row['before_intervals'])):.6f}")
        if started is not None:
            distance += row["length"]
    print("historical ordered length", distance)
    print("flank voids not under centerline, on In3")
    for (group, layer, a, b), row in details.items():
        if layer != "In3.Cu":
            continue
        d = vec(a,b)
        length = math.dist(a,b)
        shift = (-d[1]/length*.1, d[0]/length*.1)
        for sign, intervals in zip((-1,1), row["flank_intervals"]):
            if intervals and not row["intervals"]:
                for u,v in intervals:
                    start, end = [at(at(a,shift,sign),d,t) for t in (u,v)]
                    prior = measure(start,end,polygon_gaps(start,end,planes9[REF[layer]]))
                    print("flank", sign, [tuple(round(x,6) for x in xy) for xy in (start,end)],
                          f"{(v-u)*length:.6f}", f"batch9_overlap_mm={prior:.6f}")
    tip = order[-1][2]
    graph = defaultdict(list)
    contacts = []
    for layer, a, b in extra:
        assert layer == "F.Cu"
        d = vec(a,b)
        length = math.hypot(*d)
        t = sum(k*i for k,i in zip(vec(a,tip),d))/length**2
        if 0 < t < 1:
            xy = at(a,d,t)
            separation = math.dist(tip,xy)
            if separation < .2:
                xy = tuple(round(v,6) for v in xy)
                contacts.append((xy,separation))
                print("trunk splice", xy, "tip", tip, f"separation_mm={separation:.6f}",
                      f"copper_overlap_mm={.2-separation:.6f}")
                nodes = [a,xy,b]
            else:
                nodes = [a,b]
        else:
            nodes = [a,b]
        for x,y in zip(nodes,nodes[1:]):
            graph[x].append(y)
            graph[y].append(x)
    (splice, separation), = contacts
    assert not polygon_gaps(tip, splice, planes["In1.Cu"])
    for ref in ("R1814.1", "U21.5"):
        target = pads[ref]["xy"]
        queue = [(splice, 0.)]
        seen = {splice}
        while queue:
            node, length = queue.pop()
            if node == target:
                print("path U1.N2 ->", ref, f"sum_track_axes_mm={distance+length:.6f}", f"preexisting_mm={length:.6f}")
                break
            for other in graph[node]:
                if other not in seen:
                    seen.add(other)
                    queue.append((other, length + math.dist(node,other)))
        else:
            raise ValueError(f"No pad path to {ref}")
    print("terminal plane points", {ref: any(contains(pad["xy"], poly) for poly in planes["In1.Cu"])
                                   for ref,pad in pads.items()})


if __name__ == "__main__":
    main()
