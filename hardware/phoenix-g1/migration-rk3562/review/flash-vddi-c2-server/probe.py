"""Generate and validate disposable FLASH launch witnesses with KiCad Python 10."""
import collections
import hashlib
import itertools
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

ROOT = Path(sys.argv[1]).resolve()  # Private copy of migration-rk3562.
OUT = Path(sys.argv[2]).resolve()  # Private output directory, outside the checkout.
LAYOUT = ROOT / "experiments/phy-power-parallel"
MANIFEST = LAYOUT / "layout-eth-cfg-ext-lcsc.json"
CHECKPOINT = json.loads(MANIFEST.read_text())
SOURCE = LAYOUT / CHECKPOINT["board"]
INITIAL_HASH = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
TARGETS = {"C2": ("C1", "C3", "B2", "D2"), "C4": ("C3", "C5", "B4", "D4"),
           "N2": ("N1", "N3", "M2", "P2"), "N5": ("N4", "N6", "M5", "P5")}
GROUNDS = ("A6", "E7", "G5", "H10", "J5", "K8", "P4", "P6")
CAP_STUB = "4f8427f4-8385-4701-aae6-fa62d09d4ee2"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def vector(x, y):
    return pcb.VECTOR2I(round(x * 1e6), round(y * 1e6))


def xy(point):
    return [point.x / 1e6, point.y / 1e6]


def uid(item):
    return item.m_Uuid.AsString()


def pad(board, ref):
    footprint, number = ref.split(".")
    return board.FindFootprintByReference(footprint).FindPadByNumber(number)


def track(board, net, layer, start, end):
    item = pcb.PCB_TRACK(board)
    item.SetStart(start)
    item.SetEnd(end)
    item.SetWidth(200000)
    item.SetLayer(layer)
    board.Add(item)
    item.SetNet(net.GetNet())
    return item


def via(board, net, at):
    item = pcb.PCB_VIA(board)
    item.SetViaType(pcb.VIATYPE_THROUGH)
    item.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
    item.SetWidth(450000)
    item.SetDrill(200000)
    item.SetPosition(at)
    board.Add(item)
    item.SetNet(net.GetNet())
    return item


def signatures(report):
    return {
        (entry["type"], entry["severity"],
         tuple(sorted((item["uuid"], item["pos"]["x"], item["pos"]["y"])
                      for item in entry["items"])))
        for entry in report["violations"]
    }


def drc(board_path, report_path, refill=False):
    options = ["--refill-zones", "--save-board"] if refill else []
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o",
                    str(report_path), *options, str(board_path)], check=True, stdout=sys.stderr)
    return json.loads(report_path.read_text())


def linked(board, first, second):
    return uid(pad(board, second)) in {
        uid(item) for item in board.GetConnectivity().GetConnectedItems(pad(board, first))
    }


def footprint_rings(board):
    rings = {}
    for number, neighbors in TARGETS.items():
        anchor = pad(board, "U8001." + number)
        items = [pad(board, "U8001." + name) for name in neighbors]
        for land in [anchor, *items]:
            assert xy(land.GetSize()) == [0.25, 0.25]
            assert land.GetShape() == pcb.PAD_SHAPE_CIRCLE
            assert land.IsOnLayer(pcb.B_Cu) and not land.IsOnLayer(pcb.F_Cu)
        for land in items:
            assert land.GetNetCode() != anchor.GetNetCode()
            assert math.dist(xy(land.GetPosition()), xy(anchor.GetPosition())) == 0.5
        rings[number] = [
            {"pad": land.GetNumber(), "uuid": uid(land), "xy_mm": xy(land.GetPosition()),
             "net": land.GetNetname()} for land in [anchor, *items]
        ]
    diagonal = math.dist(rings["C2"][1]["xy_mm"], rings["C2"][3]["xy_mm"])
    return {"lands": rings, "diagonal_mm": round(diagonal, 6),
            "maximum_track_mm": round(diagonal - 0.25 - 2 * 0.2, 6),
            "maximum_centered_via_mm": 0.35}


def coupon(name, baseline_signatures):
    directory = OUT / name
    directory.mkdir()
    destination = directory / SOURCE.name
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(SOURCE.with_suffix(ext), destination.with_suffix(ext))
    libraries = SOURCE.with_name("fp-lib-table").read_text()
    destination.with_name("fp-lib-table").write_text(
        libraries.replace("${KIPRJMOD}", str(SOURCE.parent)))
    board = pcb.LoadBoard(str(SOURCE))
    c2 = pad(board, "U8001.C2")
    cap = pad(board, "C8001.1")
    objects = {}
    if name in ("pose", "relocated", "pose-south"):
        # Preserve the second segment and PTH of the existing GND branch.
        y = 13.55 if name == "pose-south" else 13.35
        cap.GetParentFootprint().SetPosition(vector(30.45, y))
        stub = next(item for item in board.GetTracks() if uid(item) == CAP_STUB)
        stub.SetStart(pad(board, "C8001.2").GetPosition())
        objects["C8001.2-restored-stub"] = stub
    if name == "surface":
        # Exit between C1 and B2 through the midpoint of the diagonal.
        for index, (start, end) in enumerate(itertools.pairwise([
                c2.GetPosition(), vector(34.5, 12.0), cap.GetPosition()])):
            label = f"{name}-{index}"
            objects[label] = track(board, c2, pcb.B_Cu, start, end)
    elif name in ("in3", "relocated"):
        start = c2.GetPosition()
        if name == "relocated":
            start = vector(35.175, 11.325)
            objects["offset-escape"] = track(
                board, c2, pcb.B_Cu, c2.GetPosition(), start)
        for label, point in (("c2-via", start), ("cap-via", cap.GetPosition())):
            objects[label] = via(board, c2, point)
        objects["in3-link"] = track(board, c2, pcb.In3_Cu,
                                    start, cap.GetPosition())
    elif name == "ground":
        for number in ("C4", "N2", "N5"):
            land = pad(board, "U8001." + number)
            objects[number] = via(board, land, land.GetPosition())
    ids = {label: uid(item) for label, item in objects.items()}
    for item in objects.values():
        for point in (item.GetStart(), item.GetEnd()):
            x, y = xy(point)
            assert 29.3 <= x <= 38.7 and 5.3 <= y <= 14.7
    pcb.SaveBoard(str(destination), board)
    text = destination.read_text()
    for label, old_id in ids.items():
        if old_id != CAP_STUB:
            ids[label] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/flash-vddi/{name}/{label}"))
            text = text.replace(old_id, ids[label])
    destination.write_text(text)
    report = drc(destination, directory / "drc.json", refill=True)
    reloaded = pcb.LoadBoard(str(destination))
    reloaded.BuildConnectivity()
    tracks = {uid(item): item for item in reloaded.GetTracks()}
    return {"objects": {
                label: {"uuid": key, "net": tracks[key].GetNetname(),
                        "start_mm": xy(tracks[key].GetStart()),
                        "end_mm": xy(tracks[key].GetEnd())}
                for label, key in ids.items()},
            "C8001_pads_mm": {number: xy(pad(reloaded, "C8001." + number).GetPosition())
                              for number in ("1", "2")},
            "added_drc": sorted(signatures(report) - baseline_signatures),
            "removed_drc": sorted(baseline_signatures - signatures(report)),
            "drc_counts": dict(collections.Counter(v["type"] for v in report["violations"])),
            "open_items_diagnostic_only": len(report["unconnected_items"]),
            "pairs_retained": sum(linked(reloaded, a, b) for a, b in CHECKPOINT["verified_pairs"]),
            "C8001_2_connected_ground_pads": [
                number for number in GROUNDS if linked(reloaded, "C8001.2", "U8001." + number)],
            "local_connectivity_diagnostic_only": {
                number: linked(reloaded, "U8001." + number,
                               "C8001.1" if number == "C2" else "C8001.2")
                for number in TARGETS}}


def main():
    assert sha(SOURCE) == CHECKPOINT["sha256"] == INITIAL_HASH
    parent = json.loads((LAYOUT / CHECKPOINT["parent_checkpoint"]).read_text())
    assert sha(LAYOUT / parent["board"]) == parent["sha256"] == CHECKPOINT["parent_sha256"]
    board = pcb.LoadBoard(str(SOURCE))
    board.BuildConnectivity()
    rules = json.loads(SOURCE.with_suffix(".kicad_pro").read_text())
    assert rules["board"]["design_settings"]["rules"]["min_via_diameter"] == 0.45
    assert rules["board"]["design_settings"]["rules"]["min_through_hole_diameter"] == 0.20
    assert next(c["clearance"] for c in rules["net_settings"]["classes"]
                if c["name"] == "Default") == 0.20
    assert len(CHECKPOINT["verified_pairs"]) == 917
    assert all(linked(board, a, b) for a, b in CHECKPOINT["verified_pairs"])
    for number in TARGETS:
        assert not linked(board, "U8001." + number, "C8001.1" if number == "C2" else "C8001.2")
    archived = json.loads((LAYOUT / CHECKPOINT["drc"]).read_text())
    baseline = drc(SOURCE, OUT / "baseline-drc.json")
    baseline_signatures = signatures(baseline)
    assert baseline_signatures == signatures(archived)
    assert len(baseline_signatures) == 121
    assert len(baseline["unconnected_items"]) == 289
    result = {
        "manifest_sha256": sha(MANIFEST), "pcb_sha256": sha(SOURCE),
        "parent_pcb_sha256": parent["sha256"], "kicad_version": pcb.Version(),
        "baseline": {"open_items": len(baseline["unconnected_items"]),
                     "drc_signatures_match_archive": len(baseline_signatures),
                     "pairs_retained": len(CHECKPOINT["verified_pairs"])},
        "geometry": footprint_rings(board),
        "witnesses": {name: coupon(name, baseline_signatures)
                      for name in ("surface", "in3", "pose", "relocated", "pose-south", "ground")},
        "accepted_joins": 0,
    }
    for name in ("surface", "in3", "relocated", "ground"):
        assert result["witnesses"][name]["added_drc"], name
    assert sha(SOURCE) == INITIAL_HASH
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
