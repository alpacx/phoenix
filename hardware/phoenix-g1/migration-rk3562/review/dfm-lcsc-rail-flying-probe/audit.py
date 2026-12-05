#!/usr/bin/env python3
"""Read-only bare-board copper fault and nominal probe-access audit (KiCad 10)."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import re
import sys

import pcbnew as k

LAYERS = (k.F_Cu, k.In1_Cu, k.In2_Cu, k.In3_Cu, k.In4_Cu, k.B_Cu)
SURFACES = {k.F_Cu: k.F_Mask, k.B_Cu: k.B_Mask}
RAILS = {
    "+5V_MAIN": ("TP3.1", "C1203.1", (45., 34.)),
    "+3V3_SYS": ("TP4.1", "C1304.1", (55.5, 38.5)),
    "+3V3_IO": ("TP6.1", "U25.22", (33.4, 37.4)),
}
HASHES = {
    "layout-eth-cfg-ext-lcsc.json": "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe",
    "phy-joint.kicad_pcb": "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255",
    "phy-joint.kicad_pro": "f6ad15a3ffbb7ae009f7c117a4440368acbe1d75942b96ad3e1708bc51ede4bc",
    "phy-joint.kicad_dru": "035c7c3516340ec49e3dc6d5763792287975c563258b1d0aee3e9d08cc8ed17a",
}
ERROR = k.FromMM(.001)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def uid(item):
    return item.m_Uuid.AsString()


def xy(point):
    return [k.ToMM(point.x), k.ToMM(point.y)]


def polygon(item, layer, margin=0, error=k.ERROR_INSIDE):
    shape = k.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, layer, margin, ERROR, error)
    return shape


def bore(item):
    shape = k.SHAPE_POLY_SET()
    item.GetEffectiveHoleShape().TransformToPolygon(shape, ERROR, k.ERROR_OUTSIDE)
    return shape


def nearby(shape, shapes):
    box = shape.BBox()
    return (other for bounds, other in shapes if box.Intersects(bounds))


def components(graph, removed=(), severed=()):
    group = {}
    removed = set(removed)
    severed = set(severed)
    for vertex in graph:
        if vertex in removed or vertex in group:
            continue
        queue = [vertex]
        group[vertex] = vertex
        for current in queue:
            for neighbor in graph[current]:
                if neighbor in group or neighbor in removed:
                    continue
                if current[0] == neighbor[0] and current[0] in severed:
                    continue
                group[neighbor] = vertex
                queue.append(neighbor)
    return group


def path_vertices(graph, start, end):
    """Union of vertices on simple paths, via the block-cut incidence tree."""
    discovered = {}
    low = {}
    edges = []
    blocks = []

    def visit(a, parent=None):
        discovered[a] = low[a] = len(discovered)
        for b in sorted(graph[a]):
            if b == parent:
                continue
            if b not in discovered:
                edges.append((a, b))
                visit(b, a)
                low[a] = min(low[a], low[b])
                if low[b] >= discovered[a]:
                    block = set()
                    while True:
                        edge = edges.pop()
                        block.update(edge)
                        if edge == (a, b):
                            break
                    blocks.append(block)
            elif discovered[b] < discovered[a]:
                low[a] = min(low[a], discovered[b])
                edges.append((a, b))

    visit(start)
    if end not in discovered:
        return set()
    tree = defaultdict(set)
    for i, block in enumerate(blocks):
        for vertex in block:
            tree[i].add(vertex)
            tree[vertex].add(i)
    queue = [start]
    previous = {start: None}
    for current in queue:
        if current == end:
            break
        for neighbor in tree[current]:
            if neighbor not in previous:
                previous[neighbor] = current
                queue.append(neighbor)
    union = {start, end}
    current = end
    while current != start:
        if isinstance(current, int):
            union.update(blocks[current])
        current = previous[current]
    return union


def best_disk(shape, preferred):
    """Sample then refine a feasible inscribed disk, returning a lower bound."""
    rings = []
    for i in range(shape.OutlineCount()):
        rings.append(shape.COutline(i))
        rings.extend(shape.CHole(i, j) for j in range(shape.HoleCount(i)))
    edges = [k.SEG(ring.CPoint(i), ring.CPoint((i + 1) % ring.PointCount()))
             for ring in rings for i in range(ring.PointCount())]
    box = shape.BBox()
    best = (0, 0, 0)

    def try_point(x, y):
        nonlocal best
        p = k.VECTOR2I(x, y)
        if shape.Contains(p):
            radius = min(edge.Distance(p) for edge in edges)
            if radius > best[0]:
                best = (radius, x, y)

    try_point(preferred.x, preferred.y)
    step = k.FromMM(.04)
    for x in range(box.GetLeft() + step // 2, box.GetRight(), step):
        for y in range(box.GetTop() + step // 2, box.GetBottom(), step):
            try_point(x, y)
    for step in (10000, 2500, 625):
        _, x, y = best
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                try_point(x + dx * step, y + dy * step)
    radius, x, y = best
    return xy(k.VECTOR2I(x, y)), k.ToMM(2 * max(0, radius - ERROR))


def contact_for(vertex, copper, item, masks, outline, label):
    layer = vertex[1]
    openings = k.SHAPE_POLY_SET()
    for opening in nearby(copper, masks[SURFACES[layer]]):
        openings.BooleanAdd(opening)
    exposed = k.SHAPE_POLY_SET(copper)
    exposed.BooleanIntersection(openings)
    exposed.BooleanIntersection(outline)
    if not exposed.OutlineCount():
        return None
    center, diameter = best_disk(exposed, item.GetPosition())
    if not diameter:
        return None
    return {"uuid": vertex[0], "layer": k.LayerName(layer), "pad": label,
            "xy_mm": center, "diameter_mm": diameter}


def native_groups(board, items):
    conn = board.GetConnectivity()
    pending = set(items)
    groups = set()
    while pending:
        first = min(pending)
        members = {uid(item) for item in conn.GetConnectedItems(items[first])}
        members = (members | {first}) & items.keys()
        pending -= members
        groups.add(frozenset(members))
    return groups


def partition(mapping, vertices):
    members = defaultdict(set)
    for vertex in vertices:
        if vertex in mapping:
            members[mapping[vertex]].add(vertex[0])
    return set(map(frozenset, members.values()))


def minimum_contacts(requirements, mandatory, contacts):
    """Exact minimum hitting set on the two sides of each testable cut."""
    sets = {frozenset(row) for row in requirements if not mandatory.intersection(row)}
    reduced = tuple(sorted((s for s in sets if not any(t < s for t in sets)),
                           key=lambda s: (len(s), sorted(s))))

    @lru_cache(None)
    def solve(rows):
        if not rows:
            return ()
        if not rows[0]:
            raise ValueError("Empty cut side")
        return min((tuple(sorted((v,) + solve(tuple(r for r in rows if v not in r))))
                    for v in sorted(rows[0])), key=lambda solution: (len(solution),
                        -sum(contacts[v]["diameter_mm"] for v in solution), solution))

    return solve(reduced)


def audit_rail(board, rail, spec, pads, tracks, masks, holes, outline):
    source, target, source_xy = spec
    by_id = {uid(p): p for p in pads.values() if p.GetNetname() == rail}
    by_id.update({uid(t): t for t in tracks if t.GetNetname() == rail})
    labels = {uid(p): name for name, p in pads.items() if p.GetNetname() == rail}
    assert all(pads[name].GetNetname() == rail for name in (source, target))
    assert xy(pads[source].GetPosition()) == list(source_xy)
    endpoints = [uid(pads[name]) for name in (source, target)]

    shapes = {}
    graph = {}
    vertices_by_item = defaultdict(list)
    for object_id, item in sorted(by_id.items()):
        for layer in LAYERS:
            if not item.IsOnLayer(layer):
                continue
            if (isinstance(item, (k.PAD, k.PCB_VIA)) and not item.FlashLayer(layer)):
                continue
            poly = polygon(item, layer)
            for hole in nearby(poly, holes):
                poly.BooleanSubtract(hole)
            for index in range(poly.OutlineCount()):
                piece = k.SHAPE_POLY_SET()
                piece.AddOutline(poly.COutline(index))
                for hole in range(poly.HoleCount(index)):
                    piece.AddHole(poly.CHole(index, hole))
                vertex = (object_id, layer, index)
                shapes[vertex] = piece
                graph[vertex] = set()
                vertices_by_item[object_id].append(vertex)
        assert vertices_by_item[object_id], (rail, object_id)

    def link(a, b):
        graph[a].add(b)
        graph[b].add(a)

    for object_id, vertices in vertices_by_item.items():
        item = by_id[object_id]
        if isinstance(item, k.PCB_VIA) or (isinstance(item, k.PAD) and item.GetAttribute() == k.PAD_ATTRIB_PTH):
            for a, b in combinations(vertices, 2):
                link(a, b)
    for layer in LAYERS:
        same_layer = [(v, p, p.BBox()) for v, p in shapes.items() if v[1] == layer]
        for (a, pa, ba), (b, pb, bb) in combinations(same_layer, 2):
            if ba.Intersects(bb):
                overlap = k.SHAPE_POLY_SET(pa)
                overlap.BooleanIntersection(pb)
                if overlap.Area() > 0:
                    link(a, b)

    base = components(graph)
    native = native_groups(board, by_id)
    pad_vertices = [v for v in graph if v[0] in labels]

    def native_pads(groups):
        return {frozenset(group & labels.keys()) for group in groups if group & labels.keys()}

    assert partition(base, pad_vertices) == native_pads(native), (rail, "baseline pad mismatch")
    ends = [vertices_by_item[object_id][0] for object_id in endpoints]
    end_groups = {base[v] for v in ends}
    branch = {vertex[0] for vertex in path_vertices(graph, *ends)}
    contacts = {v: c for v, shape in shapes.items() if v[1] in SURFACES
                if (c := contact_for(v, shape, by_id[v[0]], masks, outline, labels.get(v[0])))}
    assert all(any(v[0] == u for v in contacts) for u in endpoints)
    original = [max((v for v in contacts if v[0] == u),
                    key=lambda v: contacts[v]["diameter_mm"]) for u in endpoints]

    faults = []
    requirements = []
    achievable = []
    anchored_requirements = []
    anchored_faults = {}
    checked_categories = set()
    anchor_by_group = {}
    for vertex in reversed(original):
        anchor_by_group[base[vertex]] = vertex
    for object_id, item in sorted(by_id.items()):
        if object_id in labels:
            continue
        vertices = vertices_by_item[object_id]
        parent_group = base[vertices[0]]
        assert all(base[v] == parent_group for v in vertices), (rail, object_id)
        after = components(graph, removed=vertices)
        via = isinstance(item, k.PCB_VIA)
        assert not isinstance(item, k.PCB_ARC), object_id
        barrel = components(graph, severed=(object_id,)) if via else None
        sides = defaultdict(list)
        for v in sorted(contacts):
            if v in after and base[v] == parent_group:
                sides[after[v]].append(v)
        anchor = anchor_by_group.get(parent_group)
        if anchor is not None:
            alternatives = {v for group, members in sides.items() if group != after[anchor]
                            for v in members}
            if alternatives:
                anchored_requirements.append(alternatives)
                anchored_faults[object_id] = (anchor, alternatives)
        survivors = {after[v] for v in graph if v in after and base[v] == parent_group}
        pad_islands = {after[v] for v in graph if v in after and
                       base[v] == parent_group and v[0] in labels}
        separates = len(end_groups) == 1 and after[ends[0]] != after[ends[1]]
        primary = len(end_groups) == 1 and after[original[0]] != after[original[1]]
        if separates and sides[after[ends[0]]] and sides[after[ends[1]]]:
            requirements.extend([sides[after[ends[0]]], sides[after[ends[1]]]])
            achievable.append(object_id)
        category = (via, separates, len(pad_islands) > 1, len(survivors) > len(sides))
        native_matches = native_separates = None
        if category not in checked_categories and parent_group in end_groups:
            checked_categories.add(category)
            # Compare with an actual deletion of the item in KiCad's connectivity
            # model. Always put it back before the next hypothesis.
            board.Remove(item)
            try:
                board.BuildConnectivity()
                remaining = {u: obj for u, obj in by_id.items() if u != object_id}
                actual = native_groups(board, remaining)
            finally:
                board.Add(item)
                board.BuildConnectivity()
            native_matches = partition(after, pad_vertices) == native_pads(actual)
            native_separates = len(end_groups) == 1 and not any(
                set(endpoints) <= group for group in actual)
            assert native_groups(board, by_id) == native, (rail, object_id, "restoration")

        midpoint = xy(item.GetPosition()) if via else [(a + b) / 2 for a, b in zip(xy(item.GetStart()), xy(item.GetEnd()))]
        faults.append({
            "uuid": object_id, "kind": "via" if via else "track",
            "xy_mm": midpoint, "layers": list(dict.fromkeys(k.LayerName(v[1]) for v in vertices)),
            "kicad_cut_pad_partition_agrees": native_matches,
            "kicad_cut_separates_endpoints": native_separates,
            "geometry_mm": ({"drill": k.ToMM(item.GetDrillValue())} if via else
                            {"start": xy(item.GetStart()), "end": xy(item.GetEnd()),
                             "width": k.ToMM(item.GetWidth())}),
            "on_endpoint_island": parent_group in end_groups,
            "on_terminal_path": object_id in branch,
            "parallel_or_overlapping_path_survives": object_id in branch and not separates,
            "surviving_islands": len(survivors), "surviving_pad_islands": len(pad_islands),
            "already_open_endpoints": len(end_groups) > 1,
            "separates_endpoints": separates, "detected_by_original_pair": primary,
            "detectable_by_any_continuity_pair": len(sides) > 1,
            "inaccessible_islands": [
                {"pads": sorted({labels[v[0]] for v in graph
                                 if after.get(v) == g and v[0] in labels}),
                 "copper_uuids": sorted({v[0] for v in graph if after.get(v) == g})}
                for g in sorted(survivors - sides.keys())
            ] if len(survivors) > 1 else [],
            "barrel_only_separates_endpoints": (
                len(end_groups) == 1 and barrel[ends[0]] != barrel[ends[1]] if via else None
            ),
        })
    assert native_groups(board, by_id) == native, (rail, "restoration")
    additional = minimum_contacts(requirements, set(original), contacts)
    anchored_additional = minimum_contacts(anchored_requirements, set(original), contacts)

    def test_pair(a, b):
        return {"contacts": [contacts[a], contacts[b]],
                "diameter_mm": min(contacts[a]["diameter_mm"], contacts[b]["diameter_mm"]),
                "baseline_connected": base[a] == base[b],
                "detects": sorted(u for u, (anchor, alternatives) in anchored_faults.items()
                                  if anchor == a and b in alternatives)}

    pairs = [test_pair(*original)]
    for anchor in anchor_by_group.values():
        for other in [*original, *anchored_additional]:
            if other == anchor or {anchor, other} == set(original) or base[other] != base[anchor]:
                continue
            pairs.append(test_pair(anchor, other))
    assert set(anchored_faults) == {u for pair in pairs for u in pair["detects"]}
    corridor = [row for row in faults if row["on_endpoint_island"]]

    def coverage(rows):
        return {key: [sum(r[key] for r in rows), len(rows)] for key in
                ("detected_by_original_pair", "detectable_by_any_continuity_pair",
                 "separates_endpoints")}

    return {
        "endpoints": list(spec[:2]),
        "baseline_endpoints_connected": len(end_groups) == 1,
        "baseline_groups": [
            {"accessible_contacts": sum(v[0] in group for v in contacts), "pads": sorted(labels[u] for u in group if u in labels),
             "primitive_uuids": sorted(group - labels.keys())} for group in
            sorted(native, key=lambda group: sorted(group))
        ],
        "contacts": [contacts[v] for v in sorted(contacts)],
        "endpoint_contacts": [contacts[v] for v in original],
        "minimum_additional_endpoint_cut_contacts": [contacts[v] for v in additional],
        "endpoint_cut_contacts_cover": [len(achievable), sum(r["separates_endpoints"] for r in faults)],
        "proposed_pairs": pairs,
        "minimum_additional_contacts_for_anchored_endpoint_islands": [
            contacts[v] for v in anchored_additional],
        "anchored_detectable_faults": len(anchored_faults),
        "new_opens_on_endpoint_islands": sum(r["surviving_islands"] > 1 for r in corridor),
        "opens_with_pad_on_both_sides": sum(r["surviving_pad_islands"] > 1 for r in corridor),
        "terminal_path_coverage": coverage([row for row in faults if row["on_terminal_path"]]),
        "corridor_coverage": coverage(corridor),
        "whole_rail_coverage": coverage(faults),
        "native_cut_samples": len(checked_categories),
        "faults": faults,
    }


def drill_inventory(path):
    tools = {}
    holes = Counter()
    coord = r"X(-?[\d.]+)Y(-?[\d.]+)"
    for line in path.read_text().splitlines():
        if match := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            tools[match[1]] = float(match[2])
        elif match := re.fullmatch(r"T(\d+)", line):
            diameter = tools[match[1]]
        elif line.startswith("X"):
            match = re.fullmatch(coord + "(?:G85" + coord + ")?", line)
            assert match, line
            x, y = float(match[1]), -float(match[2])
            if match[3]:
                x = (x + float(match[3])) / 2
                y = (y - float(match[4])) / 2
            holes[(round(x, 3), round(y, 3), diameter)] += 1
    return holes


def convex_hull(points):
    def half(ordered):
        chain = []
        for point in ordered:
            while len(chain) >= 2:
                a, b = chain[-2:]
                if (b[0] - a[0]) * (point[1] - a[1]) > (b[1] - a[1]) * (point[0] - a[0]):
                    break
                chain.pop()
            chain.append(point)
        return chain[:-1]

    ordered = sorted(set(points))
    return half(ordered) + half(reversed(ordered))


def aperture_shape(kind, args, free_polys):
    def rect(w, h):
        return [(x * w / 2, y * h / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def rounded(centers, radius):
        arc = [(radius * math.cos(i * math.tau / 64), radius * math.sin(i * math.tau / 64))
               for i in range(64)]
        return convex_hull([(x + dx, y + dy) for x, y in centers for dx, dy in arc])

    def rotate(points, degrees):
        a = math.radians(degrees)
        c, s = math.cos(a), math.sin(a)
        return [(c * x - s * y, s * x + c * y) for x, y in points]

    if kind == "C":
        return rounded([(0, 0)], args[0] / 2)
    if kind == "R":
        return rect(*args)
    if kind == "O":
        w, h = args
        return rounded(rect(w - min(w, h), h - min(w, h)), min(w, h) / 2)
    if kind == "RoundRect":
        radius, *corners, angle = args
        assert angle == 0
        return rounded(list(zip(corners[::2], corners[1::2])), radius)
    if kind == "RotRect":
        return rotate(rect(*args[:2]), args[2])
    return rotate(free_polys[kind], args[0])


def cam_openings(path):
    apertures = {}
    free_polys = {}
    openings = []
    macro = None
    aperture = None
    for line in path.read_text().splitlines():
        if match := re.fullmatch(r"%AM(FreePoly\d+)\*", line):
            macro = match[1]
        elif macro:
            tokens = line.removesuffix("*%").split(",")
            assert tokens[:2] == ["4", "1"] and tokens[-1] == "$1"
            coord = list(map(float, tokens[3:-3]))
            free_polys[macro] = list(zip(coord[::2], coord[1::2]))
            assert len(free_polys[macro]) == int(tokens[2])
            macro = None
        elif match := re.fullmatch(r"%ADD(\d+)([A-Za-z][A-Za-z0-9]*),([^*]+)\*%", line):
            apertures[match[1]] = aperture_shape(match[2], list(map(float, match[3].split("X"))), free_polys)
        elif match := re.fullmatch(r"D(\d+)\*", line):
            aperture = apertures[match[1]]
        elif match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
            cx, cy = int(match[1]), -int(match[2])
            poly = k.SHAPE_POLY_SET()
            poly.NewOutline()
            for x, y in aperture:
                poly.Append(cx + k.FromMM(x), cy - k.FromMM(y))
            openings.append((poly.BBox(), poly))
        else:
            assert not (line.startswith(("G36", "G37", "%LPC")) or
                        re.search(r"D0[123]\*$", line)), line
    assert openings
    return openings


def drc_signature(report, key):
    return Counter((row["type"], row["severity"],
                    tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"])
                                 for i in row["items"]))) for row in report[key])


def run(work):
    assert k.Version() == "10.0.7"
    assert {name: digest(work / name) for name in HASHES} == HASHES
    manifest = json.loads((work / "layout-eth-cfg-ext-lcsc.json").read_text())
    baseline = json.loads((work / "baseline-drc.json").read_text())
    current = json.loads((work / "drc.json").read_text())
    assert drc_signature(baseline, "violations") == drc_signature(current, "violations")
    def open_by_net(report):
        return Counter(re.search(r"\[([^]]+)\]", row["items"][0]["description"])[1]
                       for row in report["unconnected_items"])
    assert open_by_net(baseline) == open_by_net(current)

    board = k.LoadBoard(str(work / "phy-joint.kicad_pcb"))
    outline = k.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outline, False)
    bb = outline.BBox()
    assert [bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom()] == [0, 0, k.FromMM(90), k.FromMM(40)]
    assert board.GetCopperLayerCount() == 6
    tracks = list(board.GetTracks())
    vias = [item for item in tracks if isinstance(item, k.PCB_VIA)]
    assert all(v.GetViaType() == k.VIATYPE_THROUGH for v in vias)
    footprints = list(board.GetFootprints())
    all_pads = [p for fp in footprints for p in fp.Pads()]
    pads = {f"{fp.GetReference()}.{p.GetNumber()}": p for fp in footprints
            for p in fp.Pads() if p.GetNetname() in RAILS}
    assert len(pads) == sum(p.GetNetname() in RAILS for p in all_pads)
    nonpads = list(board.GetDrawings()) + [obj for fp in footprints for obj in fp.GraphicalItems()]
    assert not any(obj.IsOnLayer(layer) for obj in nonpads for layer in (*LAYERS, *SURFACES.values()))
    zones = list(board.Zones()) + [obj for fp in footprints for obj in fp.Zones()]
    assert all(z.GetNetname() == "GND" and z.GetLayer() in (k.In1_Cu, k.In4_Cu)
               for z in zones if not z.GetIsRuleArea())
    drilled = [p for p in all_pads if p.GetDrillSize().x]
    bores = [bore(obj) for obj in vias + drilled]
    holes = [(p.BBox(), p) for p in bores]
    drills = {}
    for kind in ("PTH", "NPTH"):
        cam = drill_inventory(work / f"cam/phy-joint-{kind}.drl")
        expected = Counter()
        for p in drilled:
            if (p.GetAttribute() == k.PAD_ATTRIB_NPTH) == (kind == "NPTH"):
                x, y = xy(p.GetPosition())
                expected[(round(x, 3), round(y, 3),
                          round(k.ToMM(min(p.GetDrillSize().x, p.GetDrillSize().y)), 3))] += 1
        if kind == "PTH":
            for v in vias:
                x, y = xy(v.GetPosition())
                expected[(round(x, 3), round(y, 3), k.ToMM(v.GetDrillValue()))] += 1
        assert cam == expected, (kind, cam - expected, expected - cam)
        drills[kind] = sum(cam.values())

    masks = {mask: cam_openings(work / "cam" / f"phy-joint-{name}")
             for mask, name in ((k.F_Mask, "F_Mask.gts"), (k.B_Mask, "B_Mask.gbs"))}

    index = {f"{fp.GetReference()}.{p.GetNumber()}": p for fp in footprints for p in fp.Pads()}
    conn = board.GetConnectivity()
    connected = {}
    for a, b in manifest["verified_pairs"]:
        if a not in connected:
            connected[a] = {uid(p) for p in conn.GetConnectedItems(index[a])}
        assert uid(index[b]) in connected[a], (a, b)

    sys.setrecursionlimit(10000)
    audit = {rail: audit_rail(board, rail, spec, pads, tracks, masks, holes, outline)
             for rail, spec in RAILS.items()}
    assert {name: digest(work / name) for name in HASHES} == HASHES
    return {"inputs_sha256": HASHES, "kicad": k.Version(), "drc": len(current["violations"]),
            "existing_open_joins": len(current["unconnected_items"]),
            "verified_checkpoint_pairs": len(manifest["verified_pairs"]),
            "drill_hits": drills,
            "mask_gerber_flashes": {k.LayerName(layer): len(shapes) for layer, shapes in masks.items()},
            "rails": audit}


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, sort_keys=True))
