"""Audit saved copper and model local ESD paths with KiCad 10.0.7 Python."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
from heapq import heappop, heappush
import json
import math
from pathlib import Path
import re

import pcbnew as pcb


LAYERS = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu)
PAIRS = (("J1.A6", "U9.1"), ("J1.B6", "U9.1"), ("J1.A7", "U9.2"),
         ("J1.B7", "U9.2"), ("J1.A5", "U9.4"), ("J1.B5", "U9.5"))
GROUND = ("U9.3", "U9.8", "J1.A1", "J1.B12", "J1.A12", "J1.B1")
SLEWS = (10, 30)  # A/ns, illustrative current slopes in the clamp path
STACKS = {"3313": (0.0994, 4.1, 0.55, 0.1088),
          "7628": (0.2104, 4.4, 0.4, 0.2028)}


def xy(vector):
    return round(vector.x / 1e6, 6), round(vector.y / 1e6, 6)


def uid(item):
    return item.m_Uuid.AsString()


def window(point):
    x, y = point
    return 0 <= x <= 18 and 12 <= y <= 28


def pad_name(pad):
    return f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"


def signatures(report, field):
    return Counter((row["type"], row["severity"],
                    tuple(sorted((item["uuid"], item["pos"]["x"], item["pos"]["y"])
                                 for item in row["items"])))
                   for row in report[field])


def drill_hits(path):
    tools, hits = {}, Counter()
    for line in path.read_text().splitlines():
        if line.startswith("; #@! TA.AperFunction,"):
            plated = ",Plated," in line
        if match := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            tools[match[1]] = float(match[2]), plated
        if match := re.fullmatch(r"T(\d+)", line):
            diameter, plated = tools[match[1]]
        points = [(float(x), -float(y)) for x, y in re.findall(r"X([\d.-]+)Y([\d.-]+)", line)]
        if points and plated:
            center = tuple(round(sum(axis) / len(points), 3) for axis in zip(*points))
            if window(center):
                span = round(math.dist(*points), 3) if len(points) == 2 else 0
                hits[center, diameter, span] += 1
    return hits


def fraction(point, start, end):
    length = math.dist(start, end)
    if abs(math.dist(start, point) + math.dist(point, end) - length) > 1e-10:
        return None
    return math.dist(start, point) / length


def shortest(graph, start, goal):
    queue = [(0, start, [])]
    visited = set()
    while queue:
        length, node, path = heappop(queue)
        if node in visited:
            continue
        if node == goal:
            return path
        visited.add(node)
        for neighbor, distance, key in graph[node]:
            if neighbor not in visited:
                heappush(queue, (length + distance, neighbor, path + [(key, node, neighbor, distance)]))
    raise ValueError(f"No path from {start} to {goal}")


def track_path(tracks, start, goal):
    graph = defaultdict(list)
    nodes = defaultdict(set)
    for row in tracks:
        for layer in row["layers"]:
            nodes[layer].update((tuple(row["start"]), tuple(row["end"])))
    for point, layer in (start, goal):
        nodes[layer].add(point)
    for row in tracks:
        a, b = tuple(row["start"]), tuple(row["end"])
        if row["kind"] == "via":
            layers = row["layers"]
            transitions = [((a, layers[0]), (a, layers[-1]), 1.6)]
        else:
            layer, = row["layers"]
            intersections = sorted((t, point) for point in nodes[layer]
                                   if (t := fraction(point, a, b)) is not None)
            transitions = [((left, layer), (right, layer), math.dist(left, right))
                           for (_, left), (_, right) in zip(intersections, intersections[1:])]
        for left, right, length in transitions:
            graph[left].append((right, length, row["uuid"]))
            graph[right].append((left, length, row["uuid"]))
    return shortest(graph, start, goal)


def sample_line(start, end, pitch=0.025):
    steps = max(1, math.ceil(math.dist(start, end) / pitch))
    return [(start[0] + (end[0] - start[0]) * i / steps,
             start[1] + (end[1] - start[1]) * i / steps) for i in range(steps + 1)]


def plane_path(start, end, contains):
    # Compare sampled direct and one/two-bend chords. This finds a
    # geometrical witness, without claiming minimum length or plane impedance.
    def strip(a, b):
        length = math.dist(a, b)
        dx, dy = (b[1] - a[1]) / length, (a[0] - b[0]) / length
        return all(contains(x + w * dx, y + w * dy)
                   for x, y in sample_line(a, b)
                   for w in (-0.05, 0, 0.05))

    candidates = [[start, end]]
    if end[1] == 17:
        candidates += [[start, (9.3, y), end] for y in (17.85, 16.4, 18.1, 16.1)]
    else:
        candidates += [[start, (9.05, y), end] for y in (20.55, 22.25, 20.25, 22.50)]
    for points in candidates:
        if all(strip(a, b) for a, b in zip(points, points[1:])):
            return points
    return None


def section_nh_per_mm(h, er, width):
    """Thin-conductor microstrip approximation, Z0 sqrt(effective Dk) / c."""
    ratio = width / h
    dielectric = (er + 1) / 2 + (er - 1) / (2 * math.sqrt(1 + 12 / ratio))
    if ratio <= 1:
        impedance = 60 / math.sqrt(dielectric) * math.log(8 / ratio + ratio / 4)
    else:
        impedance = 120 * math.pi / (math.sqrt(dielectric) *
                                     (ratio + 1.393 + 0.667 * math.log(ratio + 1.444)))
    return impedance * math.sqrt(dielectric) / 299.792458


def barrel_nh(length, hole):
    # Straight via screening expression with both dimensions in mm.
    return 0.2 * length * (math.log(4 * length / hole) + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("drc", type=Path)
    parser.add_argument("drill", type=Path)
    parser.add_argument("usb", type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    source = args.manifest.parent / manifest["board"]
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == manifest["sha256"]
    native = json.loads(args.drc.read_text())
    archived = json.loads((args.manifest.parent / manifest["drc"]).read_text())
    assert signatures(native, "violations") == signatures(archived, "violations")

    def openings_per_net(report):
        return Counter(re.search(r"\[([^\]]+)\]", row["items"][0]["description"])[1]
                       for row in report["unconnected_items"])

    assert openings_per_net(native) == openings_per_net(archived)
    usb = json.loads(args.usb.read_text())
    assert usb["layout_sha256"] == digest
    assert usb["validated_layout_pairs"] == 917 and usb["validated_selector_pairs"] == 4
    assert not usb["introduced_drc"] and usb["remaining_minimum_joins"] == 289
    board = pcb.LoadBoard(str(source))
    board.BuildConnectivity()
    connectivity = board.GetConnectivity()
    layer_names = {layer: board.GetLayerName(layer) for layer in LAYERS}
    local_pads = [p for fp in board.GetFootprints() for p in fp.Pads() if window(xy(p.GetPosition()))]
    pads = {pad_name(p): p for p in local_pads}
    targets = sorted({pad for pair in PAIRS for pad in pair} | set(GROUND))
    nets = {pads[label].GetNetname() for label in targets}
    tracks, drills = [], []
    for item in board.GetTracks():
        a, b = xy(item.GetStart()), xy(item.GetEnd())
        if not (window(a) or window(b)):
            continue
        via = isinstance(item, pcb.PCB_VIA)
        layers = [layer_names[layer] for layer in LAYERS if item.IsOnLayer(layer)]
        row = dict(uuid=uid(item), net=item.GetNetname(), kind="via" if via else "track",
                   start=a, end=b, layers=layers,
                   width_mm=(item.GetWidth(LAYERS[0]) if via else item.GetWidth()) / 1e6)
        if via:
            row["hole_mm"] = item.GetDrillValue() / 1e6
            drills.append(dict(uuid=uid(item), net=item.GetNetname(), xy=a, layers=layers,
                               diameter_mm=row["hole_mm"], slot_span_mm=0))
        if item.GetNetname() in nets:
            tracks.append(row)
    for pad in local_pads:
        if pad.GetAttribute() != pcb.PAD_ATTRIB_PTH:
            continue
        a, b = xy(pad.GetDrillSize())
        drills.append(dict(uuid=uid(pad), pad=pad_name(pad), net=pad.GetNetname(), xy=xy(pad.GetPosition()),
                           layers=list(layer_names.values()), diameter_mm=min(a, b),
                           slot_span_mm=round(abs(a - b), 3)))
    cad_hits = Counter((tuple(round(x, 3) for x in row["xy"]),
                    row["diameter_mm"], row["slot_span_mm"]) for row in drills)
    cam_hits = drill_hits(args.drill)
    assert cad_hits == cam_hits, (cad_hits - cam_hits, cam_hits - cad_hits)
    tracks.sort(key=lambda row: row["uuid"])
    by_uuid = {row["uuid"]: row for row in tracks}
    circular_drills = sorted((row for row in drills if not row["slot_span_mm"]),
                             key=lambda row: row["uuid"])
    ground_drills = [row for row in circular_drills if row["net"] == "GND"]
    planes = {}
    for zone in board.Zones():
        if zone.GetNetname() == "GND":
            for layer in LAYERS:
                if zone.HasFilledPolysForLayer(layer):
                    name = layer_names[layer]
                    assert name not in planes
                    planes[name] = (uid(zone), zone.GetFilledPolysList(layer))

    @lru_cache(maxsize=200000)
    def contains_nm(layer, x, y):
        return planes[layer][1].Contains(pcb.VECTOR2I(x, y), -1, 0, True)

    def contains(layer, x, y):
        return contains_nm(layer, round(x * 1e6), round(y * 1e6))

    def pin(label):
        pad = pads[label]
        return xy(pad.GetPosition()), layer_names[pad.GetLayer()]

    def relationship(a, b):
        return uid(pads[b]) in {uid(item) for item in connectivity.GetConnectedItems(pads[a])}

    def projection(layer, a, b):
        points = sample_line(a, b)
        gaps = []
        current = []
        for x, y in points:
            if contains(layer, x, y):
                if current:
                    gaps.append(current)
                    current = []
            else:
                current.append((x, y))
        if current:
            gaps.append(current)
        return dict(plane=planes[layer][0], samples=len(points),
                    gaps=[dict(start=part[0], end=part[-1], samples=len(part),
                               nearest_circular_pth=min(circular_drills, key=lambda row:
                                   math.dist(row["xy"], part[len(part)//2]))["uuid"])
                          for part in gaps])

    def path_records(path):
        result = []
        for key, (a, layer_a), (b, layer_b), length in path:
            row = by_uuid[key]
            record = dict(uuid=key, start=a, end=b, from_layer=layer_a, to_layer=layer_b,
                          length_mm=length, width_mm=row["width_mm"])
            if row["kind"] == "via":
                record["hole_mm"] = row["hole_mm"]
                nearby = min(ground_drills, key=lambda via: math.dist(via["xy"], a))
                record["nearest_ground_pth"] = dict(uuid=nearby["uuid"], xy=nearby["xy"],
                    distance_mm=math.dist(nearby["xy"], a))
            elif layer_a in ("F.Cu", "B.Cu"):
                record["reference"] = projection("In1.Cu" if layer_a == "F.Cu" else "In4.Cu", a, b)
            result.append(record)
        return result

    branches = []
    for a, b in PAIRS:
        connected = relationship(a, b)
        copper = [row for row in tracks if row["net"] == pads[a].GetNetname()]
        branch = dict(source=a, clamp=b, net=pads[a].GetNetname(), continuous=connected,
                      direct_center_distance_mm=math.dist(pin(a)[0], pin(b)[0]))
        if connected:
            branch["path"] = path_records(track_path(copper, pin(a), pin(b)))
        else:
            branch["source_island"] = sorted(uid(item) for item in connectivity.GetConnectedItems(pads[a]))
            branch["clamp_island"] = sorted(uid(item) for item in connectivity.GetConnectedItems(pads[b]))
        branches.append(branch)
    assert [row["continuous"] for row in branches] == [False, False, False, False, True, True]
    def relevant_openings(report):
        rows = []
        for row in report["unconnected_items"]:
            if not any(f"[{net}]" in item["description"] for item in row["items"]
                       for net in nets - {"GND"}):
                continue
            items = []
            for item in sorted(row["items"], key=lambda item: item["uuid"]):
                x, y = item["pos"]["x"], item["pos"]["y"]
                layer = re.search(r"(?:on|su) ([^\s,]+)", item["description"])[1]
                items.append(dict(uuid=item["uuid"], xy=(x, y), layer=layer,
                                  inside_window=window((x, y))))
            rows.append(items)
        return sorted(rows, key=lambda row: [item["uuid"] for item in row])

    open_rows = relevant_openings(native)
    archived_open_rows = relevant_openings(archived)

    ground_tracks = [row for row in tracks if row["net"] == "GND"]
    start, = [row for row in ground_tracks if row["kind"] == "via" and row["start"] == (13.8, 17.75)]
    returns = []
    plane_paths = {}
    for gnd in GROUND[2:]:
        assert all(relationship(clamp, gnd) for clamp in GROUND[:2])
        end_xy = (7.15, 17.0) if gnd in ("J1.A1", "J1.B12") else (7.15, 23.0)
        end, = [row for row in ground_tracks if row["kind"] == "via" and row["start"] == end_xy]
        for layer in planes:
            key = layer, end_xy
            if key not in plane_paths:
                points = plane_path(start["start"], end_xy, lambda x, y: contains(layer, x, y))
                plane_paths[key] = dict(layer=layer, uuid=planes[layer][0], path=points,
                                        direct=projection(layer, start["start"], end_xy),
                                        length_mm=(sum(math.dist(a, b) for a, b in zip(points, points[1:]))
                                                   if points else None))
            plane = plane_paths[key]
            for clamp in GROUND[:2]:
                clamp_access = track_path(ground_tracks, pin(clamp), (start["start"], "F.Cu"))
                connector_access = track_path(ground_tracks, (end_xy, "F.Cu"), pin(gnd))
                returns.append(dict(clamp=clamp, connector_ground=gnd, plane=plane,
                                    vias=[start["uuid"], end["uuid"]],
                                    clamp_access_mm=sum(row[3] for row in clamp_access),
                                    path=path_records(clamp_access + connector_access)))

    hypotheses = {}
    for stack, (h, er, core, center) in STACKS.items():
        # Approximate F.Cu to In4.Cu barrel length by dielectrics plus the
        # three intervening 15.2 µm copper foils; F.Cu to In1.Cu uses h.
        for ret in returns:
            use_in1 = ret["plane"]["layer"] == "In1.Cu"
            depth = h if use_in1 else h + 2 * core + center + 3 * 0.0152
            access = sum(row["length_mm"] * section_nh_per_mm(h, er, row["width_mm"])
                         for row in ret["path"])
            access += sum(barrel_nh(depth, by_uuid[via]["hole_mm"]) for via in ret["vias"])
            ret.setdefault("access_nh", {})[stack] = access
        front_rate = section_nh_per_mm(h, er, 0.20)
        launch_mm = {row["clamp"]: row["clamp_access_mm"]
                     for row in returns}
        savings = {pad: (length - 0.5) * front_rate for pad, length in launch_mm.items()}
        hypotheses[stack] = dict(track_nh_per_mm_at_0p20=front_rate,
                                 ground_launch_mm=launch_mm,
                                 target_ground_launch_mm=0.5,
                                 hypothetical_savings_nh=savings,
                                 hypothetical_savings_v={pad: {rate: value * rate for rate in SLEWS}
                                                        for pad, value in savings.items()})
        for branch in branches:
            if not branch["continuous"]:
                continue
            trace = sum(row["length_mm"] * section_nh_per_mm(h, er, row["width_mm"])
                        for row in branch["path"] if "hole_mm" not in row)
            via = sum(barrel_nh(1.6, row["hole_mm"]) for row in branch["path"] if "hole_mm" in row)
            # Straight planar spreading and mutual coupling are unextracted.
            # Report local access scenarios separately from whole-loop inductance.
            entries = []
            for ret in returns:
                access = ret["access_nh"][stack]
                entries.append(dict(return_clamp=ret["clamp"], connector_ground=ret["connector_ground"],
                                    plane_layer=ret["plane"]["layer"], return_access_nh=access,
                                    local_budget_nh=trace + via + access,
                                    overshoot_v={rate: (trace + via + access) * rate for rate in SLEWS}))
            branch.setdefault("budget_by_stack", {})[stack] = dict(forward_trace_nh=trace,
                forward_vias_nh=via, scenarios=entries)

    result = dict(sha256=digest, hypotheses=hypotheses, kicad_version=pcb.Version(), window_mm=[0, 18, 12, 28],
                  open_joins_before_after=[len(native["unconnected_items"])] * 2,
                  net_closures=0, historical_drc=len(native["violations"]), layout_pairs=917,
                  selector_pairs=4, pth_matches=len(drills), slew_a_per_ns=SLEWS,
                  pad_map={label: dict(uuid=uid(pads[label]), xy=pin(label)[0],
                                       layer=pin(label)[1], net=pads[label].GetNetname())
                           for label in targets},
                  branches=branches, drc_openings=open_rows, archived_drc_openings=archived_open_rows,
                  ground_returns=returns,
                  tracks=tracks, pth=sorted(drills, key=lambda row: row["uuid"]),
                  layer_map={name: dict(ground_fill=planes[name][0] if name in planes else None,
                                        tracks=[row["uuid"] for row in tracks if name in row["layers"]],
                                        pth=[row["uuid"] for row in sorted(drills, key=lambda row: row["uuid"])
                                             if name in row["layers"]])
                             for name in layer_names.values()})
    assert open_rows == archived_open_rows
    assert all(plane["path"] for plane in plane_paths.values())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
