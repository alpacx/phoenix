#!/usr/bin/env python3
"""Read the frozen PCB and print mechanical screen results without saving CAD."""
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parent
sys.path.insert(0, str(MIGRATION.parent / "tools"))
from audit_mount_component_reservations import screen
from w3006_layout1_geometry import GROUND, HIGH, LOW, MARGIN, SIGNAL, xy_nm

CHECKPOINT = MIGRATION / "experiments/phy-power-parallel/layout-batch13-pwr-local.json"
REFERENCES = ("J1", "J2", "J3", "J2001", "U1", "U2", "U4", "U5", "U25", "U8001",
              "H8101", "H8102", "H8103", "H8104", "H8105", "DS1", "AE2001")


def mm(*values):
    return [round(pcb.ToMM(value), 4) for value in values]


def bounds(box):
    return mm(box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())


def xy(point):
    return mm(point.x, point.y)


def polygon(points):
    shape = pcb.SHAPE_POLY_SET()
    shape.NewOutline()
    for x, y in points:
        shape.Append(x, y)
    return shape


def edge_scan(board, outline, courtyards, reservations):
    layers = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.In4_Cu, pcb.B_Cu)
    tracks = [
        (track.GetNetname(), track.GetBoundingBox(),
         [(layer, track.GetEffectiveShape(layer)) for layer in layers if track.IsOnLayer(layer)])
        for track in board.GetTracks()
    ]
    left, top, right, bottom = outline
    clip = polygon([(pcb.FromMM(x), pcb.FromMM(y)) for x, y in
                    [(left, top), (right, top), (right, bottom), (left, bottom)]])
    fixed = {"J1", "J2", "J3", "J2001", "U1", "U2", "U8001", "U25"}
    sites = []
    examined = 0
    for edge in ("top", "bottom", "left", "right"):
        length = right - left if edge in ("top", "bottom") else bottom - top
        for step in range(math.floor((length - (HIGH - LOW)) / 0.25) + 1):
            offset = step * 0.25
            for mirror in (False, True):
                examined += 1
                ground = polygon(xy_nm(edge, offset, mirror, u, v, outline) for u, v in GROUND)
                signal = polygon(xy_nm(edge, offset, mirror, u, v, outline) for u, v in SIGNAL)
                signal.Inflate(pcb.FromMM(MARGIN), pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS, 1000)
                signal.BooleanIntersection(clip)
                box = signal.BBox()
                bodies = sorted(ref for ref, shape in courtyards.items()
                                if shape.BBox().Intersects(box) and shape.Collide(signal, 0))
                if fixed.intersection(bodies) or any(r.Outline().Collide(signal, 0) for r in reservations):
                    continue
                copper = Counter()
                for net, track_box, shapes in tracks:
                    if box.Intersects(track_box) and any(
                        (ground if layer in (pcb.In1_Cu, pcb.In4_Cu) else signal).Collide(shape, 0)
                        for layer, shape in shapes
                    ):
                        copper[net] += 1
                sites.append({
                    "edge": edge, "offset_mm": offset, "rf_face": "B.Cu" if mirror else "F.Cu",
                    "components": bodies, "track_and_via_count": sum(copper.values()),
                    "nets": sorted(copper),
                })
    fewest_bodies = min(sites, key=lambda site: (len(site["components"]), site["track_and_via_count"]))
    fewest_copper = min(sites, key=lambda site: (site["track_and_via_count"], len(site["components"])))
    return {
        "examined": examined, "eligible": len(sites), "fixed_refs": sorted(fixed),
        "clear_of_components_and_tracks_and_vias": sum(
            not site["components"] and not site["track_and_via_count"] for site in sites
        ),
        "fewest_components": fewest_bodies, "fewest_tracks_and_vias": fewest_copper,
    }


def main():
    checkpoint = json.loads(CHECKPOINT.read_text())
    path = CHECKPOINT.parent / checkpoint["board"]
    sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
    if sha256 != checkpoint["sha256"]:
        raise ValueError(f"Checkpoint SHA mismatch for {path}")
    board = pcb.LoadBoard(str(path))
    edges = [shape for shape in board.GetDrawings() if shape.GetLayer() == pcb.Edge_Cuts]
    vertices = [xy(point) for shape in edges for point in (shape.GetStart(), shape.GetEnd())]
    x, y = zip(*vertices)
    outline = [min(x), min(y), max(x), max(y)]
    assert len(edges) == 4 and len(set(map(tuple, vertices))) == 4
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    courtyards = {ref: fp.GetCourtyard(fp.GetLayer()) for ref, fp in footprints.items()}
    courtyards = {ref: shape for ref, shape in courtyards.items() if shape.OutlineCount()}
    reservations = [zone for zone in board.Zones() if zone.GetIsRuleArea()
                    and zone.GetZoneName().endswith(" mechanical reservation")]
    components = {}
    for ref in REFERENCES:
        if ref not in footprints:
            components[ref] = None
            continue
        fp = footprints[ref]
        fab_layer = pcb.B_Fab if fp.GetLayer() == pcb.B_Cu else pcb.F_Fab
        fab_shapes = [item for item in fp.GraphicalItems()
                      if isinstance(item, pcb.PCB_SHAPE) and item.GetLayer() == fab_layer]
        row = {
            "value": fp.GetValue(), "side": fp.GetLayerName(), "anchor_mm": xy(fp.GetPosition()),
            "rotation_degrees": fp.GetOrientationDegrees(),
            "courtyard_mm": bounds(courtyards[ref].BBox()), "model_count": len(fp.Models()),
            "fab_graphic_bounds_mm": [bounds(item.GetBoundingBox()) for item in fab_shapes],
        }
        if ref.startswith("H"):
            pad, = fp.Pads()
            zone, = (zone for zone in reservations if zone.GetZoneName().startswith(ref + " "))
            row.update(
                is_npth=pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH,
                drill_mm=xy(pad.GetDrillSize()),
                reservation_xy_mm=bounds(zone.GetBoundingBox()),
                reservation_layers=[board.GetLayerName(layer) for layer in zone.GetLayerSet().Seq()],
                other_pads_touching_reservation=sorted({
                    pad_fp.GetReference() for pad_fp in footprints.values() if pad_fp != fp
                    for candidate in pad_fp.Pads()
                    if zone.GetBoundingBox().Intersects(candidate.GetBoundingBox())
                    and any(
                        candidate.IsOnLayer(layer)
                        and zone.Outline().Collide(candidate.GetEffectiveShape(layer), 0)
                        for layer in zone.GetLayerSet().Seq()
                    )
                }),
            )
        components[ref] = row
    result = {
        "sha256": sha256, "outline_mm": outline,
        "nominal_thickness_mm": pcb.ToMM(board.GetDesignSettings().GetBoardThickness()),
        "components": components, "courtyard_reservation_conflicts": screen(board),
        "wi_fi_related_footprints": sorted(
            ref for ref in footprints if ref.startswith(("AE", "ANT")) or ref in {"R2001", "R2005"}
        ),
        "antenna_edge_scan": edge_scan(board, outline, courtyards, reservations),
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
