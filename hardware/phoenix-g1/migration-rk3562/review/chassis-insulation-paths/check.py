#!/usr/bin/env python3
"""Read-only, nominal PCB path witnesses and conditional tolerance bounds."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys
import tempfile

REVIEW = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REVIEW / folder) for folder in ("gnd-chassis-audit", "gnd-chassis-p10")]
from audit_chassis import compile_pad, distance_to_line, signed_zone_distance
import screen_p10 as cad

EXPECTED = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
WINDOW = (68, 90, 9, 30)
STACKS = {"3313": 0.0994, "7628": 0.2104}


def within_window(start, end, radius):
    x0, x1, y0, y1 = WINDOW
    return (min(start[0], end[0]) - radius <= x1 and max(start[0], end[0]) + radius >= x0
            and min(start[1], end[1]) - radius <= y1 and max(start[1], end[1]) + radius >= y0)


def nearest(start, end, radius, objects, holes=False):
    candidates = []
    for a, b, r, label, net, is_hole in objects:
        if net == "CHASSIS" or is_hole != holes or not within_window(a, b, r):
            continue
        gap = cad.segment_distance(start, end, a, b) - radius - r
        candidates.append(dict(gap_mm=gap, object=label, net=net, axis_xy=[a, b]))
    return min(candidates, key=lambda row: row["gap_mm"])


def pcb_path():
    root = REVIEW.parent / "experiments" / "phy-power-parallel"
    manifest = json.loads((root / "layout-eth-cfg-ext-lcsc.json").read_text())
    source = root / manifest["board"]
    with tempfile.TemporaryDirectory(prefix="chassis-insulation-") as directory:
        private = Path(directory) / source.name
        shutil.copyfile(source, private)
        data = private.read_bytes()
    assert hashlib.sha256(data).hexdigest() == manifest["sha256"] == EXPECTED
    return manifest, cad.tree(data.decode())


def main():
    manifest, board = pcb_path()
    cad.BOUNDS = WINDOW
    objects = cad.obstacles(board)
    j2 = next(fp for fp in cad.children(board, "footprint") if cad.prop(fp, "Reference") == "J2")
    pads = {}
    for pad in cad.children(j2, "pad"):
        name = pad[1] or "NPTH"
        row = compile_pad(j2, pad)
        row["mask_margin_override"] = cad.scalar(pad, "solder_mask_margin")
        pads[name if name != "NPTH" else f"NPTH@{row['pos']}"] = row
    planes = {}
    for zone in cad.children(board, "zone"):
        for poly in cad.children(zone, "filled_polygon"):
            assert cad.scalar(zone, "net") == "GND"
            layer = cad.scalar(poly, "layer")
            points = [tuple(map(float, xy[1:])) for xy in cad.item(poly, "pts")]
            planes.setdefault(layer, []).append((cad.scalar(zone, "uuid"), points))
    assert set(planes) == {"In1.Cu", "In4.Cu"}

    edges = [dict(uuid=cad.scalar(row, "uuid"), start=cad.point(row, "start"),
                  end=cad.point(row, "end"))
             for row in cad.children(board, "gr_line") if cad.scalar(row, "layer") == "Edge.Cuts"]
    assert len(edges) == 4
    chassis = {name: row for name, row in pads.items() if row["net"] == "CHASSIS"}
    assert set(chassis) == {"P10", "SHIELD0", "SHIELD1"}
    witnesses = {}
    for name, pad in chassis.items():
        xy = pad["pos"]
        radius = pad["size"][0] / 2
        witnesses[name] = {
            "foreign_copper_by_layer": {layer: nearest(xy, xy, radius, objects[layer])
                                        for layer in cad.LAYERS},
            "other_bore": nearest(xy, xy, radius, objects["F.Cu"], holes=True),
            "NPTH_J2": min(
                (dict(gap_mm=math.dist(xy, candidate["pos"]) - radius - float(candidate["drill"]) / 2,
                      xy=candidate["pos"], uuid=candidate["uuid"])
                 for candidate in pads.values() if candidate["kind"] == "np_thru_hole"),
                key=lambda row: row["gap_mm"]),
            "edge": min(
                (dict(gap_mm=distance_to_line(xy, row["start"], row["end"])[0] - radius,
                      xy=distance_to_line(xy, row["start"], row["end"])[1], uuid=row["uuid"])
                 for row in edges), key=lambda row: row["gap_mm"]),
            "GND_antipad": {},
        }
        for layer, polygons in planes.items():
            (gap, point), uuid = min((signed_zone_distance(xy, polygon), uuid)
                                     for uuid, polygon in polygons)
            witnesses[name]["GND_antipad"][layer] = dict(gap_mm=gap-radius, xy=point, uuid=uuid)

    start, end = chassis["P10"]["pos"], chassis["SHIELD0"]["pos"]
    midpoint = tuple((a+b)/2 for a, b in zip(start, end))
    path = dict(uuid="6bc68fe4-e283-54a9-b34f-20f3f3868d60", width_mm=0.4,
                layer="F.Cu", start=start, end=end, length_mm=math.dist(start, end),
                foreign_copper_by_layer={layer: nearest(start, end, 0.2, objects[layer])
                                         for layer in cad.LAYERS},
                projection={})
    for layer, polygons in planes.items():
        (gap, _), uuid = min((signed_zone_distance(midpoint, polygon), uuid)
                             for uuid, polygon in polygons)
        assert gap < 0
        path["projection"][layer] = dict(xy=midpoint, signed_gap_mm=gap, uuid=uuid)
    inherited_solid = min(row["gap_mm"] for pad in witnesses.values()
                          for row in pad["GND_antipad"].values())
    lateral = (0.680052, 0.225001)
    exposed = []
    for name, pad in chassis.items():
        for other_name, other in pads.items():
            if other["kind"] != "thru_hole" or other["net"] == "CHASSIS":
                continue
            radius = other["size"][0] / 2 if other["shape"] == "circle" else math.hypot(*other["size"]) / 2
            exposed.append(dict(first=name, second=other_name,
                                first_xy=pad["pos"], second_xy=other["pos"],
                                gap_mm=math.dist(pad["pos"], other["pos"]) - pad["size"][0]/2 - radius))
    mask_witness = min(exposed, key=lambda row: row["gap_mm"])
    npth_ligament = min(pad["NPTH_J2"]["gap_mm"] for pad in witnesses.values())
    edge_ligament = min(pad["edge"]["gap_mm"] for pad in witnesses.values())
    output = dict(
        board=manifest["board"], sha256=EXPECTED, window_mm=WINDOW,
        layers=cad.LAYERS, mask_layers=["F.Mask", "B.Mask"],
        board_mask_margin=cad.scalar(next(iter(cad.children(board, "setup"))), "pad_to_mask_clearance"),
        uncertainty=dict(assembled_air_lower_bound_mm=0, assembled_surface_lower_bound_mm=0,
                         solid_lower_bound_without_layer_spec_mm=0),
        edges=edges, J2=pads, inherited_witnesses=witnesses, P10_SHIELD0=path,
        documented_added_route_lateral_mm=dict(one_tab=lateral[0], two_tabs=lateral[1]),
        lateral_sensitivity_mm=[
            dict(common_cap_mm=cap, effective_one_tab_mm=min(cap, lateral[0]),
                 effective_two_tabs_mm=min(cap, lateral[1]))
            for cap in (0, 0.225001, 0.2305, 0.680052, 1)],
        mask_J2_opening_pair=mask_witness,
        milling_sensitivity_mm=[
            dict(radial_loss_mm=loss, chassis_to_edge_ligament_mm=max(0, edge_ligament-loss),
                 chassis_to_NPTH_ligament_mm=max(0, npth_ligament-loss))
            for loss in (0, 0.05, 0.1, 0.25)],
        pose_sensitivity_mm=[
            dict(radial_displacement_mm=loss,
                 hypothetical_inset_inside_J2_opening_pair_mm=max(0, mask_witness["gap_mm"]-loss))
            for loss in (0, 0.025, 0.075, 0.25)],
        dielectric_sensitivity=[
            dict(stack=stack, outer_gap_mm=gap, loss_fraction=loss,
                 P10_route_to_In1_mm=gap*(1-loss),
                 inherited_antipad_witness_mm=inherited_solid,
                 combined_antipad_and_vertical_witness_mm=min(inherited_solid, gap*(1-loss)))
            for stack, gap in STACKS.items() for loss in (0, 0.10, 0.20)],
    )
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
