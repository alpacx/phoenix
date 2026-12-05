#!/usr/bin/env python3
"""Study J2 openings using the saved KiCad board and native pad polygons."""
import argparse
from collections import Counter
import hashlib
from html import escape
import json
import re
from math import hypot
from pathlib import Path

import pcbnew as p

ROI = (68, 10, 90, 30)
SHIFT, EXPOSURE, WEB = .25, .50, 1.00
OPEN = SHIFT + EXPOSURE
ERROR = 1000  # 1 µm polygon tolerance in KiCad internal units.
LAYERS = (p.B_Cu, p.B_Mask)
EXPECTED_SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xy(point):
    return p.ToMM(point.x), p.ToMM(point.y)


def bounds(box):
    return (*xy(box.GetOrigin()), *xy(box.GetEnd()))


def intersects(a, b=ROI):
    return a[0] <= b[2] and a[2] >= b[0] and a[1] <= b[3] and a[3] >= b[1]


def polygons(shape):
    result = []
    for i in range(shape.OutlineCount()):
        chains = [shape.Outline(i)]
        chains += [shape.Hole(i, j) for j in range(shape.HoleCount(i))]
        result.extend([xy(chain.CPoint(j)) for j in range(chain.PointCount())]
                      for chain in chains)
    return result


def pad_shape(pad, layer, extra=0):
    polygon = p.SHAPE_POLY_SET()
    expansion = pad.GetSolderMaskExpansion(layer) if layer == p.B_Mask else 0
    pad.TransformShapeToPolygon(polygon, p.B_Cu, expansion + p.FromMM(extra),
                                ERROR, p.ERROR_OUTSIDE)
    assert polygon.OutlineCount()
    return polygon


def rectangle(box):
    x, y, X, Y = box
    chain = p.SHAPE_LINE_CHAIN()
    for a, b in ((x, y), (X, y), (X, Y), (x, Y)):
        chain.Append(p.VECTOR2I(p.FromMM(a), p.FromMM(b)))
    chain.SetClosed(True)
    shape = p.SHAPE_POLY_SET()
    shape.AddOutline(chain)
    return shape


def overlap(a, b):
    if not intersects(bounds(a.BBox()), bounds(b.BBox())):
        return False
    result = p.SHAPE_POLY_SET()
    result.BooleanIntersection(a, b)
    return result.OutlineCount() > 0


def closest(point, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = dx*dx + dy*dy
    t = ((point[0]-a[0])*dx + (point[1]-a[1])*dy) / length if length else 0
    t = min(1, max(0, t))
    q = a[0]+t*dx, a[1]+t*dy
    return hypot(point[0]-q[0], point[1]-q[1]), point, q


def separation(a, b):
    """Minimum polygon separation and witnesses for disjoint boundaries."""
    pa, pb = polygons(a), polygons(b)
    if overlap(a, b):
        return 0, None, None
    forward = (closest(v, s, t) for ring in pa for v in ring
               for edge in pb for s, t in zip(edge, edge[1:] + edge[:1]))
    reverse = ((d, r, q) for ring in pb for v in ring
               for edge in pa for s, t in zip(edge, edge[1:] + edge[:1])
               for d, q, r in [closest(v, s, t)])
    return min(min(forward), min(reverse))


def setback(land, obstacle, name, category):
    distance, a, b = separation(land, obstacle)
    return {
        "obstacle": name, "category": category, "land_edge_xy": a, "obstacle_edge_xy": b,
        "land_to_obstacle_mm": round(distance, 4),
        "nominal_web_mm": round(distance-OPEN, 4),
        "worst_web_mm": round(distance-OPEN-SHIFT, 4),
        "worst_web_deficit_mm": round(max(0, WEB-distance+OPEN+SHIFT), 4),
        "worst_exposure_into_obstacle_mm": round(max(0, OPEN+SHIFT-distance), 4),
    }


def signature(item):
    return (item["type"], item["severity"], tuple(sorted(
        (obj["uuid"], obj["pos"]["x"], obj["pos"]["y"]) for obj in item["items"])))


def compare_drc(saved_path, replay_path):
    saved, replay = (json.loads(path.read_text()) for path in (saved_path, replay_path))
    expected, actual = (Counter(map(signature, report["violations"])) for report in (saved, replay))
    assert expected == actual, "DRC violation signatures changed"

    def open_by_net(report):
        result = Counter()
        for row in report["unconnected_items"]:
            nets = {obj["description"].split("[", 1)[1].split("]", 1)[0] for obj in row["items"]}
            net, = nets
            result[net] += 1
        return result

    open_nets = open_by_net(replay)
    assert open_nets == open_by_net(saved), "Open join counts changed by net"
    return {"violations": dict(Counter(item["type"] for item in replay["violations"])),
            "open_joins": sum(open_nets.values()), "open_nets": len(open_nets)}


def check_cam(directory, drills):
    """Check drill tool sizes and absolute CAM coordinates independently of pcbnew."""
    def drill_hits(suffix):
        tools, hits = {}, {}
        for line in (directory/f"phy-joint-{suffix}.drl").read_text().splitlines():
            if match := re.fullmatch(r"T(\d+)C([0-9.]+)", line):
                tools[match[1]] = float(match[2])
            elif match := re.fullmatch(r"T(\d+)", line):
                tool = match[1]
            elif match := re.fullmatch(r"X(-?[0-9.]+)Y(-?[0-9.]+)", line):
                hits[(float(match[1]), -float(match[2]))] = tools[tool]
        return hits

    hits = {True: drill_hits("PTH"), False: drill_hits("NPTH")}
    flash_locations = {}
    for layer, extension in (("B_Cu", "gbl"), ("B_Mask", "gbs")):
        gerber = (directory/f"phy-joint-{layer}.{extension}").read_text()
        assert "%FSLAX46Y46*%" in gerber
        flash_locations[layer] = {
            (int(x)/1e6, -int(y)/1e6)
            for x, y in re.findall(r"^X(-?\d+)Y(-?\d+)D03\*$", gerber, re.M)
        }
    for name, center, radius, plated in drills:
        assert abs(hits[plated][center] - 2*radius) <= .00051, name
        assert center in flash_locations["B_Mask"], name
        assert (center in flash_locations["B_Cu"]) == plated, name
    edge = (directory/"phy-joint-Edge_Cuts.gm1").read_text()
    assert "X90000000Y0D02*\nX90000000Y-40000000D01*" in edge
    assert (directory/"phy-joint-B_Courtyard.gbr").stat().st_size > 0
    return {"pth_and_copper_flashes": 16, "npth_without_copper_flash": 2,
            "back_mask_flashes": 18, "edge_x90_confirmed": True,
            "back_courtyard_exported": True}


def svg_path(shape):
    return " ".join("M " + " L ".join(f"{x:.4f},{y:.4f}" for x, y in ring) + " Z"
                    for ring in polygons(shape))


def path(shape, stroke, fill="none", width=.04, more=""):
    return (f'<path d="{svg_path(shape)}" stroke="{stroke}" fill="{fill}" '
            f'fill-rule="evenodd" stroke-width="{width}" {more}/>')


def draw(output, trials, targets, obstacles, drills, tracks, edge):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1575" height="615" '
           'viewBox="0 0 1575 615" font-family="sans-serif">',
           '<rect width="100%" height="100%" fill="white"/>',
           '<text x="35" y="30" font-size="22" font-weight="bold">Phoenix · J2 · Pallet per saldatura a onda</text>']
    for index, (name, windows) in enumerate(trials.items()):
        offset = 40 + 516*index
        svg.append(f'<text x="{offset}" y="64" font-size="16">{escape(name)}</text>')
        svg.append(f'<svg x="{offset}" y="83" width="468" height="426" viewBox="67.8 9.8 23.4 21.3">')
        svg.append(path(rectangle(ROI), "#94a3b8", "#f8fafc", .04))
        for x in range(68, 91, 2):
            svg.append(f'<path d="M {x},10 V 30" stroke="#e2e8f0" stroke-width=".025"/>')
            svg.append(f'<text x="{x}" y="30.48" text-anchor="middle" font-size=".33">{x}</text>')
        for y in range(10, 31, 2):
            svg.append(f'<path d="M 68,{y} H 90" stroke="#e2e8f0" stroke-width=".025"/>')
            svg.append(f'<text x="90.25" y="{y+.13}" font-size=".33">{y}</text>')
        for a, b, width in tracks:
            svg.append(f'<path d="M {a[0]},{a[1]} L {b[0]},{b[1]}" stroke="#988a65" '
                       f'stroke-opacity=".55" stroke-width="{width}" stroke-linecap="round"/>')
        for window in windows:
            svg.append(path(window, "#006ab0", "#0284c7", .075, 'fill-opacity=".15"'))
        for label, category, shape in obstacles:
            if category != "courtyard":
                continue
            svg.append(path(shape, "#ba2543", "#fb7185", .065, 'fill-opacity=".24"'))
            x, y, _, _ = bounds(shape.BBox())
            svg.append(f'<text x="{max(68,x)+.04}" y="{max(10,y)+.41}" font-size=".34" '
                       f'fill="#831843">{escape(label)}</text>')
        for label, category, shape in obstacles:
            if category == "mask":
                svg.append(path(shape, "#cb596c", "#e993a2", .025))
        for label, data, land, _ in targets:
            svg.append(path(land, "#135f53", "#8fd5bd"))
            x, y = data["center_xy"]
            svg.append(f'<text x="{x}" y="{y-.27}" text-anchor="middle" font-size=".35" '
                       f'font-weight="bold" fill="#134e4a">{label}</text>')
        for label, (x, y), radius, plated in drills:
            svg.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="white" '
                       f'stroke="#4b5563" stroke-width=".035"/>')
            if not plated:
                svg.append(f'<text x="{x}" y="{y+.13}" text-anchor="middle" font-size=".35">{label}</text>')
        svg.append(f'<path d="M {edge},10 V 30" stroke="#111827" stroke-width=".085"/>')
        svg.append('<path d="M 76.4,20 h .6 M 76.7,19.7 v .6" stroke="#111827" stroke-width=".06"/>'
                   '<text x="77.1" y="20.13" font-size=".35">datum 76,70 / 20,00</text></svg>')
    svg += ['<text x="40" y="535" font-size="15">Coordinate PCB in mm, Y verso il basso · scala comune · griglia 2 mm · vista del retro in coordinate PCB</text>',
            '<text x="40" y="560" font-size="15" fill="#006ab0">Blu: finestre nominali (+0,75 mm minimi) · verde: land B.Cu di J2 · marrone: piste B.Cu</text>',
            '<text x="40" y="585" font-size="15" fill="#831843">Rosa: B.CrtYd, rosso pieno: aperture B.Mask SMD · bianco: fori · nero: Edge.Cuts a X 90</text>',
            '</svg>']
    output.write_text("\n".join(svg)+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("saved_drc", type=Path)
    parser.add_argument("replayed_drc", type=Path)
    parser.add_argument("cam", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    assert digest(args.board) == manifest["sha256"] == EXPECTED_SHA
    drc = compare_drc(args.saved_drc, args.replayed_drc)
    board = p.LoadBoard(str(args.board))
    outline = p.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outline, False)
    assert set(polygons(outline)[0]) == {(0, 0), (90, 0), (90, 40), (0, 40)}
    targets, obstacles, j2_drills = [], [], []
    for fp in sorted(board.GetFootprints(), key=lambda fp: fp.GetReference()):
        ref = fp.GetReference()
        if ref != "J2":
            courtyard = fp.GetCourtyard(p.B_CrtYd)
            if courtyard.OutlineCount() and intersects(bounds(courtyard.BBox())):
                obstacles.append((ref, "courtyard", courtyard))
            for pad in fp.Pads():
                if pad.IsOnLayer(p.B_Mask) and intersects(bounds(pad.GetBoundingBox())):
                    assert not pad.HasHole(), f"Additional through-hole in ROI: {ref}"
                    obstacles.append((f"{ref}.{pad.GetNumber()}", "mask", pad_shape(pad, p.B_Mask)))
            continue
        assert xy(fp.GetPosition()) == (76.7, 20.0)
        npth = 0
        for pad in fp.Pads():
            drill = xy(pad.GetDrillSize())
            assert drill[0] == drill[1] and drill[0] > 0
            center = xy(pad.GetPosition())
            name = pad.GetNumber()
            plated = pad.GetAttribute() == p.PAD_ATTRIB_PTH
            if not plated:
                assert pad.GetAttribute() == p.PAD_ATTRIB_NPTH
                npth += 1
                name = f"NPTH{npth}"
                obstacles.append((name, "npth", pad_shape(pad, p.B_Mask)))
            else:
                assert all(pad.IsOnLayer(layer) for layer in LAYERS)
                margin = p.ToMM(pad.GetSolderMaskExpansion(p.B_Mask))
                land = pad_shape(pad, p.B_Cu)
                window = pad_shape(pad, p.B_Mask if margin > 0 else p.B_Cu, OPEN)
                data = {"center_xy": center, "land_xy_mm": xy(pad.GetSize(p.B_Cu)),
                        "land_shape": "rect" if pad.GetShape(p.B_Cu) == p.PAD_SHAPE_RECT else "circle",
                        "drill_mm": drill[0], "mask_expansion_mm": margin,
                        "minimum_window_bbox_xyxy": bounds(window.BBox())}
                targets.append((name, data, land, window))
            j2_drills.append((name, center, drill[0]/2, plated))
    assert {name for name, *_ in targets} == {*(f"P{i}" for i in range(1, 11)),
                                              "11", "12", "13", "14", "SHIELD0", "SHIELD1"}
    assert len(j2_drills) == 18
    cam = check_cam(args.cam, j2_drills)

    def enclosing(names):
        boxes = [bounds(window.BBox()) for name, _, _, window in targets if name in names]
        return rectangle((min(b[0] for b in boxes), min(b[1] for b in boxes),
                          max(b[2] for b in boxes), max(b[3] for b in boxes)))

    minimal = p.SHAPE_POLY_SET()
    for _, _, _, window in targets:
        minimal.BooleanAdd(window)
    groups = [["P1", "P3", "P5", "P7", "P9"], ["P2", "P4", "P6", "P8", "P10"],
              ["11", "12"], ["13", "14"], ["SHIELD0"], ["SHIELD1"]]
    trials = {"1 · Rettangolo unico": [enclosing([name for name, *_ in targets])],
              "2 · Sei rettangoli": [enclosing(group) for group in groups],
              "3 · Unione delle sagome minime": [minimal]}
    trial_results = {}
    for name, windows in trials.items():
        intrusions = {}
        for label, category, shape in obstacles:
            key = f"{category}:{label}"
            if any(overlap(window, shape) for window in windows):
                intrusions[key] = "nominal"
                continue
            if any(separation(window, shape)[0] < SHIFT for window in windows):
                intrusions[key] = "under_shift"
        joined = p.SHAPE_POLY_SET()
        for window in windows:
            joined.BooleanAdd(window)
        trial_results[name] = {
            "windows_requested": len(windows) if windows != [minimal] else len(targets),
            "connected_openings": joined.OutlineCount(),
            "window_bounds_xyxy": [bounds(w.BBox()) for w in windows],
            "overlaps_between_requested_openings": [
                [i+1, j+1] for i, a in enumerate(windows)
                for j, b in enumerate(windows) if i < j and overlap(a, b)],
            "obstacle_exposures": intrusions,
        }
    for name, data, land, window in targets:
        data["edge_x90_nominal_gap_mm"] = round(90-bounds(window.BBox())[2], 4)
        metrics = [setback(land, shape, label, category) for label, category, shape in obstacles]
        data["nearest_by_category"] = {
            category: min((metric for metric in metrics if metric["category"] == category),
                          key=lambda metric: metric["land_to_obstacle_mm"])
            for category in ("courtyard", "mask", "npth")}
        data["all_web_deficits"] = sorted(
            (m for m in metrics if m["worst_web_deficit_mm"] > 0),
            key=lambda m: (-m["worst_web_deficit_mm"], m["obstacle"]))

    tracks, vias = [], []
    for track in board.GetTracks():
        if not intersects(bounds(track.GetBoundingBox())):
            continue
        if isinstance(track, p.PCB_VIA):
            if track.IsOnLayer(p.B_Cu):
                vias.append({"center_xy": xy(track.GetPosition()),
                             "drill_mm": p.ToMM(track.GetDrillValue()),
                             "back_tenting_mode": int(track.GetBackTentingMode()),
                             "net": track.GetNetname()})
        elif track.IsOnLayer(p.B_Cu):
            assert not isinstance(track, p.PCB_ARC), "Unexpected B.Cu arc"
            tracks.append((xy(track.GetStart()), xy(track.GetEnd()), p.ToMM(track.GetWidth())))
    assert digest(args.board) == EXPECTED_SHA
    data = {"pcb_sha256": EXPECTED_SHA, "manifest_sha256": digest(args.manifest),
            "kicad": p.Version(), "drc_signatures_match": drc, "cam_cross_check": cam,
            "closed_joins": 0,
            "roi_xyxy_mm": ROI, "datum_xy": [76.7, 20], "board_edge_x_mm": 90,
            "registration_radial_mm": SHIFT, "minimum_land_extension_mm": EXPOSURE,
            "minimum_shielding_web_mm": WEB,
            "targets": {name: info for name, info, _, _ in targets},
            "npth": [{"id": label, "center_xy": center, "drill_mm": 2*radius}
                     for label, center, radius, plated in j2_drills if not plated],
            "obstacles": [{"name": label, "layer": category, "bounds_xyxy": bounds(shape.BBox())}
                          for label, category, shape in obstacles],
            "windows": trial_results, "bc_segments_intersecting_roi": len(tracks),
            "vias_reaching_back_in_roi": sorted(vias, key=lambda via: via["center_xy"])}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/"measurements.json").write_text(json.dumps(data, indent=2)+"\n")
    draw(args.output/"pallet.svg", trials, targets, obstacles, j2_drills, tracks, 90)


if __name__ == "__main__":
    main()
