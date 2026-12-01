"""Screen the batch13 storage/radio/peripheral joins with KiCad Python 10."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
HARDWARE = REVIEW.parents[2]
TOOLS = HARDWARE / "tools"
EXPERIMENTS = HARDWARE / "migration-rk3562" / "experiments"
LAYOUT = EXPERIMENTS / "phy-power-parallel"
CHECKPOINT = LAYOUT / "layout-batch13.json"
USB = EXPERIMENTS / "usb-current-selector" / "verify_layout_delta.py"
CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
sys.path.insert(0, str(TOOLS))

from check_changed_via_returns import compare
from drc_regression import introduced
from make_join_checkpoint import island_pads, pad_of
from pcb_preservation import verify_preservation


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def drc(path):
    output = path.with_suffix(".drc.json")
    subprocess.run([CLI, "pcb", "drc", "--format", "json", "-o", str(output), str(path)],
                   check=True, capture_output=True)
    return json.loads(output.read_text())


def setup_project(source, destination):
    destination.mkdir(parents=True, exist_ok=True)
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(source.with_suffix(suffix), destination)
    library = (source.parent / "fp-lib-table").read_text()
    relocated = library.replace("${KIPRJMOD}", str(source.parent))
    original_root = "/Users/alessandrolaplaca/Documents/Phoenix/hardware/phoenix-g1"
    (destination / "fp-lib-table").write_text(relocated.replace(original_root, str(HARDWARE)))


def verify_pairs(board, pairs):
    board.BuildConnectivity()
    for a, z in pairs:
        assert z in island_pads(board, pad_of(board, a)), (a, z)


def targets(baseline):
    for join in baseline["unconnected_items"]:
        a, z = join["items"]
        descriptions = [a["description"], z["description"]]
        net = re.search(r"\[(.*?)\]", descriptions[0])[1]
        if any(re.search(r" di U1\b", label) for label in descriptions):
            continue
        if net == "GND" and not any("di U8001 " in label for label in descriptions):
            continue
        if re.fullmatch(r"EMMC_(CMD|VDDI|CLK|IO_1V8)|WIFI_(XTAL_OUT|XOUT|XIN)|I2C0_S(DA|CL)|GND", net):
            yield net, a["uuid"], z["uuid"], descriptions
    for resistor, terminal, net in (("R2010", "18", "D0"), ("R2011", "19", "D1"),
                                    ("R2013", "15", "D3"), ("R2014", "16", "CMD")):
        yield f"WIFI_{net}", f"{resistor}.1", f"U25.{terminal}", [f"{resistor}.1", f"U25.{terminal}"]


def screen(source, root, target):
    net, a, z, labels = target
    attempts = []
    first_layers = "B" if net.startswith("EMMC") or (a.startswith("R201")) else "F,B"
    for spacing in (".2", ".0762"):
        for layers in (first_layers, "F,In2,In3,B"):
            name = f"{net}-{a}-{spacing}-{layers}"
            run = root / name
            setup_project(source, run)
            candidate = run / source.name
            grid = ".05" if a.startswith("R201") else ".025"
            margin = "5" if a.startswith("R201") else "4"
            options = ["--layers", layers, "--guard", ".50", "--grid", grid,
                       "--margin", margin, "--lpddr-clearance", spacing]
            process = subprocess.run([sys.executable, str(TOOLS / "route_open_join.py"),
                                      str(source), str(candidate), "--a", a, "--b", z, *options],
                                     text=True, capture_output=True)
            result = json.loads(process.stdout.strip().splitlines()[-1])
            summary = {"options": options, "result": result["result"]}
            if result["result"] == "path":
                summary.update({"length_mm": result["length_mm"], "vias_mm": result["vias"]})
                if net == "WIFI_XTAL_OUT":
                    summary.update(verify_oscillator_fragment(source, candidate))
            attempts.append(summary)
            if result["result"] == "path":
                break
    return {"net": net, "ends": [a, z], "description": labels, "attempts": attempts}


def route_reference(board, old_board):
    old_ids = {t.m_Uuid.AsString() for t in old_board.GetTracks()}
    layers = {pcb.F_Cu: pcb.In1_Cu, pcb.In2_Cu: pcb.In1_Cu,
              pcb.B_Cu: pcb.In4_Cu, pcb.In3_Cu: pcb.In4_Cu}
    planes = {}
    for layer, adjacent in layers.items():
        plane = pcb.SHAPE_POLY_SET()
        for zone in board.Zones():
            if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(adjacent):
                plane.BooleanAdd(zone.GetFilledPolysList(adjacent))
        planes[layer] = plane
    copper = {layer: pcb.SHAPE_POLY_SET() for layer in layers}
    for track in board.GetTracks():
        if track.m_Uuid.AsString() in old_ids or isinstance(track, pcb.PCB_VIA):
            continue
        polygon = pcb.SHAPE_POLY_SET()
        layer = track.GetLayer()
        track.TransformShapeToPolygon(polygon, layer, 0, 500, pcb.ERROR_OUTSIDE)
        copper[layer].BooleanAdd(polygon)
    out = {}
    for layer, polygon in copper.items():
        area = polygon.Area() / 1e12
        if area:
            polygon.BooleanSubtract(planes[layer])
            out[board.GetLayerName(layer)] = {
                "copper_area_mm2": area,
                "outside_adjacent_ground_mm2": polygon.Area() / 1e12,
            }
    return out


def verify_oscillator_fragment(source, candidate):
    parent = pcb.LoadBoard(str(source))
    reloaded = pcb.LoadBoard(str(candidate))
    baseline_drc = json.loads(source.with_name("drc.json").read_text())
    candidate_drc = drc(candidate)
    pair = ["R2004.2", "Y2002.3"]
    verify_pairs(reloaded, [pair])
    return {
        "connected_pair": pair,
        "native_drc_added": [v["type"] for v in introduced(baseline_drc, candidate_drc)],
        "minimum_joins": len(candidate_drc["unconnected_items"]),
        "preservation": verify_preservation(parent, reloaded),
        "old_route_reference_samples": compare(parent, reloaded)["samples_by_net_and_layer"],
        "new_route_reference_area": route_reference(reloaded, parent),
        "rejected": "Long two-barrel fragment with no viable complete local oscillator layout."
    }


def placement_screen(source, spec):
    script = REVIEW / "screen_radio_placements.py"
    result = subprocess.run([sys.executable, str(script), str(source), *spec.split()],
                            check=True, text=True, capture_output=True)
    return json.loads(result.stdout.strip().splitlines()[-1])


def main():
    checkpoint = json.loads(CHECKPOINT.read_text())
    source = LAYOUT / checkpoint["board"]
    assert digest(source) == checkpoint["sha256"]
    expected = json.loads(source.with_name("drc.json").read_text())
    verify_pairs(pcb.LoadBoard(str(source)), checkpoint["verified_pairs"])
    with tempfile.TemporaryDirectory(prefix="phoenix-peripheral-screen-") as tmp:
        root = Path(tmp)
        setup_project(source, root / "reloaded")
        copied = root / "reloaded" / source.name
        shutil.copy2(source, copied)
        actual = drc(copied)
        assert not introduced(expected, actual) and not introduced(actual, expected)
        assert len(actual["unconnected_items"]) == checkpoint["remaining_minimum_joins"]
        usb = root / "usb.json"
        subprocess.run([sys.executable, str(USB), str(CHECKPOINT), "--output", str(usb)],
                       check=True, capture_output=True)
        with ThreadPoolExecutor(max_workers=5) as workers:
            trials = list(workers.map(lambda target: screen(source, root, target), targets(expected)))
            specs = ("R2010 18 R2012 2", "R2011 19 R2012 2", "R2013 15 R2012 2",
                     "R2014 16 R2012 2", "C2008 10 U25 3")
            placement = list(workers.map(lambda spec: placement_screen(source, spec), specs))
        report = {
            "parent_checkpoint": CHECKPOINT.name,
            "parent_sha256": checkpoint["sha256"],
            "parent_minimum_joins": len(actual["unconnected_items"]),
            "parent_open_nets": checkpoint["open_nets"],
            "parent_drc_finding_counts": dict(Counter(v["type"] for v in actual["violations"])),
            "parent_pairs_verified": len(checkpoint["verified_pairs"]),
            "parent_usb": json.loads(usb.read_text()),
            "native_cad_version": pcb.Version(),
            "approved_trials": [],
            "trials": trials,
            "rear_passive_placement_trials": placement,
        }
        (REVIEW / "screen.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
