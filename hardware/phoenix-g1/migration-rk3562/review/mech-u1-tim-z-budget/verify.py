"""Read-only LCSC geometry and worst-case Z budget. Standard library only."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile

LAYOUT = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
PLATE = (35.9, 11.4, 50, 27.2)
TIM = (37, 14, 49, 26)
POSE_XY = 0.10  # Maximum combined radial translation, study assumption.
POSE_ANGLE = 1  # Relative rotation, degrees, study assumption.
Z_ERROR = 0.025  # Stop and surface stack, bilateral, study assumption.
CLEARANCE = 0.20


def parse(path):
    stack = [[]]
    for token in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+', path.read_text()):
        if token == "(":
            node = []
            stack[-1].append(node)
            stack.append(node)
        elif token == ")":
            stack.pop()
        else:
            stack[-1].append(token[1:-1] if token.startswith('"') else token)
    board, = stack[0]
    return board


def children(node, key):
    return [item for item in node if isinstance(item, list) and item[0] == key]


def field(node, key, *default):
    return next((part[1:] for part in children(node, key)), default)


def xy(node, key):
    return tuple(map(float, field(node, key)[:2]))


def rotate(x, y, angle):
    angle = math.radians(angle)
    return x * math.cos(angle) + y * math.sin(angle), y * math.cos(angle) - x * math.sin(angle)


def bounds(points, margin=0):
    xs, ys = zip(*points)
    return tuple(round(v, 8) for v in (min(xs)-margin, min(ys)-margin,
                                       max(xs)+margin, max(ys)+margin))


def expand(box, margin):
    return tuple(value + sign * margin for value, sign in zip(box, (-1, -1, 1, 1)))


def gap(a, b):
    return round(math.hypot(max(a[0]-b[2], b[0]-a[2], 0),
                            max(a[1]-b[3], b[1]-a[3], 0)), 8)


def intersection(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    return round(max(0, x1-x0)*max(0, y1-y0), 8)


def courtyard(fp, transform):
    points = []
    for shape in fp:
        if not isinstance(shape, list) or field(shape, "layer") != [
            "F.CrtYd" if field(fp, "layer") == ["F.Cu"] else "B.CrtYd"
        ]:
            continue
        if shape[0] in ("fp_line", "fp_rect"):
            start, end = xy(shape, "start"), xy(shape, "end")
            points.extend(map(transform, (start, end)))
            if shape[0] == "fp_rect":
                points.extend(map(transform, ((start[0], end[1]), (end[0], start[1]))))
        elif shape[0] == "fp_circle":
            center = transform(xy(shape, "center"))
            radius = math.dist(xy(shape, "center"), xy(shape, "end"))
            points.extend(((center[0]-radius, center[1]-radius), (center[0]+radius, center[1]+radius)))
        elif shape[0] == "fp_poly":
            vertices, = children(shape, "pts")
            points.extend(transform(tuple(map(float, p[1:]))) for p in children(vertices, "xy"))
        else:
            raise ValueError(f"Unknown courtyard geometry {shape[0]}")
    return bounds(points) if points else None


def geometry(board):
    setup, = children(board, "setup")
    global_mask = field(setup, "pad_to_mask_clearance", "0")[0]
    front_courtyards = {}
    front_without_courtyard = []
    front_footprints = {}
    adverse_courtyards = {}
    target = {}
    for fp in children(board, "footprint"):
        if field(fp, "layer") != ["F.Cu"]:
            continue
        ref = next(p[2] for p in children(fp, "property") if p[1] == "Reference")
        x, y = xy(fp, "at")
        angle = float((field(fp, "at")[2:] or [0])[0])

        def transform(point):
            dx, dy = rotate(*point, angle)
            return x+dx, y+dy

        envelope = courtyard(fp, transform)
        front_footprints[ref] = fp
        if envelope:
            front_courtyards[ref] = envelope
        else:
            front_without_courtyard.append([ref, x, y])

        if ref not in ("U1", "Y2001", "TP11"):
            continue
        pads = []
        for pad in children(fp, "pad"):
            px, py = transform(xy(pad, "at"))
            width, height = xy(pad, "size")
            assert pad[3] in ("circle", "rect")
            assert angle == 0 and not field(pad, "at")[2:]
            layers = field(pad, "layers")
            assert "F.Cu" in layers and "F.Mask" in layers
            box = (px-width/2, py-height/2, px+width/2, py+height/2)
            margin, = field(pad, "solder_mask_margin",
                            *field(fp, "solder_mask_margin", global_mask))
            pads.append({"pad": pad[1], "uuid": field(pad, "uuid")[0],
                         "net": field(pad, "net", "")[-1], "shape": pad[3],
                         "xy": (px, py), "F.Cu": box, "F.Mask": expand(box, float(margin))})
        target[ref] = {"xy": (x, y), "uuid": field(fp, "uuid")[0], "F.CrtYd": envelope,
                       "pads": pads}
        for layer in ("F.Cu", "F.Mask"):
            target[ref][layer] = bounds([p[layer][:2] for p in pads] + [p[layer][2:] for p in pads])

    # Relative angle bound via the displacement of the furthest courtyard corner
    # from its own footprint datum. Bounding boxes are conservative.
    overlaps = {}
    for ref, box in front_courtyards.items():
        center = xy(front_footprints[ref], "at")
        radius = max(math.dist(center, (x, y)) for x in box[::2] for y in box[1::2])
        adverse = expand(box, POSE_XY + 2 * radius * math.sin(math.radians(POSE_ANGLE)/2))
        adverse_courtyards[ref] = adverse
        if gap(adverse, PLATE) == 0:
            overlaps[ref] = {"F.CrtYd": box, "adverse_box": adverse,
                             "nominal_overlap_mm2": intersection(box, PLATE),
                             "adverse_overlap_mm2": intersection(adverse, PLATE)}

    assert len(target["U1"]["pads"]) == 478 and len(target["Y2001"]["pads"]) == 4
    tp, = target["TP11"]["pads"]
    assert tp["pad"] == "1" and tp["net"] == "DEBUG_RX" and tp["shape"] == "circle"
    distances = {ref: {layer: gap(PLATE, record[layer]) for layer in ("F.Cu", "F.Mask", "F.CrtYd")}
                 for ref, record in target.items()}

    tp_center = (*tp["xy"], *tp["xy"])
    near_courtyards = sorted((gap(tp_center, box), ref)
                             for ref, box in front_courtyards.items() if ref != "TP11")
    near_adverse = sorted((gap(tp_center, box), ref)
                          for ref, box in adverse_courtyards.items() if ref != "TP11")
    y_box = target["Y2001"]["F.CrtYd"]
    # Exact lateral projection of the 6 x 4.2 mm rectangular courtyard at 1 degree.
    radians = math.radians(POSE_ANGLE)
    y_projection = 3*math.cos(radians) + 2.1*math.sin(radians)
    y_max_translation = target["Y2001"]["xy"][0]-y_projection-PLATE[2]
    tim_edge_margin = 13.8/2 - (6*(math.cos(radians)+math.sin(radians))+POSE_XY)
    assert gap(y_box, PLATE) > 0 and y_max_translation > POSE_XY
    assert tim_edge_margin > 0 and set(overlaps) == {"U1"}
    u1 = target["U1"]
    u1["pad_count"] = len(u1["pads"])
    u1["pads"] = [p for p in u1["pads"] if all(
        abs(p["F.Cu"][edge]-u1["F.Cu"][edge]) < 1e-8 for edge in (0, 1)
    ) or all(abs(p["F.Cu"][edge]-u1["F.Cu"][edge]) < 1e-8 for edge in (2, 3))]
    return {"target": target, "plate_layer_gaps_mm": distances, "front_courtyards_at_plate": overlaps,
            "front_without_courtyard": front_without_courtyard,
            "tp11_nearest_courtyard_bbox": near_courtyards[:5],
            "tp11_nearest_adverse_courtyard_bbox": near_adverse[:5],
            "tp11_max_tool_diameter_near_board_mm": 2*(near_adverse[0][0]-POSE_XY),
            "y2001_max_xy_translation_at_study_angle_mm": y_max_translation,
            "y2001_min_plate_courtyard_gap_mm": y_max_translation-POSE_XY,
            "tim_min_body_edge_margin_mm": tim_edge_margin,
            "tp11_plate_centered_tool_max_diameter_mm": 2*(gap(PLATE, tp_center)-POSE_XY),
            "tp11_contact_tip_max_diameter_mm": 2*(0.5-POSE_XY)}


def z_case(thickness, thickness_error, relief, obstacle_z=0.947):
    # Height from finished front PCB to TIM land, considering independent extremes.
    low_u1, high_u1 = 0.795, 0.947
    min_compression, max_compression = 0.20, 0.40
    min_gap = (thickness+thickness_error)*(1-max_compression)
    max_gap = (thickness-thickness_error)*(1-min_compression)
    lower_tim, upper = high_u1+min_gap+Z_ERROR, low_u1+max_gap-Z_ERROR
    lower_clear = obstacle_z+CLEARANCE-relief+Z_ERROR
    lower = max(lower_tim, lower_clear)
    width = upper-lower
    return {"tim_mm": thickness, "tim_bilateral_mm": thickness_error, "relief_min_mm": relief,
            "obstacle_z_mm": obstacle_z, "nominal_stop_lower_tim_mm": lower_tim,
            "nominal_stop_lower_clearance_mm": lower_clear,
            "nominal_stop_upper_mm": upper, "common_width_mm": width,
            "min_relief_if_tim_feasible_mm": max(0, lower_clear+relief-upper) if upper >= lower_tim else None,
            "max_bilateral_stop_error_mm": (upper+Z_ERROR-max(lower_tim-Z_ERROR, lower_clear-Z_ERROR))/2,
            "max_unrelieved_obstacle_z_mm": upper-Z_ERROR-CLEARANCE}


def main():
    checkpoint = json.loads((LAYOUT / "layout-eth-cfg-ext-lcsc.json").read_text())
    source = LAYOUT / checkpoint["board"]
    check = json.loads((LAYOUT / checkpoint["verification"]).read_text())
    drc = json.loads((LAYOUT / checkpoint["drc"]).read_text())
    usb = json.loads((LAYOUT / checkpoint["usb"]).read_text())

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    assert check["pcb_sha256"] == usb["layout_sha256"] == checkpoint["sha256"]
    assert check["open_joins"] == len(drc["unconnected_items"]) == checkpoint["remaining_minimum_joins"]
    assert Counter(entry["type"] for entry in drc["violations"]) == check["drc_counts"]
    tp11_pair = ["TP11.1", "U1.AF20"]
    assert tp11_pair in checkpoint["verified_pairs"]
    assert digest(source) == checkpoint["sha256"]
    with tempfile.TemporaryDirectory(prefix="phoenix-u1-tim-") as directory:
        copy = Path(directory) / source.name
        for suffix in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            shutil.copyfile(source.with_suffix(suffix), copy.with_suffix(suffix))
        assert digest(copy) == checkpoint["sha256"]
        result = geometry(parse(copy))
        assert digest(copy) == digest(source) == checkpoint["sha256"]
    result.update(pcb_sha256=checkpoint["sha256"], plate=PLATE, tim=TIM,
                  pose_xy_mm=POSE_XY, pose_angle_deg=POSE_ANGLE, stop_bilateral_mm=Z_ERROR,
                  study_clearance_mm=CLEARANCE, study_compression_fraction=[0.20, 0.40],
                  checkpoint_open_joins=checkpoint["remaining_minimum_joins"], closed_joins=0)
    result["tp11_archived_continuity_pair"] = tp11_pair
    result["project_file_hashes"] = {
        suffix: digest(source.with_suffix(suffix)) for suffix in (".kicad_pro", ".kicad_dru")
    }
    result["archived_verification"] = {
        key: check[key] for key in ("drc_counts", "layout_pairs", "selector_pairs", "open_nets")
    }
    cases = [z_case(t, 0.05, 0) for t in (0.5, 1.0, 1.36, 1.5)]
    cases.append(z_case(1.5, 0.05, 0.15))
    result["min_nominal_tim_mm"] = (0.947-0.795+2*Z_ERROR+1.4*0.05)/0.20
    result["max_tim_bilateral_at_1p5_mm"] = (0.2*1.5-(0.947-0.795)-2*Z_ERROR)/1.4
    result["cases"] = cases
    assert cases[0]["common_width_mm"] < 0 and cases[1]["common_width_mm"] < 0
    assert abs(cases[2]["common_width_mm"]) < 1e-9 and cases[3]["common_width_mm"] > 0
    assert cases[3]["common_width_mm"] == cases[4]["common_width_mm"]
    for case in cases[3:]:
        stop = (case["nominal_stop_lower_tim_mm"]+case["nominal_stop_upper_mm"])/2
        for height in (0.795, 0.947):
            for actual_stop in (stop-Z_ERROR, stop+Z_ERROR):
                for tim_t in (case["tim_mm"]-case["tim_bilateral_mm"],
                              case["tim_mm"]+case["tim_bilateral_mm"]):
                    assert 0.20 <= 1-(actual_stop-height)/tim_t <= 0.40
                assert actual_stop+case["relief_min_mm"]-case["obstacle_z_mm"] >= CLEARANCE
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
