"""Measure finished in-plane copper on a private copy of the LCSC checkpoint."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import pcbnew as k


NM = 1_000_000
LAYERS = (k.F_Cu, k.In1_Cu, k.In2_Cu, k.In3_Cu, k.In4_Cu, k.B_Cu)
PAIRS = tuple(zip(LAYERS[:3], reversed(LAYERS[3:])))
BGA = ("U1", "U2", "U8001")
BOARD = (0, 0, 90, 40)
PHASES = ((0, 0), (5, 5), (5, 0), (0, 5))
CHECKPOINT = {
    "phy-joint.kicad_pcb": "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255",
    "phy-joint.kicad_pro": "f6ad15a3ffbb7ae009f7c117a4440368acbe1d75942b96ad3e1708bc51ede4bc",
    "phy-joint.kicad_dru": "035c7c3516340ec49e3dc6d5763792287975c563258b1d0aee3e9d08cc8ed17a",
    "layout-eth-cfg-ext-lcsc.json": "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe",
}


def rectangle(bounds):
    x0, y0, x1, y1 = bounds
    poly = k.SHAPE_POLY_SET()
    poly.NewOutline()
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        poly.Append(x * NM, y * NM)
    return poly


def union(polygons):
    if not polygons:
        return k.SHAPE_POLY_SET()
    while len(polygons) > 1:
        merged = []
        for i in range(0, len(polygons), 2):
            poly = polygons[i]
            if i + 1 < len(polygons):
                poly.BooleanAdd(polygons[i + 1])
            merged.append(poly)
        polygons = merged
    return polygons[0]


def intersection(poly, mask):
    clipped = k.SHAPE_POLY_SET(poly)
    clipped.BooleanIntersection(mask)
    return clipped


def mm2(poly):
    return poly.Area() / NM**2


def grid(phase):
    dx, dy = phase
    for y in range(dy - 10, BOARD[3], 10):
        for x in range(dx - 10, BOARD[2], 10):
            bounds = max(0, x), max(0, y), min(BOARD[2], x + 10), min(BOARD[3], y + 10)
            x0, y0, x1, y1 = bounds
            if x1 > x0 and y1 > y0:
                yield bounds, (x1 - x0) * (y1 - y0)


def load_inputs(folder):
    hashes = {name: hashlib.sha256((folder / name).read_bytes()).hexdigest()
              for name in CHECKPOINT}
    if hashes != CHECKPOINT:
        raise ValueError(f"Checkpoint inputs differ: {hashes}")
    return hashes


def collect(board, outline, error):
    """Union actual layer flashes, tracks, artwork and fills, then subtract bores."""
    tracks = list(board.GetTracks())
    vias = [item for item in tracks if isinstance(item, k.PCB_VIA)]
    footprints = list(board.GetFootprints())
    pads = [(fp.GetReference(), pad) for fp in footprints for pad in fp.Pads()]
    graphics = list(board.GetDrawings()) + [obj for fp in footprints for obj in fp.GraphicalItems()]
    zones = list(board.Zones()) + [zone for fp in footprints for zone in fp.Zones()]
    fills = [z for z in zones if not z.GetIsRuleArea()]
    if not all(z.IsFilled() for z in fills):
        raise ValueError("Missing copper zone fill")
    if any(v.GetViaType() != k.VIATYPE_THROUGH for v in vias):
        raise ValueError("Drill model requires through vias")

    holes = []
    drilled_pads = [pad for _, pad in pads if pad.GetDrillSize().x]
    for item in vias + drilled_pads:
        hole = k.SHAPE_POLY_SET()
        item.GetEffectiveHoleShape().TransformToPolygon(hole, error, k.ERROR_OUTSIDE)
        holes.append(hole)
    bores = union(holes)
    surfaces, lands = {}, {}
    for layer in LAYERS:
        shapes = []
        layer_pads = []

        def add(item):
            shape = k.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(shape, layer, 0, error, k.ERROR_INSIDE)
            if shape.OutlineCount():
                shapes.append(shape)
            return shape

        for item in tracks:
            if item.IsOnLayer(layer) and (not isinstance(item, k.PCB_VIA) or item.FlashLayer(layer)):
                add(item)
        for ref, pad in pads:
            if pad.IsOnLayer(layer) and pad.FlashLayer(layer):
                shape = add(pad)
                if shape.OutlineCount():
                    layer_pads.append((ref, pad.GetNumber(), shape.BBox(), shape))
        for graphic in graphics:
            if graphic.IsOnLayer(layer):
                add(graphic)
        for zone in fills:
            if zone.IsOnLayer(layer):
                shapes.append(k.SHAPE_POLY_SET(zone.GetFilledPolysList(layer)))
        # union mutates its inputs. Keep each original pad polygon for attribution.
        surfaces[layer] = intersection(union([k.SHAPE_POLY_SET(s) for s in shapes]), outline)
        surfaces[layer].BooleanSubtract(bores)
        lands[layer] = layer_pads

    inventory = {ref: {
        "pads_on_footprint": sum(name == ref for name, _ in pads),
        "flashes_per_layer": {board.GetLayerName(layer): sum(name == ref for name, *_ in lands[layer])
                              for layer in LAYERS},
    } for ref in BGA}
    assert [inventory[ref]["pads_on_footprint"] for ref in BGA] == [478, 200, 153]
    assert [inventory[ref]["flashes_per_layer"][face]
            for ref, face in zip(BGA, ("F.Cu", "F.Cu", "B.Cu"))] == [478, 200, 153]
    return surfaces, lands, bores, inventory, {"vias": len(vias), "drilled_pads": len(drilled_pads),
                                               "filled_zones": len(fills)}


def measure(board, outline, error):
    surfaces, lands, bores, inventory, objects = collect(board, outline, error)
    names = {layer: board.GetLayerName(layer) for layer in LAYERS}
    totals = {names[layer]: mm2(poly) for layer, poly in surfaces.items()}
    phases = {}
    for phase in PHASES:
        windows = []
        partition = Counter()
        for bounds, area in grid(phase):
            mask = rectangle(bounds)
            copper = {names[layer]: mm2(intersection(poly, mask)) for layer, poly in surfaces.items()}
            partition.update(copper)
            windows.append({"xyxy_mm": bounds, "area_mm2": area, "copper_mm2": copper})
        assert sum(row["area_mm2"] for row in windows) == mm2(outline)
        residual = {layer: partition[layer] - total for layer, total in totals.items()}
        assert max(map(abs, residual.values())) <= 0.1
        limits = {}
        for a, b in PAIRS:
            def delta(row):
                copper = row["copper_mm2"]
                return 100 * (copper[names[a]] - copper[names[b]]) / row["area_mm2"]

            def limit(candidates):
                row = max(candidates, key=lambda row: abs(delta(row)))
                return {"xyxy_mm": row["xyxy_mm"], "area_mm2": row["area_mm2"],
                        "delta_pp_signed": delta(row),
                        "fractions_pct": {names[layer]: 100 * row["copper_mm2"][names[layer]]
                                          / row["area_mm2"] for layer in (a, b)}}

            peak = limit(row for row in windows if row["area_mm2"] == 100)
            edge = [row for row in windows if row["area_mm2"] < 100]
            limits[f"{names[a]} / {names[b]}"] = {"full": peak, "clipped": limit(edge) if edge else None}
        phases[str(phase)] = {"partition_error_mm2": residual, "limits": limits, "windows": windows}
    return totals, phases, inventory, objects, lands, bores


def attribute(board, phases, lands, bores):
    """List physical pad lands intersecting the limiting windows on each layer."""
    names = {board.GetLayerName(layer): layer for layer in LAYERS}
    for phase in phases.values():
        for pair, limits in phase["limits"].items():
            for peak in (entry for entry in limits.values() if entry):
                mask = rectangle(peak["xyxy_mm"])
                mask.BooleanSubtract(bores)
                bounds = mask.BBox()
                peak["pads"] = {}
                for name in pair.split(" / "):
                    identifiers = {f"{ref}.{number}" for ref, number, bbox, shape in lands[names[name]]
                                   if bbox.Intersects(bounds) and mm2(intersection(shape, mask)) > 0}
                    peak["pads"][name] = sorted(identifiers)


def check_layout_pairs(board, pairs):
    pads = {}
    for pair in pairs:
        for key in pair:
            if key not in pads:
                ref, number = key.split(".", 1)
                pads[key] = board.FindFootprintByReference(ref).FindPadByNumber(number)
    groups = {}
    connectivity = board.GetConnectivity()
    for first, second in pairs:
        if first not in groups:
            groups[first] = {item.m_Uuid.AsString()
                             for item in connectivity.GetConnectedItems(pads[first])}
        assert pads[second].m_Uuid.AsString() in groups[first], (first, second)
    return len(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("copy", type=Path, help="private folder containing the four checkpoint inputs")
    parser.add_argument("--curve-nm", type=int, default=100)
    parser.add_argument("--refill", action="store_true", help="recompute zone fill in memory")
    parser.add_argument("--connectivity-only", action="store_true")
    args = parser.parse_args()
    hashes = load_inputs(args.copy)
    board = k.LoadBoard(str(args.copy / "phy-joint.kicad_pcb"))
    outline = k.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outline, False)
    expected = rectangle(BOARD)
    expected.BooleanXor(outline)
    assert mm2(expected) == 0 and board.GetCopperLayerCount() == len(LAYERS)
    board.BuildConnectivity()
    if args.refill:
        assert k.ZONE_FILLER(board).Fill(board.Zones())
        board.BuildConnectivity()
    manifest = json.loads((args.copy / "layout-eth-cfg-ext-lcsc.json").read_text())
    if args.connectivity_only:
        checked = check_layout_pairs(board, manifest["verified_pairs"])
        assert load_inputs(args.copy) == hashes
        print(json.dumps({"refill": args.refill, "verified_layout_pairs": checked}))
        return
    totals, phases, inventory, objects, lands, bores = measure(board, outline, args.curve_nm)
    attribute(board, phases, lands, bores)
    assert load_inputs(args.copy) == hashes
    output = {"inputs_sha256": hashes, "kicad": k.Version(), "curve_nm": args.curve_nm,
              "refill": args.refill, "edge_cuts_xyxy_mm": BOARD, "objects": objects, "bga": inventory,
              "totals_mm2": totals, "totals_pct": {layer: 100 * area / mm2(outline)
                                                 for layer, area in totals.items()},
              "phases": phases, "checkpoint_open_joins": manifest["remaining_minimum_joins"],
              "closed_joins": 0}
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
