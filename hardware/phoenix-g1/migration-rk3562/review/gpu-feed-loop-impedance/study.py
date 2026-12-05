"""Read-only VDD_GPU corridor sensitivity and straight-chord CAD screening."""
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
MANIFEST = ROOT / "layout-eth-cfg-ext-lcsc.json"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"
POINTS = {"S": (53.70, 14), "C": (49.02, 16), "T": (45.60, 18.70)}
LAYERS = {"F.Cu": ("In1.Cu", 35), "In2.Cu": ("In1.Cu", 17.5),
          "In3.Cu": ("In4.Cu", 17.5), "B.Cu": ("In4.Cu", 35)}
PAD_LAYERS = {"S": "F.Cu", "C": "B.Cu", "T": "F.Cu"}
EDGES = ("SC", "CT", "ST")
TOPOLOGIES = {"via_C1616": ("SC", "CT"), "direct_with_shunt": ("ST", "CT")}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def child(node, key):
    return next((entry for entry in node if isinstance(entry, list) and entry[0] == key), [])


def children(node, key):
    return [entry for entry in node if isinstance(entry, list) and entry[0] == key]


def parse(text):
    stack = [[]]
    for token in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+', text):
        if token == "(":
            stack.append([])
        elif token == ")":
            stack[-2].append(stack.pop())
        else:
            stack[-1].append(token.strip('"'))
    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError("Malformed PCB")
    return stack[0][0]


def xy(node):
    return tuple(map(float, node[1:3]))


def distance_to_segment(point, start, end):
    dx, dy = (b - a for a, b in zip(start, end))
    x, y = (p - a for p, a in zip(point, start))
    fraction = min(1, max(0, (x * dx + y * dy) / (dx * dx + dy * dy))) if dx or dy else 0
    return math.hypot(x - fraction * dx, y - fraction * dy)


def inside(point, polygon):
    x, y = point
    return sum((ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay)
               for (ax, ay), (bx, by) in polygon) % 2 == 1


def geometry(board, drc):
    joins = []
    for item in drc["unconnected_items"]:
        descriptions = [end["description"] for end in item["items"]]
        if all("VDD_GPU" in value for value in descriptions) and any("C1616" in value for value in descriptions):
            joins.append(item["items"])
    expected = {frozenset(POINTS[k] for k in edge) for edge in ("SC", "CT")}
    assert {frozenset((p["pos"]["x"], p["pos"]["y"]) for p in pair) for pair in joins} == expected
    assert {child(s, "uuid")[1] for s in children(board, "segment")
            if child(s, "net") == ["net", "VDD_GPU"] and child(s, "layer") == ["layer", "F.Cu"]
            and POINTS["T"] in (xy(child(s, "start")), xy(child(s, "end")))}
    c1616 = next(f for f in children(board, "footprint") if ["property", "Reference", "C1616"] in
                 [p[:3] for p in children(f, "property")])
    power_return = next(p for p in children(c1616, "pad") if p[1] == "2")
    assert child(power_return, "net") == ["net", "GND"]
    polygons = {}
    for zone in children(board, "zone"):
        if child(zone, "net") != ["net", "GND"]:
            continue
        for fill in children(zone, "filled_polygon"):
            layer = child(fill, "layer")[1]
            vertices = [xy(p) for p in children(child(fill, "pts"), "xy")]
            polygons.setdefault(layer, []).append(list(zip(vertices, vertices[1:] + vertices[:1])))
    segments = {}
    for segment in children(board, "segment"):
        layer = child(segment, "layer")[1]
        if layer not in LAYERS or child(segment, "net") == ["net", "VDD_GPU"]:
            continue
        start, end = xy(child(segment, "start")), xy(child(segment, "end"))
        if any(max(a, b) < lo or min(a, b) > hi for a, b, lo, hi in zip(start, end, (44, 12), (56, 20.5))):
            continue
        segments.setdefault(layer, []).append((start, end, float(child(segment, "width")[1]) / 2,
                                               child(segment, "net")[1], child(segment, "uuid")[1]))
    # Screen a nominal antipad disk against projected DDR signal and rail tracks.
    # This geometry guard is independent of whether the plane is already void.
    ddr = [segment for layer_segments in segments.values() for segment in layer_segments
           if segment[3].startswith(("LPDDR4_", "+1V1_LPDDR4"))]
    antipad_radius = 0.225 + 0.20
    screen = {}
    ddr_screen = {}
    for edge in EDGES:
        a, b = map(POINTS.get, edge)
        length = math.dist(a, b)
        count = math.ceil(length / 0.05)
        samples = [tuple(x + (y - x) * i / count for x, y in zip(a, b)) for i in range(count + 1)]
        hits = [min((distance_to_segment(p, start, end) - radius - antipad_radius, net, ident)
                    for start, end, radius, net, ident in ddr) for p in samples]
        gap, net, ident = min(hits)
        ddr_screen[edge] = {"samples_with_ddr_overlap": sum(hit[0] <= 0 for hit in hits),
                            "samples": len(hits), "worst_gap_mm": gap, "limiting_ddr_net": net,
                            "limiting_ddr_uuid": ident}
        for layer, (reference, _) in LAYERS.items():
            covered = sum(any(inside(p, polygon) for polygon in polygons[reference]) for p in samples)
            clearance, net, ident = min((distance_to_segment(p, start, end) - radius - 0.25, net, ident)
                                        for p in samples for start, end, radius, net, ident in segments[layer])
            screen[f"{edge}/{layer}"] = {"chord_mm": length, "plane": reference, "samples": len(samples),
                                        "samples_over_plane": covered, "min_sample_trace_gap_mm": clearance,
                                        "limiting_foreign_segment": {"net": net, "uuid": ident}}
    return {"open_vdd_gpu_joins": joins, "C1616_value": next(p[2] for p in children(c1616, "property")
                                                            if p[1] == "Value"),
            "straight_chord_screen": screen, "nominal_antipad_radius_mm": antipad_radius,
            "projected_DDR_antipad_screen": ddr_screen}


def edge_parameters(edge, layer, width):
    """Illustrative lower-length scenario with partial-barrel travel."""
    z = {"F.Cu": 0.0, "In2.Cu": 0.26, "In3.Cu": 1.34, "B.Cu": 1.60}
    length = math.dist(*(POINTS[p] for p in edge))
    pth = [abs(z[layer] - z[PAD_LAYERS[p]]) for p in edge if layer != PAD_LAYERS[p]]
    _, copper_um = LAYERS[layer]
    plating_area = math.pi * (0.125**2 - 0.100**2)
    return {
        "layer": layer, "width_mm": width, "chord_mm": length, "pth_travel_mm": pth,
        "R_mohm": 0.01724 * (length / (width * copper_um / 1000) + sum(pth) / plating_area),
        "L_nH": 0.35 * length + 0.8 * sum(pth),
    }


def evaluate(topology, edges, bulk_r, step, slew, ceff, hold, alpha, i_dc, dc_budget, transient_budget):
    # Constant split of the incremental current during the ramp and hold.
    # CT in the series-feed topology carries the full incremental load.
    dc = (1, 1) if topology == "via_C1616" else (1, 0)
    ac = (1 - alpha, 1) if topology == "via_C1616" else (1 - alpha, alpha)
    charge = 1000 * alpha * step * (step / (2 * slew) + hold) / ceff
    cap_series = alpha * (step * 25 + slew * 0.5)
    common = step * bulk_r + charge + cap_series
    resistances = [edges[edge]["R_mohm"] for edge in TOPOLOGIES[topology]]
    inductances = [edges[edge]["L_nH"] for edge in TOPOLOGIES[topology]]
    dc_drop = i_dc * (bulk_r + sum(k * r for k, r in zip(dc, resistances)))
    increment = [k * (step * r + slew * l) for k, r, l in zip(ac, resistances, inductances)]
    transient_drop = common + sum(increment)

    def limit(headroom, coefficient):
        return headroom / coefficient if coefficient else None

    limits = {}
    for i, edge in enumerate(TOPOLOGIES[topology]):
        other = 1 - i
        dc_headroom = dc_budget - i_dc * (bulk_r + dc[other] * resistances[other])
        transient_headroom = transient_budget - common - increment[other]
        limits[edge] = {
            "dc_R_max_mohm": limit(dc_headroom, i_dc * dc[i]),
            "transient_headroom_mV_before_this_edge": transient_headroom,
            "transient_R_max_mohm_with_trial_L": limit(transient_headroom - ac[i] * slew * inductances[i], ac[i] * step),
            "transient_L_max_nH_with_trial_R": limit(transient_headroom - ac[i] * step * resistances[i], ac[i] * slew),
        }
    return {"dc_mV": dc_drop, "incremental_envelope_mV": transient_drop, "capacitive_droop_mV": charge,
            "dc_plus_incremental_mV": dc_drop + transient_drop, "limits": limits}


def main():
    assert sha(MANIFEST) == MANIFEST_SHA
    manifest = read(MANIFEST)
    source = ROOT / manifest["board"]
    rules = source.with_suffix(".kicad_dru")
    assert '(rule "Non DDR width" (constraint track_width (min 0.2mm)))' in rules.read_text()
    parent = read(ROOT / manifest["parent_checkpoint"])
    assert sha(source) == manifest["sha256"]
    assert sha(ROOT / parent["board"]) == parent["sha256"] == manifest["parent_sha256"]
    verification = read(ROOT / manifest["verification"])
    drc = read(ROOT / manifest["drc"])
    usb = read(ROOT / manifest["usb"])
    assert verification["pcb_sha256"] == manifest["sha256"]
    assert verification["same_project_rules_and_footprint_table"]
    assert verification["same_type_severity_uuid_coordinates_in_native_drc"]
    assert len(drc["unconnected_items"]) == verification["open_joins"] == 289
    assert {item["type"] for item in drc["violations"]} == {"via_dangling"}
    assert len(drc["violations"]) == 121
    assert verification["layout_pairs"] == usb["validated_layout_pairs"] == 917
    assert verification["selector_pairs"] == usb["validated_selector_pairs"] == 4
    bulk = read(ROOT / "soc-dual-inner-bulk-geometry.json")["results"]["gpu"]["total_dc_track_mohm_at_20C"]
    with tempfile.TemporaryDirectory(prefix="phoenix-gpu-feed-") as directory:
        copy = Path(directory) / source.name
        shutil.copyfile(source, copy)
        cad = geometry(parse(copy.read_text()), drc)
        assert sha(copy) == sha(source) == manifest["sha256"]
    scenarios = {}
    for name, layers in {"outer": {"SC": "F.Cu", "CT": "B.Cu", "ST": "F.Cu"},
                         "inner": {"SC": "In2.Cu", "CT": "In3.Cu", "ST": "In2.Cu"}}.items():
        edges = {edge: edge_parameters(edge, layers[edge], 0.5) for edge in EDGES}
        results = []
        for ceff in (50, 75, 100):
            for alpha in (0.0, 0.5, 1.0):
                for step, slew, hold in ((0.1, 0.005, 0), (0.1, 0.01, 0), (0.2, 0.01, 10)):
                    inputs = dict(step=step, slew=slew, ceff=ceff, hold=hold, alpha=alpha,
                                  i_dc=0.25, dc_budget=20, transient_budget=40)
                    results.append({"inputs": inputs, **{name: evaluate(name, edges, bulk, **inputs)
                                                         for name in TOPOLOGIES}})
        scenarios[name] = {"edges": edges, "results": results}
    print(json.dumps({"manifest_sha256": MANIFEST_SHA, "pcb_sha256": manifest["sha256"],
                      "parent_pcb_sha256": parent["sha256"], "dru_sha256": sha(rules),
                      "native_saved_checks": {"open_joins": 289, "open_nets": 189, "via_dangling": 121,
                                              "layout_pairs": 917, "selector_pairs": 4},
                      "geometry": cad, "historical_bulk_proxy_mohm": bulk,
                      "scenarios": scenarios}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
