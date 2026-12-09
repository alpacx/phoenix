"""Replay relocated C1616 and direct VDD_GPU feed on native KiCad copies."""
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

layout = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, digest, records, write_combined_layout

manifest = json.loads((layout / "layout-c1612-r1503.json").read_text())
source = layout / manifest["board"]
out = Path(sys.argv[1]).resolve()
out.mkdir()
assert digest(source) == manifest["sha256"]


def project(name):
    folder = out / name
    folder.mkdir()
    for ext in (".kicad_pro", ".kicad_dru"):
        key = source.with_suffix(ext)
        shutil.copyfile(key, folder / key.name)
    table = (source.parent / "fp-lib-table").read_text()
    (folder / "fp-lib-table").write_text(table.replace("${KIPRJMOD}", str(source.parent)))
    return folder / source.name


def measure(path, refill=False):
    report = path.parent / "drc.json"
    options = ["--refill-zones", "--save-board"] if refill else []
    subprocess.run([CLI, "pcb", "drc", *options, "--format", "json", "-o", report, path], check=True)
    data = json.loads(report.read_text())
    violations = Counter(
        (marker["type"], marker["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in marker["items"]
        ))) for marker in data["violations"]
    )
    openings = Counter(
        re.search(r"\[([^]]+)\]", marker["items"][0]["description"])[1]
        for marker in data["unconnected_items"]
    )
    return violations, openings


def point(x, y):
    return pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y))


def connected(board, first, second):
    return second.m_Uuid.AsString() in {
        item.m_Uuid.AsString() for item in board.GetConnectivity().GetConnectedItems(first)
    }


shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
parent = project("parent")
pcb.SaveBoard(str(parent), pcb.LoadBoard(str(source)))
base = measure(parent, refill=True)
assert base == measure(parent)
assert sum(base[1].values()) == 287 and sum(base[0].values()) == 121
evidence = {"checkpoint_sha256": digest(source), "baseline_openings": 287, "runs": {}}

# Both coupons relocate the back-side capacitor toward the source. The direct
# source feed takes an internal layer, while the tap uses the source transition.
for layer in (pcb.In2_Cu, pcb.In3_Cu):
    name = "feed-" + pcb.LoadBoard(str(parent)).GetLayerName(layer)
    path = project(name)
    board = pcb.LoadBoard(str(parent))
    cap = board.FindFootprintByReference("C1616")
    cap.SetPosition(point(53.3, 15.2))
    gpu = cap.FindPadByNumber("1").GetNetCode()
    gnd = cap.FindPadByNumber("2").GetNetCode()
    ids = {}

    def add(item):
        old = item.m_Uuid.AsString()
        ids[old] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/GPU-L402/{name}/{len(ids)}"))
        board.Add(item)

    def wire(net, copper, width, *points):
        for start, end in zip(points, points[1:]):
            track = pcb.PCB_TRACK(board)
            track.SetNetCode(net)
            track.SetLayer(copper)
            track.SetWidth(pcb.FromMM(width))
            track.SetStart(point(*start))
            track.SetEnd(point(*end))
            add(track)

    for x, y in ((53.7, 14.7), (46.25, 18.7)):
        via = pcb.PCB_VIA(board)
        via.SetViaType(pcb.VIATYPE_THROUGH)
        via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
        via.SetPosition(point(x, y))
        via.SetWidth(pcb.FromMM(0.6))
        via.SetDrill(pcb.FromMM(0.3))
        via.SetNetCode(gpu)
        add(via)

    wire(gpu, pcb.F_Cu, 0.5, (53.7, 14), (53.7, 14.7))
    wire(gpu, layer, 0.4, (53.7, 14.7), (50.25, 14.7), (46.25, 18.7))
    wire(gpu, pcb.B_Cu, 0.25, (52.82, 15.2), (53.2, 15.2), (53.7, 14.7))
    wire(gnd, pcb.B_Cu, 0.25, (53.78, 15.2), (54.1, 15.2), (54.7, 15.8))

    pcb.SaveBoard(str(path), board)
    native = path.read_text()
    for old, stable in ids.items():
        native = native.replace(old, stable)
    path.write_text(native)
    prefill = measure(path)
    refilled = measure(path, refill=True)
    updated = measure(path)
    board = pcb.LoadBoard(str(path))
    board.BuildConnectivity()
    footprint = board.FindFootprintByReference
    cap = footprint("C1616")
    source_pad = footprint("L402").FindPadByNumber("2")
    trunk_uuid = "bb0b1994-8ff5-4377-83c9-99bc4f3bc387"
    ground_uuid = "d9673ec2-4883-4998-849d-ff9be8c3b33b"
    tracks = {t.m_Uuid.AsString(): t for t in board.GetTracks()}
    combined = out / (name + "-usb")
    combined.mkdir()
    combined /= source.name
    write_combined_layout(shared, path, selector / source.name, combined)
    check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])
    ref = pcb.LoadBoard(str(parent))
    plane_loss = {}
    ddr_loss = {}
    for reference, copper_layers in (
        (pcb.In1_Cu, (pcb.F_Cu, pcb.In2_Cu)),
        (pcb.In4_Cu, (pcb.B_Cu, pcb.In3_Cu)),
    ):
        def ground(pcb_board):
            merged = pcb.SHAPE_POLY_SET()
            for zone in pcb_board.Zones():
                if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(reference):
                    merged.BooleanAdd(zone.GetFilledPolysList(reference))
            return merged

        lost = ground(ref)
        lost.BooleanSubtract(ground(board))
        key = board.GetLayerName(reference)
        plane_loss[key] = round(lost.Area() / 1e12, 9)
        ddr_loss[key] = {}
        for track in ref.GetTracks():
            if track.GetClass() != "PCB_TRACK" or track.GetLayer() not in copper_layers:
                continue
            if not track.GetNetname().startswith("LPDDR4_"):
                continue
            bounds = track.GetBoundingBox()
            if not bounds.Intersects(pcb.BOX2I(point(44.5, 12.5), point(11, 7.5))):
                continue
            copper = pcb.SHAPE_POLY_SET()
            track.TransformShapeToPolygon(copper, track.GetLayer(), 0, 500, pcb.ERROR_OUTSIDE)
            copper.BooleanIntersection(lost)
            if copper.Area():
                ddr_loss[key][track.m_Uuid.AsString()] = round(copper.Area() / 1e12, 9)
    evidence["runs"][name] = {
        "openings": sum(updated[1].values()),
        "gpu_openings_before_after": [base[1]["VDD_GPU"], updated[1]["VDD_GPU"]],
        "source_to_trunk": connected(board, source_pad, tracks[trunk_uuid]),
        "source_to_cap": connected(board, source_pad, cap.FindPadByNumber("1")),
        "cap_to_ground_via": connected(board, cap.FindPadByNumber("2"), tracks[ground_uuid]),
        "new_drc_count_before_refill": sum((prefill[0] - base[0]).values()),
        "new_after_refill": sorted((updated[0] - base[0]).elements()),
        "new_drc_count_before_final_reload": sum((refilled[0] - base[0]).values()),
        "lost_after_refill": sorted((base[0] - updated[0]).elements()),
        "ground_plane_loss_mm2": plane_loss,
        "ddr_track_reference_loss_mm2_by_uuid": ddr_loss,
        "verified_prior_pairs": len(manifest["verified_pairs"]),
        "verified_usb_pairs": 4,
        "pcb_sha256": digest(path),
    }

(out / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
