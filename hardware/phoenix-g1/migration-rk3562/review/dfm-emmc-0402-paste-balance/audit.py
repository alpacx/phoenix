"""Stencil and local copper conductance audit, with KiCad 10.0.7 pcbnew."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
import re
from pathlib import Path

import pcbnew as k

NM = 1_000_000
REFS = ("C8007", "C8005", "C8006", "C8004", "C8002")
HASHES = {
    "phy-joint.kicad_pcb": "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255",
    "phy-joint.kicad_pro": "f6ad15a3ffbb7ae009f7c117a4440368acbe1d75942b96ad3e1708bc51ede4bc",
    "phy-joint.kicad_dru": "035c7c3516340ec49e3dc6d5763792287975c563258b1d0aee3e9d08cc8ed17a",
    "layout-eth-cfg-ext-lcsc.json": "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe",
}
WINDOW = (43, 2, 48, 13)
THICKNESSES = (0.080, 0.100, 0.110, 0.120, 0.125, 0.150)
OFFSETS = (0, 25, 50, 75)
# Pitch in µm, half-width of the local B.Cu sink in mm, outer/inner foil
# and barrel plating in mm, In4/In1 depth from B.Cu in mm.
THERMAL = {
    "nominal": (40, 1.40, 0.035, 0.018, 0.020, 0.20, 1.40),
    "fine_grid": (25, 1.40, 0.035, 0.018, 0.020, 0.20, 1.40),
    "near_sink": (40, 1.20, 0.035, 0.018, 0.020, 0.20, 1.40),
    "strong_plane": (40, 1.40, 0.025, 0.035, 0.025, 0.15, 1.45),
    "weak_plane": (40, 1.40, 0.050, 0.012, 0.015, 0.30, 1.30),
    "lateral_only": (40, 1.40, 0.035, 0.018, 0, 0.20, 1.40),
}


def checked_hashes(folder):
    observed = {name: hashlib.sha256((folder / name).read_bytes()).hexdigest()
                for name in HASHES}
    assert observed == HASHES, observed
    return observed


def shape(obj, layer):
    poly = k.SHAPE_POLY_SET()
    obj.TransformShapeToPolygon(poly, layer, 0, 100, k.ERROR_INSIDE)
    return poly


def intersection(first, second):
    poly = k.SHAPE_POLY_SET(first)
    poly.BooleanIntersection(second)
    return poly


def area(poly):
    return poly.Area() / NM**2


def vector_mm(x, y):
    return k.VECTOR2I(round(x * NM), round(y * NM))


def aperture(nominal, center, scale, dx, dy):
    if scale == 1:
        poly = k.SHAPE_POLY_SET(nominal)
        poly.Move(k.VECTOR2I(dx * 1000, dy * 1000))
        return poly
    poly = k.SHAPE_POLY_SET()
    poly.NewOutline()
    for point in nominal.Outline(0).CPoints():
        poly.Append(round(center.x + scale * (point.x - center.x)) + dx * 1000,
                    round(center.y + scale * (point.y - center.y)) + dy * 1000)
    return poly


def stencil(pad, holes):
    assert all(pad.IsOnLayer(layer) for layer in (k.B_Cu, k.B_Mask, k.B_Paste))
    margin = pad.GetSolderPasteMargin(k.B_Paste)
    assert margin.x == margin.y == pad.GetSolderMaskExpansion(k.B_Mask) == 0
    land = shape(pad, k.B_Cu)
    mask = shape(pad, k.B_Mask)
    paste = shape(pad, k.B_Paste)
    assert land.OutlineCount() == mask.OutlineCount() == paste.OutlineCount() == 1
    useful = intersection(land, mask)
    for bore in holes:
        if bore.BBox().Intersects(useful.BBox()):
            useful.BooleanSubtract(bore)
    center = pad.GetPosition()
    variants = {}
    for factor in (1, 0.97, 0.95, 0.90):
        opening = aperture(paste, center, factor, 0, 0)
        opening_area = area(opening)
        perimeter = opening.Outline(0).Length() / NM
        registration = {}
        for offset in OFFSETS:
            samples = []
            for dx, dy in itertools.product(sorted({-offset, 0, offset}), repeat=2):
                moved = aperture(paste, center, factor, dx, dy)
                samples.append({"dx_um": dx, "dy_um": dy,
                                "useful_mm2": area(intersection(moved, useful))})
            worst = min(sample["useful_mm2"] for sample in samples)
            registration[offset] = {
                "minimum_coverage": worst / area(paste),
                "worst_offsets_um": [[p["dx_um"], p["dy_um"]] for p in samples
                                     if abs(p["useful_mm2"] - worst) < 1e-8],
                "minimum_useful_volume_mm3": {t: worst * t for t in THICKNESSES},
            }
        variants[str(factor)] = {
            "opening_mm2": opening_area, "perimeter_mm": perimeter,
            "nominal_volume_mm3": {t: opening_area * t for t in THICKNESSES},
            "area_ratio": {t: opening_area / (perimeter * t) for t in THICKNESSES},
            "max_thickness_at_area_ratio_0.66_mm": opening_area / (perimeter * 0.66),
            "registration": registration,
            "passes_at_0.100_mm_and_50_um_xy": (
                opening_area / (perimeter * 0.100) >= 0.66
                and registration[50]["minimum_coverage"] >= 0.80),
        }
    return {"xy_mm": [center.x / NM, center.y / NM], "net": pad.GetNetname(),
            "land_mm2": area(land), "mask_mm2": area(mask), "paste_mm2": area(paste),
            "variants": variants}


def window_box(x, y, radius):
    return k.BOX2I(k.VECTOR2I(x - radius, y - radius), k.VECTOR2I(2 * radius, 2 * radius))


def local_copper(pad, items, holes, radius):
    center = pad.GetPosition()
    box = window_box(center.x, center.y, radius)
    copper = k.SHAPE_POLY_SET()
    for item in items[pad.GetNetCode()]:
        if item.BBox().Intersects(box):
            copper.BooleanAdd(item)
    for hole in holes:
        if hole.BBox().Intersects(box):
            copper.BooleanSubtract(hole)
    return copper


def plane_paths(via, fills):
    """Measure finished annulus intersecting each same-net saved plane."""
    data = {}
    for layer, zone in fills.items():
        ring = shape(via, layer)
        hole = k.SHAPE_POLY_SET()
        via.GetEffectiveHoleShape().TransformToPolygon(hole, 100, k.ERROR_OUTSIDE)
        ring.BooleanSubtract(hole)
        contact = 0.0
        if via.GetNetCode() == zone.GetNetCode() and via.FlashLayer(layer):
            contact = area(intersection(ring, zone.GetFilledPolysList(layer)))
        data[layer] = min(1.0, contact / area(ring)) if area(ring) > 0 else 0
    return data


def shunt(via, contacts, foil, plating, near, far):
    if not plating or not any(contacts.values()):
        return 0
    drill = via.GetDrillValue() / NM
    diameter = via.GetWidth(k.B_Cu) / NM
    # k=0.385 W/(mm K). Common barrel precedes the two plane branches.
    barrel = 0.385 * math.pi * (drill + plating) * plating
    branches = []
    for layer, depth in ((k.In4_Cu, near), (k.In1_Cu, far)):
        fraction = contacts[layer]
        if fraction:
            spreading = math.log(2 / (diameter / 2)) / (2 * math.pi * 0.385 * foil * fraction)
            branches.append(1 / (spreading + (depth - near) / barrel))
    return 1 / (near / barrel + 1 / sum(branches))


def solve(edges, source, sink, leaks, sheet):
    """Unit temperature on land, zero at B.Cu boundary and plane sinks."""
    neighbors = {cell: [] for cell in edges if cell not in source and cell not in sink}
    conductance = {cell: len(edges[cell]) * sheet + leaks.get(cell, 0) for cell in neighbors}
    rhs = {cell: sheet * sum(other in source for other in edges[cell]) for cell in neighbors}
    for cell in neighbors:
        neighbors[cell] = [other for other in edges[cell] if other in neighbors]
    # Jacobi-preconditioned conjugate gradients on the conductance matrix.
    x = dict.fromkeys(neighbors, 0.0)
    residual = rhs.copy()
    direction = {cell: rhs[cell] / conductance[cell] for cell in neighbors}
    dot = sum(rhs[cell] * direction[cell] for cell in neighbors)
    for _ in range(2500):
        if dot < 1e-23:
            break
        product = {cell: conductance[cell] * direction[cell]
                   - sheet * sum(direction[other] for other in neighbors[cell]) for cell in neighbors}
        alpha = dot / sum(direction[cell] * product[cell] for cell in neighbors)
        for cell in neighbors:
            x[cell] += alpha * direction[cell]
            residual[cell] -= alpha * product[cell]
        new_dot = sum(residual[cell] ** 2 / conductance[cell] for cell in neighbors)
        for cell in neighbors:
            direction[cell] = residual[cell] / conductance[cell] + new_dot / dot * direction[cell]
        dot = new_dot
    else:
        raise ValueError("Thermal solver did not converge")
    flux = sum(leaks.get(cell, 0) + sheet * sum(1 - x.get(other, 0)
               for other in edges[cell] if other not in source) for cell in source)
    outlet = sum(leaks.get(cell, 0) * (1 if cell in source else x.get(cell, 0))
                 for cell in leaks)
    outlet += sheet * sum(1 if other in source else x.get(other, 0)
                          for cell in sink for other in edges[cell] if other not in sink)
    assert abs(flux - outlet) < 1e-8, (flux, outlet)
    return 0.0 if abs(flux) < 1e-10 else flux


def thermal(pad, copper, vias, parameters):
    pitch_um, half_width, outer, inner, plating, near, far = parameters
    pitch = pitch_um * 1000
    radius = round(half_width * NM / pitch)
    center = pad.GetPosition()
    land = shape(pad, k.B_Cu)
    cells, source = {}, set()
    for i, j in itertools.product(range(-radius, radius + 1), repeat=2):
        point = k.VECTOR2I(center.x + i * pitch, center.y + j * pitch)
        if WINDOW[0] * NM <= point.x <= WINDOW[2] * NM and WINDOW[1] * NM <= point.y <= WINDOW[3] * NM:
            if copper.Contains(point):
                cells[i, j] = point
                if land.Contains(point):
                    source.add((i, j))
    # Restrict to the source component in the raster and impose a local sink.
    edges = {}
    reached = set(source)
    pending = sorted(source)
    for i, j in pending:
        neighbors = [(i + di, j + dj) for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1))
                     if (i + di, j + dj) in cells]
        edges[i, j] = neighbors
        for other in neighbors:
            if other not in reached:
                reached.add(other)
                pending.append(other)
    sink = {cell for cell in reached if max(map(abs, cell)) == radius}
    leaks = {}
    reached_vias = []
    for via, contacts, annulus in vias:
        if via.GetNetCode() != pad.GetNetCode() or not annulus.BBox().Intersects(
                window_box(center.x, center.y, radius * pitch)):
            continue
        nodes = [cell for cell in edges if annulus.Contains(cells[cell])]
        if nodes:
            reached_vias.append(via.m_Uuid.AsString())
            path_g = shunt(via, contacts, inner, plating, near, far)
            for cell in nodes:
                leaks[cell] = leaks.get(cell, 0) + path_g / len(nodes)
    return {"conductance_mW_K": 1000 * solve(edges, source, sink, leaks, 0.385 * outer),
            "reachable_vias": sorted(reached_vias)}


def verify_pairs(board, pairs):
    connectivity = board.GetConnectivity()
    groups = {}
    for first, second in pairs:
        def find(key):
            ref, number = key.split(".", 1)
            return board.FindFootprintByReference(ref).FindPadByNumber(number)
        if first not in groups:
            groups[first] = {item.m_Uuid.AsString()
                             for item in connectivity.GetConnectedItems(find(first))}
        assert find(second).m_Uuid.AsString() in groups[first], (first, second)
    return len(pairs)


def signatures(rows):
    return Counter((row["type"], row["severity"],
                    tuple(sorted((item["uuid"], item["pos"]["x"], item["pos"]["y"])
                                 for item in row["items"]))) for row in rows)



def cam_check(folder, components, via_records):
    """Check nominal flashes and drills against the private KiCad CAM exports."""
    expected = {(round(pad["xy_mm"][0] * NM), -round(pad["xy_mm"][1] * NM)): pad
                for component in components.values() for pad in (component["1"], component["2"])}
    counts = {}
    cam = folder / "cam"
    for filename in ("phy-joint-B_Paste.gbp", "phy-joint-B_Mask.gbs", "phy-joint-B_Cu.gbl"):
        text = (cam / filename).read_text()
        assert "%FSLAX46Y46*%" in text and "%MOMM*%" in text
        definitions, flashes = {}, {}
        tool = None
        for line in text.splitlines():
            if match := re.fullmatch(r"%ADD(\d+)RoundRect,([\d.X-]+)\*%", line):
                definitions[match[1]] = [float(v) for v in match[2].split("X")]
            elif match := re.fullmatch(r"D(\d+)\*", line):
                tool = match[1]
            elif match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
                point = (int(match[1]), int(match[2]))
                if point in expected and tool in definitions:
                    flashes[point] = definitions[tool]
        assert set(flashes) == set(expected), filename
        for point, values in flashes.items():
            r, *corners, rotation = values
            assert rotation == 0
            width = max(corners[::2]) - min(corners[::2]) + 2 * r
            height = max(corners[1::2]) - min(corners[1::2]) + 2 * r
            analytic_area = width * height - (4 - math.pi) * r**2
            assert abs(analytic_area - expected[point]["paste_mm2"]) < 0.00006, (filename, point)
        counts[filename] = len(flashes)
    drill = (cam / "phy-joint-PTH.drl").read_text()
    assert "METRIC" in drill and "absolute / metric / decimal" in drill
    tools, hits = {}, {}
    active = None
    for line in drill.splitlines():
        if match := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            tools[match[1]] = float(match[2])
        elif match := re.fullmatch(r"T(\d+)", line):
            active = match[1]
        elif match := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line):
            hits[float(match[1]), -float(match[2])] = tools[active]
    for via in via_records.values():
        assert hits[tuple(via["xy_mm"])] == via["drill_mm"], via
    for layer, suffix in (("In1", "g1"), ("In4", "g4")):
        gerber = (cam / f"phy-joint-{layer}_Cu.{suffix}").read_text()
        assert "G36*" in gerber and "TF.FileFunction,Copper" in gerber
    return {"matching_flashes": counts, "matching_reached_pth": len(via_records)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("copy", type=Path)
    args = parser.parse_args()
    folder = args.copy
    hashes = checked_hashes(folder)
    board = k.LoadBoard(str(folder / "phy-joint.kicad_pcb"))
    assert board.GetCopperLayerCount() == 6 and board.GetDesignSettings().GetBoardThickness() == 1600000
    board.BuildConnectivity()
    pads = [pad for fp in board.GetFootprints() for pad in fp.Pads()]
    tracks = list(board.GetTracks())
    box = window_box(45500000, 7500000, 5800000)
    copper = {}
    holes, local_vias = [], []
    fills = {layer: next(zone for zone in board.Zones() if not zone.GetIsRuleArea()
                         and zone.IsOnLayer(layer)) for layer in (k.In4_Cu, k.In1_Cu)}
    assert all(zone.IsFilled() for zone in fills.values())
    for item in pads + tracks:
        if not item.GetBoundingBox().Intersects(box):
            continue
        via = isinstance(item, k.PCB_VIA)
        drilled = via or (isinstance(item, k.PAD) and item.GetDrillSize().x)
        bore = None
        if drilled:
            bore = k.SHAPE_POLY_SET()
            item.GetEffectiveHoleShape().TransformToPolygon(bore, 100, k.ERROR_OUTSIDE)
            holes.append(bore)
        if not item.IsOnLayer(k.B_Cu) or (via and not item.FlashLayer(k.B_Cu)):
            continue
        poly = shape(item, k.B_Cu)
        copper.setdefault(item.GetNetCode(), []).append(poly)
        if via and item.GetNetname() in ("GND", "EMMC_IO_1V8", "EMMC_3V3"):
            assert item.GetViaType() == k.VIATYPE_THROUGH
            contacts = plane_paths(item, fills)
            annulus = k.SHAPE_POLY_SET(poly)
            annulus.BooleanSubtract(bore)
            local_vias.append((item, contacts, annulus))
    results = {}
    for ref in REFS:
        component = {}
        for number in ("1", "2"):
            pad = board.FindFootprintByReference(ref).FindPadByNumber(number)
            data = stencil(pad, holes)
            local = local_copper(pad, copper, holes, 1500000)
            data["thermal"] = {name: thermal(pad, local, local_vias, inputs)
                               for name, inputs in THERMAL.items()}
            component[number] = data
        ratios = {}
        for name in THERMAL:
            first = component["1"]["thermal"][name]["conductance_mW_K"]
            second = component["2"]["thermal"][name]["conductance_mW_K"]
            ratios[name] = first / second if second else None
        component["thermal_ratio_G1_over_G2"] = ratios
        results[ref] = component
    manifest = json.loads((folder / "layout-eth-cfg-ext-lcsc.json").read_text())
    reference = json.loads((folder / "drc.json").read_text())
    native = json.loads((folder / "native-drc.json").read_text())
    assert signatures(reference["violations"]) == signatures(native["violations"])
    open_counts = []
    for report in (reference, native):
        counts = Counter()
        for row in report["unconnected_items"]:
            nets = {re.search(r"\[(.*)\]", item["description"])[1] for item in row["items"]}
            assert len(nets) == 1
            counts.update(nets)
        open_counts.append(counts)
    assert open_counts[0] == open_counts[1]
    assert len(open_counts[1]) == manifest["open_nets"]
    usb = json.loads((folder / "usb.json").read_text())
    assert usb["layout_sha256"] == hashes["phy-joint.kicad_pcb"]
    pair_count = verify_pairs(board, manifest["verified_pairs"])
    # Rebuild the saved plane fill in memory, then repeat continuity and via contacts.
    assert k.ZONE_FILLER(board).Fill(board.Zones())
    board.BuildConnectivity()
    assert verify_pairs(board, manifest["verified_pairs"]) == pair_count
    for via, contacts, _ in local_vias:
        assert plane_paths(via, fills) == contacts, via.m_Uuid.AsString()
    assert checked_hashes(folder) == hashes
    used = {identifier for component in results.values() for number in ("1", "2")
            for scenario in component[number]["thermal"].values() for identifier in scenario["reachable_vias"]}
    via_records = {}
    for via, contacts, _ in local_vias:
        identifier = via.m_Uuid.AsString()
        if identifier in used:
            via_records[identifier] = {
                "net": via.GetNetname(), "xy_mm": [via.GetPosition().x / NM, via.GetPosition().y / NM],
                "diameter_mm": via.GetWidth(k.B_Cu) / NM, "drill_mm": via.GetDrillValue() / NM,
                "plane_annulus_fraction": {board.GetLayerName(layer): fraction
                                           for layer, fraction in contacts.items()},
            }
    print(json.dumps({"hashes": hashes, "kicad": k.Version(), "window_xyxy_mm": WINDOW,
                      "verified_pairs": pair_count, "verified_refilled_pairs": pair_count,
                      "refilled_plane_contacts_match": True, "open_counts_per_net_match": True,
                      "saved_usb_pairs": usb["validated_selector_pairs"],
                      "drc_signatures": len(native["violations"]), "open_joins": len(native["unconnected_items"]),
                      "open_nets": manifest["open_nets"], "new_joins": 0,
                      "thermal_parameters": THERMAL, "reached_pth": via_records,
                      "cam_checks": cam_check(folder, results, via_records), "components": results},
                     indent=2))


if __name__ == "__main__":
    main()
