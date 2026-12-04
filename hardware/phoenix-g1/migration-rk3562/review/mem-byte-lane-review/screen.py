"""Read-only comparison of channel B byte 0 on the adopted eth-cfg-ext PCB."""
import hashlib
import json
import math
import sys
from itertools import combinations
from collections import Counter
from pathlib import Path

import pcbnew as p

review = Path(__file__).resolve().parent
study = review.parent.parent / "experiments" / "phy-power-parallel"
run = study / "runs" / "eth-cfg-ext"
source = run / "phy-joint.kicad_pcb"
digest = hashlib.sha256(source.read_bytes()).hexdigest()
assert digest == "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0"
inventory_path, drc_path = map(Path, sys.argv[1:])
inventory = json.loads(inventory_path.read_text())
lane = [row for row in inventory["rows"] if row["group"] == "byte-0-B"]
assert len(lane) == 11 and all(not row["connected"] for row in lane)

def read_drc(path):
    return json.loads(path.read_text())

def markers(report):
    assert Counter(row["type"] for row in report["violations"]) == {"via_dangling": 121}
    return {row["items"][0]["uuid"]: row for row in report["violations"]}

drc = read_drc(drc_path)
assert len(drc["unconnected_items"]) == 289
assert markers(drc) == markers(read_drc(run / "drc.json")) == markers(
    read_drc(study / "runs" / "batch13" / "drc.json")
)

board = p.LoadBoard(str(source))
board.BuildConnectivity()
tracks = list(board.GetTracks())
via_type = p.PCB_VIA
pads = [pad for fp in board.GetFootprints() for pad in fp.Pads()]
uid = lambda item: item.m_Uuid.AsString()
position = lambda item: tuple(item.GetPosition())
mm = lambda xy: [round(p.ToMM(v), 6) for v in xy]
vec = lambda xy: p.VECTOR2I(*xy)
vias = {uid(item): item for item in tracks if isinstance(item, via_type)}
refs = {p.In2_Cu: p.In1_Cu, p.In3_Cu: p.In4_Cu, p.B_Cu: p.In4_Cu}
planes = {
    layer: [zone.GetFilledPolysList(layer) for zone in board.Zones()
            if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer)]
    for layer in refs.values()
}

def in_plane(point, layer):
    return any(poly.Contains(point) for poly in planes[layer])

bridges = [via for via in vias.values() if via.GetNetname() == "GND"
           and all(via.FlashLayer(layer) and in_plane(via.GetPosition(), layer)
                   for layer in planes)]
warned = [vias[key] for key in markers(drc)]
assert len({via.GetNetname() for via in warned}) == 63
assert all(via.GetNetname().startswith("LPDDR4_") for via in warned)
audit = {
    side: sum(via["drc_via_dangling"] for row in inventory["rows"]
              for via in row[f"{side}_group_vias"])
    for side in ("u1", "u2")
}
assert audit == {"u1": 58, "u2": 63}
assert all(via.TopLayer() == p.F_Cu and via.BottomLayer() == p.B_Cu for via in warned)
assert Counter(via.GetNetname() for via in vias.values())["GND"] == len(bridges)

step_nm = 25000
width_nm = 200000
copper_nm = 200000 + width_nm // 2
hole_nm = 250000 + width_nm // 2

def sampled(a, b):
    length = math.dist(a, b)
    count = math.ceil(length / step_nm)
    for i in range(count):
        fraction = (i + 0.5) / count
        yield tuple(round(x + fraction * (y - x)) for x, y in zip(a, b)), length / count

def obstacle_list(layer):
    obs = []
    for item in tracks + pads:
        drill = 0
        if isinstance(item, via_type) and item.IsOnLayer(layer):
            drill = item.GetDrillValue()
        if isinstance(item, p.PAD):
            drill = max(tuple(item.GetDrillSize()))
        copper = item.IsOnLayer(layer)
        if isinstance(item, via_type):
            copper = copper and item.FlashLayer(layer)
        if not (copper or drill):
            continue
        shape = item.GetEffectiveShape(layer) if copper else None
        box = item.GetBoundingBox()
        radius = hole_nm + drill / 2
        margin = max(copper_nm, radius)
        obs.append((item, shape, radius if drill else 0,
                    (box.GetX() - margin, box.GetY() - margin,
                     box.GetRight() + margin, box.GetBottom() + margin)))
    return obs

obstacles = {layer: obstacle_list(layer) for layer in refs}
connectivity = board.GetConnectivity()

def nearest_return(via):
    nearest = min(bridges, key=lambda gnd: math.dist(position(via), position(gnd)))
    return {"xy_mm": mm(position(nearest)), "uuid": uid(nearest),
            "distance_mm": round(p.ToMM(math.dist(position(via), position(nearest))), 3)}

def terminal(row, side):
    details = row[f"{side}_group_vias"]
    assert len(details) == 1 and details[0]["drc_via_dangling"]
    via = vias[details[0]["uuid"]]
    linked = {uid(item): item for item in connectivity.GetConnectedItems(via)}
    length = sum(item.GetLength() for item in linked.values()
                 if isinstance(item, p.PCB_TRACK) and not isinstance(item, via_type))
    return via, {"pad": row[f"pad_{side}"], "pad_xy_mm": row[f"pad_{side}_xy_mm"],
                 "via": details[0], "existing_group_track_mm": round(p.ToMM(length), 3),
                 "nearest_common_gnd": nearest_return(via)}

terminals = {}
for row in lane:
    pairs = [terminal(row, side) for side in ("u2", "u1")]
    terminals[row["net"]] = tuple(via for via, _ in pairs), [details for _, details in pairs]

def bounds_intersect(bounds, a, b):
    x0, y0, x1, y1 = bounds
    return (min(a[0], b[0]) <= x1 and max(a[0], b[0]) >= x0
            and min(a[1], b[1]) <= y1 and max(a[1], b[1]) >= y0)

def screen(net, layer, path):
    endpoints, details = terminals[net]
    a, b = map(position, endpoints)
    links = list(zip(path, path[1:]))
    local = [(item, shape, radius, bounds) for item, shape, radius, bounds in obstacles[layer]
             if item.GetNetname() != net
             and any(bounds_intersect(bounds, start, end) for start, end in links)]
    hits = {}
    trunk_uncovered = 0.0
    trunk_hits = set()
    uncovered = 0.0
    outside_current_gap = 0.0
    run_length = max_gap = 0.0
    for xy, measure in samples(path):
        point = vec(xy)
        if in_plane(point, refs[layer]):
            run_length = 0
        else:
            uncovered += measure
            if 34000000 <= xy[0] <= 40000000:
                trunk_uncovered += measure
            run_length += measure
            max_gap = max(max_gap, run_length)
            if min(math.dist(xy, pt) for pt in (a, b)) > 600000:
                outside_current_gap += measure
        for item, shape, radius, bounds in local:
            if not bounds_intersect(bounds, xy, xy):
                continue
            copper = shape is not None and shape.Collide(point, copper_nm)
            hole = radius and math.dist(xy, position(item)) < radius
            if copper or hole:
                if 34000000 <= xy[0] <= 40000000:
                    trunk_hits.add(uid(item))
                entry = hits.setdefault(uid(item), {
                    "net": item.GetNetname(), "type": type(item).__name__, "sample_xy_mm": mm(xy),
                    "item_position_mm": mm(position(item)), "copper": False, "hole": False,
                    "pad": (f"{item.GetParentFootprint().GetReference()}.{item.GetNumber()}"
                            if isinstance(item, p.PAD) else None),
                })
                entry["copper"] |= bool(copper)
                entry["hole"] |= bool(hole)
    return {
        "layer": board.GetLayerName(layer), "reference": board.GetLayerName(refs[layer]),
        "via_to_via_mm": round(p.ToMM(sum(math.dist(*link) for link in links)), 3),
        "path_xy_mm": [mm(xy) for xy in path],
        "uncovered_mm": round(p.ToMM(uncovered), 3),
        "longest_uncovered_run_mm": round(p.ToMM(max_gap), 3),
        "uncovered_beyond_0p6_from_both_launches_mm": round(p.ToMM(outside_current_gap), 3),
        "foreign_hits": dict(sorted(hits.items())),
        "foreign_hits_in_x34_to_40": sorted(trunk_hits),
        "uncovered_mm_in_x34_to_40": round(p.ToMM(trunk_uncovered), 3),
        "terminals_u2_u1": details,
    }

def point_segment_distance(pt, a, b):
    axis = [end - start for start, end in zip(a, b)]
    t = sum((x - start) * d for x, start, d in zip(pt, a, axis)) / sum(d*d for d in axis)
    t = max(0, min(1, t))
    return math.dist(pt, [start + t*d for start, d in zip(a, axis)])

def samples(path):
    for start, end in zip(path, path[1:]):
        yield from sampled(start, end)

def pair_screen(assignment):
    results = []
    def minimum_in_sector(distances, low, high):
        values = [distance for distance, pt, _ in distances if low <= pt[0] < high]
        return round(p.ToMM(min(values)), 4) if values else None

    for (net1, (layer1, path1)), (net2, (layer2, path2)) in combinations(assignment.items(), 2):
        links = list(zip(path2, path2[1:]))
        closest = (
            (min(point_segment_distance(pt, a, b) for a, b in links), pt, measure)
            for pt, measure in samples(path1)
        )
        distances = list(closest)
        nearest, point, _ = min(distances)
        if nearest < 400000 or ("DQS" in net1 and "DQS" in net2):
            results.append({
                "nets": [net1, net2], "same_layer": layer1 == layer2,
                "sampled_xy_distance_mm": round(p.ToMM(nearest), 3),
                "sample_xy_mm": mm(point),
                "minimum_by_x_sector_mm": {
                    label: minimum_in_sector(distances, low, high)
                    for label, low, high in [
                        ("U2", 0, 34000000), ("trunk", 34000000, 40000000),
                        ("U1", 40000000, 90000000),
                    ]
                },
                "first_path_within_0p4_mm_of_second_mm": round(
                    p.ToMM(sum(measure for distance, _, measure in distances if distance < 400000)), 3),
            })
    return results

historical_strobe = json.loads((study / "ddr-328-byte0-b-strobe-polarity-and-crossover.json").read_text())
strobe_paths = {
    row["first"]: [tuple(round(p.FromMM(coord)) for coord in xy)
                   for xy in reversed(row["a"]["path"])]
    for row in historical_strobe["pairs"]
}

direct = {net: list(map(position, endpoints)) for net, (endpoints, _) in terminals.items()}
assert all(path[0] == direct[net][0] and path[-1] == direct[net][-1]
           for net, path in strobe_paths.items())
options = {
    "A_all_In3_direct": {net: (p.In3_Cu, path) for net, path in direct.items()},
    "B_DQ_In2_DM_DQS_In3_with_strobe_detours": {
        net: (p.In3_Cu, strobe_paths[net]) if net in strobe_paths
        else (p.In3_Cu if "DM" in net else p.In2_Cu, path)
        for net, path in direct.items()
    },
}
# Common rear-layer bus. DQS has its own sector, separated from DQ/DM.
# Try each DQS order to show which endpoint bears the polarity crossover.
singles = sorted(
    (net for net in direct if "DQS" not in net),
    key=lambda net: (direct[net][0][1], direct[net][1][1]),
)
strobe_p = "LPDDR4_DQS0P_B"
strobe_n = "LPDDR4_DQS0N_B"

def rear_bundle(strobes):
    levels = dict(zip(strobes, (11250000, 11650000)))
    levels.update({net: 12450000 + 400000 * idx for idx, net in enumerate(singles)})
    return {net: (p.B_Cu, [path[0], (34000000, levels[net]),
                           (40000000, levels[net]), path[-1]])
            for net, path in direct.items()}

options["C_rear_bus_U2_strobe_order"] = rear_bundle((strobe_n, strobe_p))
options["C_rear_bus_U1_strobe_order"] = rear_bundle((strobe_p, strobe_n))

def minimum_changes(assignment, pairs, sector):
    conflict_edges = [set(row["nets"]) for row in pairs if row["same_layer"]
                      and row["minimum_by_x_sector_mm"][sector] is not None
                      and row["minimum_by_x_sector_mm"][sector] < 0.3999]
    for count in range(len(assignment) + 1):
        for changed in combinations(assignment, count):
            if all(edge.intersection(changed) for edge in conflict_edges):
                return {"pair_count": len(conflict_edges), "min_changed_paths": count,
                        "example_changed_paths": changed}

def assess(assignment):
    pairs = pair_screen(assignment)
    return {
        "nets": {net: screen(net, layer, path) for net, (layer, path) in assignment.items()},
        "pair_screen_below_0p4_mm": pairs,
        "pair_change_lower_bound_by_sector": {
            sector: minimum_changes(assignment, pairs, sector) for sector in ("U2", "trunk", "U1")
        },
    }

results = {
    "board_sha256": digest,
    "drc": {"via_dangling": len(warned), "open_joins": len(drc["unconnected_items"]),
            "signal_nets_with_via_dangling": len({via.GetNetname() for via in warned}),
            "warned_by_package": audit,
            "warned_GND_vias": 0, "common_ground_bridges": len(bridges)},
    "options": {
        name: assess(assignment)
        for name, assignment in options.items()
    },
}
assert hashlib.sha256(source.read_bytes()).hexdigest() == digest
json.dump(results, sys.stdout, indent=2)
print()
