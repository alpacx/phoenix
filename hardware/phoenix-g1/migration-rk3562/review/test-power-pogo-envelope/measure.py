#!/usr/bin/env python3
"""Measure a rear pogo fixture on the reserved LCSC checkpoint with KiCad 10."""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys

import pcbnew as pcb

TARGETS = {
    "TP1": (42.0, 26.5, "GND"),
    "TP3": (45.0, 34.0, "+5V_MAIN"),
    "TP4": (55.5, 38.5, "+3V3_SYS"),
    "TP6": (33.4, 37.4, "+3V3_IO"),
}
ERROR_MM = 0.001
OFFSET = 0.25
BOARD_SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
MANIFEST_SHA = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xy(point):
    return pcb.ToMM(point.x), pcb.ToMM(point.y)


def uid(item):
    return item.m_Uuid.AsString()


def segment_distance(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length_sq = dx * dx + dy * dy
    if not length_sq:
        return math.dist(point, start)
    t = max(0, min(1, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length_sq))
    return math.dist(point, (start[0] + t * dx, start[1] + t * dy))


def boundary_distance(poly, point):
    center = xy(point)
    distances = []
    for index in range(poly.OutlineCount()):
        rings = [poly.COutline(index)]
        rings.extend(poly.CHole(index, hole) for hole in range(poly.HoleCount(index)))
        for ring in rings:
            vertices = [xy(ring.CPoint(i)) for i in range(ring.PointCount())]
            distances.extend(
                segment_distance(center, a, b)
                for a, b in zip(vertices, vertices[1:] + vertices[:1])
            )
    return min(distances)


def polygon(item, layer, expansion=0):
    poly = pcb.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(
        poly, layer, expansion, pcb.FromMM(ERROR_MM), pcb.ERROR_OUTSIDE
    )
    return poly


def add_polygon(obstacles, kind, label, item, shape):
    if shape.OutlineCount():
        obstacles[kind].append((label, uid(item), xy(item.GetPosition()), shape))


def read_drills(path):
    tools = {}
    holes = []
    tool = None
    coords = r"X(-?[\d.]+)Y(-?[\d.]+)"
    for line in path.read_text().splitlines():
        if match := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            tools[match[1]] = float(match[2])
        elif match := re.fullmatch(r"T(\d+)", line):
            tool = match[1]
        elif line.startswith("X"):
            match = re.fullmatch(coords + "(?:G85" + coords + ")?", line)
            if not match:
                raise ValueError(f"Formato foro inatteso: {line}")
            start = float(match[1]), -float(match[2])
            end = (float(match[3]), -float(match[4])) if match[3] else start
            holes.append((start, end, tools[tool]))
    return holes


def nearest_drill(holes, center):
    distance, start, end, diameter = min(
        (segment_distance(center, start, end) - diameter / 2, start, end, diameter)
        for start, end, diameter in holes
    )
    return {"distance_mm": round(distance, 6), "start_mm": start, "end_mm": end,
            "diameter_mm": diameter}


def flash_diameters(path):
    apertures = {}
    flashes = {}
    tool = None
    for line in path.read_text().splitlines():
        if match := re.fullmatch(r"%ADD(\d+)C,([\d.]+)\*%", line):
            apertures[match[1]] = float(match[2])
        elif match := re.fullmatch(r"D(\d+)\*", line):
            tool = match[1]
        elif match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
            position = int(match[1]) / 1e6, -int(match[2]) / 1e6
            flashes.setdefault(position, []).append(apertures.get(tool))
    return flashes


def signatures(report, section):
    return Counter(
        (entry["type"], entry["severity"],
         tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in entry["items"])))
        for entry in report[section]
    )


def measure(work):
    manifest_path = work / "manifest.json"
    assert sha(manifest_path) == MANIFEST_SHA
    manifest = json.loads(manifest_path.read_text())
    board_path = work / "phy-joint.kicad_pcb"
    assert sha(board_path) == manifest["sha256"] == BOARD_SHA
    project_digests = {
        "phy-joint.kicad_pro": "f6ad15a3ffbb7ae009f7c117a4440368acbe1d75942b96ad3e1708bc51ede4bc",
        "phy-joint.kicad_dru": "035c7c3516340ec49e3dc6d5763792287975c563258b1d0aee3e9d08cc8ed17a",
    }
    assert all(sha(work / name) == digest for name, digest in project_digests.items())
    assert pcb.Version() == "10.0.7"
    board = pcb.LoadBoard(str(board_path))
    board.BuildConnectivity()
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    mask = flash_diameters(work / "cam/phy-joint-B_Mask.gbs")
    copper = flash_diameters(work / "cam/phy-joint-B_Cu.gbl")
    drills = {kind: read_drills(work / f"cam/phy-joint-{kind}.drl") for kind in ("PTH", "NPTH")}

    obstacles = {kind: [] for kind in ("B.Cu", "B.Mask", "B.CrtYd")}
    for ref, footprint in footprints.items():
        courtyard = footprint.GetCourtyard(pcb.B_Cu)
        assert not footprint.IsFlipped() or courtyard.OutlineCount()
        add_polygon(obstacles, "B.CrtYd", ref, footprint, courtyard)
        assert not any(d.GetLayer() in (pcb.B_Cu, pcb.B_Mask, pcb.Edge_Cuts)
                       for d in footprint.GraphicalItems())
        for pad in footprint.Pads():
            label = f"{ref}.{pad.GetNumber()}"
            if pad.FlashLayer(pcb.B_Cu):
                add_polygon(obstacles, "B.Cu", f"{label} [{pad.GetNetname()}]", pad,
                            polygon(pad, pcb.B_Cu))
            if pad.IsOnLayer(pcb.B_Mask):
                margin = pad.GetSolderMaskExpansion(pcb.B_Mask)
                add_polygon(obstacles, "B.Mask", label, pad, polygon(pad, pcb.B_Mask, margin))

    centered_vias = {}
    for track in board.GetTracks():
        label = f"{track.GetClass()} [{track.GetNetname()}]"
        if isinstance(track, pcb.PCB_VIA) and xy(track.GetPosition()) in [
            target[:2] for target in TARGETS.values()
        ]:
            centered_vias[xy(track.GetPosition())] = track
        if track.IsOnLayer(pcb.B_Cu) and (
            not isinstance(track, pcb.PCB_VIA) or track.FlashLayer(pcb.B_Cu)
        ):
            add_polygon(obstacles, "B.Cu", label, track, polygon(track, pcb.B_Cu))
        if isinstance(track, pcb.PCB_VIA) and not track.IsTented(pcb.B_Mask):
            margin = track.GetSolderMaskExpansion(pcb.B_Mask)
            add_polygon(obstacles, "B.Mask", label, track, polygon(track, pcb.B_Cu, margin))

    assert not any(z.GetLayer() in (pcb.B_Cu, pcb.B_Mask) and not z.GetIsRuleArea()
                   for z in board.Zones())
    assert all(d.GetLayer() not in (pcb.B_Cu, pcb.B_Mask) for d in board.GetDrawings())
    outline = pcb.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outline, False)

    current = json.loads((work / "drc.json").read_text())
    baseline = json.loads((work / "baseline-drc.json").read_text())
    def open_by_net(report):
        return Counter(
            re.search(r"\[([^]]+)\]", entry["items"][0]["description"])[1]
            for entry in report["unconnected_items"]
        )

    assert open_by_net(current) == open_by_net(baseline)
    assert signatures(current, "violations") == signatures(baseline, "violations")
    pad_index = {f"{ref}.{pad.GetNumber()}": pad
                 for ref, footprint in footprints.items() for pad in footprint.Pads()}
    connectivity = board.GetConnectivity()

    def island(pad):
        return {uid(item) for item in connectivity.GetConnectedItems(pad)}

    islands = {}
    for first, second in manifest["verified_pairs"]:
        if first not in islands:
            islands[first] = island(pad_index[first])
        assert uid(pad_index[second]) in islands[first], (first, second)
    assert len(manifest["verified_pairs"]) == 917
    pad_results = {}
    for ref, (x, y, net) in TARGETS.items():
        (pad,) = footprints[ref].Pads()
        point = pad.GetPosition()
        center = xy(point)
        assert center == (x, y) and pad.GetNetname() == net and pad.GetNumber() == "1"
        assert 31 <= x <= 58 and 24 <= y <= 40 and not pad.HasDrilledHole()
        assert 1.0 in copper[center] and mask[center] == [1.0]
        distances = {}
        for kind, shapes in obstacles.items():
            candidates = []
            for label, item_uuid, anchor, shape in shapes:
                if label in (ref, f"{ref}.1"):
                    continue
                if kind == "B.Cu" and label.endswith(f" [{net}]"):
                    continue
                distance = boundary_distance(shape, point)
                if shape.Contains(point):
                    distance = -distance
                candidates.append((distance, label, item_uuid, anchor))
            distance, label, item_uuid, anchor = min(candidates)
            distances[kind] = {"distance_mm": round(distance, 6), "object": label,
                               "uuid": item_uuid, "anchor_mm": anchor}
        assert outline.Contains(point)
        distances["Edge.Cuts"] = {"distance_mm": round(boundary_distance(outline, point), 6)}
        local_drills = [diameter for start, end, diameter in drills["PTH"] if start == end == center]
        assert local_drills == ([0.4] if ref == "TP4" else [])
        own_hole = max(local_drills, default=0.0)
        via_uuid = None
        if own_hole:
            via = centered_vias[center]
            assert via.GetNetname() == net and pcb.ToMM(via.GetDrillValue()) == own_hole
            assert not via.GetPrimaryDrillCappedFlag() and not via.GetPrimaryDrillFilledFlag()
            via_uuid = uid(via)
        foreign_pth = [hole for hole in drills["PTH"] if hole[0] != center or hole[1] != center]
        distances["PTH"] = nearest_drill(foreign_pth, center)
        distances["NPTH"] = nearest_drill(drills["NPTH"], center)
        limits = {kind: data["distance_mm"] for kind, data in distances.items()}
        # The insulating guide may project over masked copper but never another
        # opening, a rear courtyard, a drill or the nominal board edge.
        insulating = min((value, kind) for kind, value in limits.items() if kind != "B.Cu")
        all_layers = min((value, kind) for kind, value in limits.items())
        connected = island(pad)
        peers = sorted(key for key, other in pad_index.items()
                       if uid(other) in connected and uid(other) != uid(pad))
        assert peers
        pad_results[ref] = {
            "xy_mm": center, "net": net, "uuid": uid(pad),
            "connected_pad_count": len(peers), "example_connected_pads": peers[:5],
            "land_and_mask_diameter_mm": 1.0,
            "concentric_pth_diameter_mm": own_hole, "concentric_via_uuid": via_uuid,
            "solid_contact_diameter_mm": 0.0 if own_hole else 0.5,
            "copper_cam_flash_diameters_mm": copper[center],
            "useful_tip_diameter_mm": 2 * (0.5 - OFFSET),
            "insulating_guide_limit": insulating[1],
            "max_insulating_guide_od_mm": round(2 * (insulating[0] - OFFSET), 6),
            "strict_planar_limit": all_layers[1],
            "max_strict_planar_guide_od_mm": round(2 * (all_layers[0] - OFFSET), 6),
            "obstacles": distances,
        }
    pairs = list(itertools.combinations(TARGETS, 2))
    min_pitch = min(math.dist(TARGETS[a][:2], TARGETS[b][:2]) for a, b in pairs)
    trials = []
    for tip, guide in itertools.product((0.3, 0.4, 0.45, 0.5, 0.6), (0.8, 0.9, 1.0, 1.2, 1.5, 2.0)):
        margins = {}
        for ref, data in pad_results.items():
            hole = data["concentric_pth_diameter_mm"]
            margins[ref] = {
                "rim_reach_mm": round((tip - hole) / 2, 6) if hole else None,
                "min_exposed_copper_contact_mm2": (
                    round(math.pi * max(0, tip ** 2 - hole ** 2) / 4, 6)
                    if tip <= data["useful_tip_diameter_mm"] else 0.0
                ),
                "tip_mm": round((data["useful_tip_diameter_mm"] - tip) / 2, 6),
                "insulating_guide_mm": round((data["max_insulating_guide_od_mm"] - guide) / 2, 6),
                "strict_planar_guide_mm": round((data["max_strict_planar_guide_od_mm"] - guide) / 2, 6),
            }
        pair_margin = round(min_pitch - guide - 2 * OFFSET, 6)
        trials.append({"tip_mm": tip, "guide_od_mm": guide, "pad_margins": margins,
                       "worst_guide_pair_gap_mm": pair_margin,
                       "all_four_insulating": pair_margin >= 0 and all(
                           m["min_exposed_copper_contact_mm2"] > 0 and m["insulating_guide_mm"] >= 0
                           for m in margins.values()),
                       "all_four_strict_planar": pair_margin >= 0 and all(
                           m["min_exposed_copper_contact_mm2"] > 0 and m["strict_planar_guide_mm"] >= 0
                           for m in margins.values())})
    assert sha(board_path) == BOARD_SHA
    return {
        "board_sha256": BOARD_SHA, "manifest_sha256": MANIFEST_SHA,
        "project_files_sha256": project_digests,
        "kicad": pcb.Version(), "radial_offset_mm": OFFSET, "polygon_error_mm": ERROR_MM,
        "window_xy_mm": [31, 24, 58, 40],
        "obstacle_counts_full_board": {kind: len(items) for kind, items in obstacles.items()},
        "drill_counts_full_board": {kind: len(items) for kind, items in drills.items()},
        "drc_baseline_counts": dict(Counter(v["type"] for v in baseline["violations"])),
        "drc_replay_counts": dict(Counter(v["type"] for v in current["violations"])),
        "opens": [len(baseline["unconnected_items"]), len(current["unconnected_items"])],
        "open_net_count": len(open_by_net(current)), "verified_layout_pairs": 917,
        "closed_joins": 0, "minimum_pad_pitch_mm": round(min_pitch, 6),
        "pads": pad_results, "trials": trials,
    }


if __name__ == "__main__":
    print(json.dumps(measure(Path(sys.argv[1])), indent=2, sort_keys=True))
