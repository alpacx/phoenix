"""Read-only, deterministic envelope study in KiCad coordinates (mm)."""
import hashlib
import json
import math as m
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
PARENT = "3eda6217b54404c3e921cfa32339a225e535250c"
J3 = "e1abf9dcb8035a9465019007889685213faec7b2"
FASTENER = "24908ec9ab9abf62c653eb9d7db73adb5a89e0b7"
THERMAL = "ff0a8cd69d27f525aef81b7067146a3f4642f772"
MANIFEST = Path("experiments/phy-power-parallel/layout-eth-cfg-ext-lcsc.json")
PROPOSAL = Path("review/mech-daughter-proposal")
XY = (53, 17.5)
RADIUS = .565
ERROR = .1
TARGET = .25


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def committed(commit, path):
    return git("show", f"{commit}:./{path}")


def load_helpers(commit, path):
    module = {"__file__": str(ROOT / path), "__name__": "geometry"}
    exec(compile(committed(commit, path), str(path), "exec"), module)
    return SimpleNamespace(**module)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def box_distance(p, box):
    return m.hypot(*(max(lo - value, value - hi, 0)
                    for value, lo, hi in zip(p, box[:len(p)], box[len(p):])))


def inflate(box, amount):
    return [v - amount for v in box[:2]] + [v + amount for v in box[2:]]


def floor_z(p, mean):
    x, y = p[0] - 68, p[1] - 3.5
    return mean - .035 * abs(30*x-y)/901 - .001*abs(x+30*y)/m.sqrt(901) - .003 - .5


def inside(p, polygon):
    x, y = p
    return sum((a[1] > y) != (b[1] > y) and
               x < a[0] + (b[0]-a[0])*(y-a[1])/(b[1]-a[1])
               for a, b in zip(polygon, polygon[1:] + polygon[:1])) % 2


def planar_distance(p, polygon, helper):
    return 0 if inside(p, polygon) else min(helper.distance_to_segment(p, a, b)
                                           for a, b in zip(polygon, polygon[1:] + polygon[:1]))


def geometry(board, helper, j3):
    footprints, pads = {}, {}
    for fp in helper.blocks(board, "footprint", 1):
        if not re.search(r'^\t\t\(layer "F.Cu"\)', fp, re.M):
            continue
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
        x, y, *rotation = helper.points(fp, "at")[0]
        if ref == "J2001":
            assert (x, y, *rotation) == XY
            for pad in helper.blocks(fp, 'pad ', 2):
                assert '"F.Cu"' in pad
                dx, dy = helper.points(pad, "at")[0]
                pads[pad.split('"')[1]] = {
                    "xy": (x+dx, y+dy), "size": helper.points(pad, "size")[0],
                    "uuid": re.search(r'\(uuid "([^"]+)', pad)[1],
                    "net": re.search(r'\(net "([^"]+)', pad)[1],
                }
        layers = {layer: j3.bounds(helper, fp, (x, y), -m.radians((rotation or [0])[0]), layer)
                  for layer in ("F.Fab", "F.CrtYd")}
        bbox = layers["F.CrtYd"] or layers["F.Fab"]
        if bbox and bbox[0] <= 71.1 and bbox[2] >= 45.9 and bbox[1] <= 41.1 and bbox[3] >= 12.9:
            footprints[ref] = layers
    assert set(pads) == {"1","2","3"}
    return footprints, pads


def route(angle, lead, radius, z, rise_start, rise_length, rise):
    """Tangent straight–arc–straight in XY, cosine lift versus XY arclength."""
    theta = m.radians(angle)
    sign = 1 if theta >= 0 else -1
    arc = abs(theta)*radius
    x1, y1 = XY[0]+lead*m.sin(theta), XY[1]+lead*m.cos(theta)
    x2, y2 = x1 + sign*radius*(1-m.cos(theta)), y1 + radius*abs(m.sin(theta))
    end = lead+arc+40-y2

    def position(s):
        if s <= lead:
            x, y = XY[0]+s*m.sin(theta), XY[1]+s*m.cos(theta)
        elif s < lead+arc:
            phi = theta-sign*(s-lead)/radius
            x, y = x1 + sign*radius*(m.cos(phi)-m.cos(theta)), y1+sign*radius*(m.sin(theta)-m.sin(phi))
        else:
            x, y = x2, y2+s-lead-arc
        t = min(1,max(0,(s-rise_start)/rise_length))
        return x, y, z+rise*(1-m.cos(m.pi*t))/2

    curve_bound = (1/radius if angle else 0) + rise*m.pi**2/(2*rise_length**2)
    if rise_start >= lead+arc:
        curve_bound = max(1/radius if angle else 0, rise*m.pi**2/(2*rise_length**2))
    peak_slope = rise*m.pi/(2*rise_length)
    return position, end, curve_bound, m.hypot(1,peak_slope)


def assess(params, obstacles, daughter, helper, step):
    position, end, curvature, speed = route(*params)
    start = 2.5  # Rigid transition belongs to the plug envelope.
    intervals = m.ceil((end-start)/step)
    mesh_allowance = speed*(end-start)/(2*intervals)
    installed, removed = {}, {}
    for i in range(intervals+1):
        p = position(start+(end-start)*i/intervals)
        for ref, box in obstacles.items():
            d = box_distance(p, box)
            if ref not in removed or d < removed[ref][0]:
                removed[ref] = d, p
        d = m.hypot(planar_distance(p[:2], daughter[0], helper), max(0,daughter[1]-p[2]))
        if "figlia" not in installed or d < installed["figlia"][0]:
            installed["figlia"] = d,p
    installed.update(removed)

    def limit(values):
        ref = min(values, key=lambda key: values[key][0])
        distance, p = values[ref]
        return {"obstacle": ref, "axis_xyz": p,
                "residual_lower_bound": distance-RADIUS-ERROR-mesh_allowance}

    station_marks = {start, params[1], params[1]+abs(m.radians(params[0]))*params[2],
                     params[4], min(end,params[4]+params[5]), end}
    return {"parameters": params, "radius_lower_bound": 1/curvature if curvature else None,
            "without_daughter": limit(removed), "with_daughter": limit(installed),
            "daughter_only": limit({"figlia": installed["figlia"]}),
            "edge_xyz": position(end), "mesh_allowance": mesh_allowance,
            "xyz_by_arclength": [(s, position(s)) for s in sorted(station_marks)
                                 if start <= s <= end]}


def extraction(polygon, mean_band):
    # The patch lies inside a 3 mm plug head and entirely beneath the daughter.
    # It gives a local necessary bound independently of cable and tool azimuth.
    patch = [(53.25,17), (54.25,17), (54.25,18), (53.25,18)]
    assert all(inside(p,polygon) for p in patch)
    low, high = mean_band
    obstacles = [(floor_z(p,low),p) for p in patch]
    roof, (x,y) = min(obstacles)
    ceiling = max(2*(high-.5)-floor_z(p,high) for p in patch)
    top = 2.55
    stroke = 1.0  # Screening target. The connector catalogue gives no release stroke.
    available = roof-top
    return {"patch_xy": patch, "patch_area_mm2": 1.0, "blocking_xyz_low_case": (x,y,roof),
            "mounted_top_z": top, "stroke_study_mm": stroke,
            "clear_prism_mm3_lower_bound": available,
            "optimistic_free_prism_mm3_upper_bound": ceiling-top,
            "required_prism_mm3_including_clearance": stroke+ERROR+TARGET,
            "contact_stroke_mm_at_low_corner": available,
            "max_stroke_mm_with_clearance_low_case": available-ERROR-TARGET,
            "min_deficit_even_high_case": top+stroke+ERROR+TARGET-ceiling,
            "deficit_at_low_corner": top+stroke+ERROR+TARGET-roof}


def box_gap(a, b):
    return m.hypot(*(max(a1-b2,b1-a2,0) for a1,a2,b1,b2 in
                     zip(a[:3],a[3:],b[:3],b[3:])))


def tool_access(obstacles):
    # Rectangular screening envelope of the shaft, truncated to 8 mm locally.
    # The differentiated hook and the mating contact are outside this model.
    approaches = {"sud": (50.5,19,55.5,25.5), "ovest": (45,15,51.5,20),
                  "nord": (50.5,9.5,55.5,16), "est": (54.5,15,61,20)}
    result = {}
    for direction, box in approaches.items():
        swept = (box[0],box[1],.45,box[2],box[3],2.55)
        result[direction] = {"shaft_xyz": swept,
                             "intersections": [ref for ref,o in obstacles.items()
                                               if box_gap(swept,o) == 0]}
    overhead = (50.5,16,1.4,55.5,19,4.0)
    gap, ref = min((box_gap(overhead,b),ref) for ref,b in obstacles.items())
    result["overhead_without_daughter"] = {
        "local_head_swept_xyz": overhead, "limiting_obstacle": ref,
        "clearance_after_pose": gap-ERROR,
        "free_overhead_prism_above_plug_mm3": 5*3*(4-2.55)}
    return result



def main():
    helper = load_helpers(FASTENER, Path("review/mech-daughter-fastener-tol/audit.py"))
    j3 = load_helpers(J3, Path("review/mech-j3-mating-z-window/audit.py"))
    j3_data = json.loads(committed(J3, "review/mech-j3-mating-z-window/evidence.json"))
    thermal = json.loads(committed(THERMAL, "review/mech-u1-tim-z-budget/verification.json"))
    manifest = json.loads(committed(PARENT, MANIFEST))
    board_path = MANIFEST.parent / manifest["board"]
    polygon = json.loads(committed(PARENT,PROPOSAL/"board-evidence.json"))["proposal_edge_xy_mm"]
    with TemporaryDirectory() as scratch:
        inputs = {}
        for path in (MANIFEST, board_path, board_path.with_suffix(".kicad_pro"),
                     board_path.with_suffix(".kicad_dru"), PROPOSAL/"daughter-proposal.kicad_pcb"):
            copy = Path(scratch) / path.name
            copy.write_bytes((ROOT/path).read_bytes())
            assert copy.read_bytes() == committed(PARENT,path)
            inputs[path.name] = digest(copy.read_bytes())
        board = (Path(scratch)/board_path.name).read_text()
        assert inputs[board_path.name] == manifest["sha256"]
        coupon = (Path(scratch)/"daughter-proposal.kicad_pcb").read_text()
        edges = {tuple(sorted(map(tuple,line))) for line in helper.edge_lines(coupon)}
        assert edges == {tuple(sorted((tuple(a),tuple(b)))) for a,b in
                         zip(polygon,polygon[1:]+polygon[:1])}
    assert {p for line in helper.edge_lines(board) for p in line} == {(0,0),(90,0),(90,40),(0,40)}
    boxes, pads = geometry(board,helper,j3)
    mean_band = j3_data["cases"]["tall_coax"]["effective_mean_window"]
    assert thermal["pcb_sha256"] == manifest["sha256"]
    assert j3_data["input_sha256"][board_path.name] == manifest["sha256"]
    mean = mean_band[0]
    roof = min(floor_z(p,mean) for p in polygon)
    obstacles = {"PCB": (0,0,-1.6,90,40,0),
                 "piastra": (*thermal["plate"][:2], 1.891, *thermal["plate"][2:], 4.0),
                 "J2": (68.24,10.65,0,89.66,29.35,13.5)}
    caps = {"Y2001": 1.35, "J2": 13.5, "L501": 3.0, "L2201": 3.2,
            "H8105": 5.0, "C2001": 1.2, "FB2001": 1.15, "C423": 1.0,
            "R2003": .65, "R1001": .65, "C1020": .9}
    for ref, layers in boxes.items():
        if ref in ("J2001","J2") or ref.startswith("H") and ref != "H8105":
            continue
        x1,y1,x2,y2 = layers["F.Fab"] or layers["F.CrtYd"]
        obstacles[ref] = (x1,y1,0,x2,y2,caps.get(ref,2.2))
    routes = {
        "sud_diretto": (0,4,12,2.05,2.5,8,1.6),
        "sud_est": (21,4,12,2.05,2.5,8,1.6),
        "sud_ovest": (-21,3,12,2.10,2.5,8,1.6),
        "sud_ovest_asse_piu_basso": (-21,3,12,2.05,2.5,8,1.6),
    }
    checks = {name: assess(p,obstacles,(polygon,roof),helper,.02) for name,p in routes.items()}
    guard = {ref: boxes[ref]["F.CrtYd"] or b[:2]+b[3:5]
             for ref,b in obstacles.items() if ref in boxes and ref != "J2"}
    courtyard = dict(obstacles)
    for ref, b in guard.items():
        courtyard[ref] = (*b[:2],0,*b[2:],obstacles[ref][-1])
    sensitivity = assess(routes["sud_ovest"],courtyard,(polygon,roof),helper,.02)
    assert checks["sud_ovest"]["with_daughter"]["residual_lower_bound"] >= TARGET
    assert checks["sud_ovest"]["radius_lower_bound"] >= 4.5
    assert checks["sud_est"]["without_daughter"]["residual_lower_bound"] >= TARGET
    assert checks["sud_est"]["with_daughter"]["residual_lower_bound"] < TARGET
    assert checks["sud_ovest_asse_piu_basso"]["with_daughter"]["residual_lower_bound"] < TARGET

    # A removable external clip on the extension of the last straight, with no land
    # or screw on the PCB. Test the envelope at the edge as well as outside.
    x, _, z = checks["sud_ovest"]["edge_xyz"]
    clips = {}
    for y in (39.5,41.5):
        ctr = (x,y,z)
        limiting = min((box_distance(ctr,b),ref) for ref,b in obstacles.items())
        clips[str(y)] = {"xyz": ctr, "enclosing_radius": 1.0,
                         "limiting_obstacle": limiting[1],
                         "clearance_after_pose": limiting[0]-1.0-ERROR}

    pull = extraction(polygon,mean_band)
    assert pull["min_deficit_even_high_case"] > 0
    plug_box = (51,15.5,1.4,55,20,2.55)
    plug_gap, plug_ref = min((box_gap(plug_box,b),ref)
                            for ref,b in obstacles.items() if ref != "PCB")
    assert plug_gap-ERROR >= TARGET
    usb = json.loads(committed(PARENT,MANIFEST.parent/manifest["usb"]))
    drc = json.loads(committed(PARENT,MANIFEST.parent/manifest["drc"]))
    assert len(drc["unconnected_items"]) == manifest["remaining_minimum_joins"]
    assert len(drc["violations"]) == manifest["drc_counts"]["via_dangling"]
    assert all(v["type"] == "via_dangling" for v in drc["violations"])
    assert usb["layout_sha256"] == manifest["sha256"]
    assert usb["validated_layout_pairs"] == len(manifest["verified_pairs"])
    assert usb["validated_selector_pairs"] == 4
    result = {
        "parent": PARENT, "z_source": J3, "thermal_source": THERMAL,
        "inputs_sha256": inputs, "datum_xy": XY, "window_xy": (47,14,70,40),
        "daughter_outline_xy": polygon, "daughter_mean_window": mean_band,
        "daughter_conservative_underside_z": roof, "pads_f_cu": pads,
        "footprint_boxes": boxes, "model_obstacles_xyz": obstacles,
        "cable_diameter_mm": 2*RADIUS, "pose_error_mm": ERROR, "target_clearance_mm": TARGET,
        "minimum_static_radius_mm": 4.5, "routes": checks,
        "south_west_courtyard_sensitivity": sensitivity,
        "clip_scenarios": clips,
        "plug_screen": {"box_xyz": plug_box, "limiting_base_obstacle": plug_ref,
                        "base_clearance_after_pose": plug_gap-ERROR,
                        "daughter_clearance_after_pose": roof-2.55-ERROR},
 "extraction": pull, "shaft_approaches": tool_access(obstacles),
        "checkpoint_archived": {"unconnected": len(drc["unconnected_items"]),
                                "drc_counts": manifest["drc_counts"],
                                "layout_pairs": len(manifest["verified_pairs"]),
                                "usb_pairs": usb["validated_selector_pairs"],
                                "net_closures": 0},
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
