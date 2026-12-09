"""Audit the private coupon against an exact parent and the USB selector."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb

from coupon import CAPS, OLD_C1502_RETURN, TRACK_C1501, VIA_C1501, connected, parent, pad

ROOT = Path(__file__).resolve().parent
SELECTOR = ROOT / "hardware/phoenix-g1/migration-rk3562/experiments/usb-current-selector"
sys.path.insert(0, str(SELECTOR))
from verify_layout_delta import check_connectivity, records, write_combined_layout

PCB = "phy-joint.kicad_pcb"
CAP_LINKS = (("C1501", 1, "Y1", 1), ("C1502", 1, "Y1", 3),
             ("C1501", 2, "Y1", 2), ("C1502", 2, "Y1", 4))


def load(name):
    return json.loads((ROOT / name).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signatures(report, group):
    return Counter((v["type"], v["severity"], tuple(sorted(
        (i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in v["items"])))
        for v in report[group])


def delta(before, after, key):
    a, b = signatures(before, key), signatures(after, key)
    return dict(added=sorted((b-a).elements()), removed=sorted((a-b).elements()),
                retained=(a & b).total())


def open_nets(report):
    return Counter(v["items"][0]["description"].split("[", 1)[1].split("]", 1)[0]
                   for v in report["unconnected_items"])


def load_board(path):
    b = pcb.LoadBoard(str(path))
    b.BuildConnectivity()
    return b


def check_pair(board, a, n, b, m):
    assert pad(board, b, m).m_Uuid.AsString() in connected(board, pad(board, a, n)), (a, n, b, m)


def pad_groups(board):
    pads = {q.m_Uuid.AsString(): q for f in board.GetFootprints()
            for q in f.Pads() if q.GetNetCode() > 0}
    pending = set(pads)
    groups = {}
    while pending:
        first = min(pending)
        members = frozenset((connected(board, pads[first]) | {first}) & pending)
        groups.update(dict.fromkeys(members, members))
        pending.difference_update(members)
    return groups


def ground_planes(board):
    def ring(chain):
        return [tuple(chain.CPoint(i)) for i in range(chain.PointCount())]

    hashes = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        polygons = []
        for zone in board.Zones():
            if zone.GetNetname() != "GND" or not zone.HasFilledPolysForLayer(layer):
                continue
            poly = zone.GetFilledPolysList(layer)
            polygons.extend((ring(poly.COutline(i)), [ring(poly.CHole(i, j))
                             for j in range(poly.HoleCount(i))]) for i in range(poly.OutlineCount()))
        hashes[board.GetLayerName(layer)] = hashlib.sha256(json.dumps(polygons).encode()).hexdigest()
    return hashes


def reference_plane(board, layer):
    result = pcb.SHAPE_POLY_SET()
    for zone in board.Zones():
        if zone.GetNetname() == "GND" and zone.HasFilledPolysForLayer(layer):
            result.BooleanAdd(zone.GetFilledPolysList(layer))
    return result


def geometry(board, base, added, rows):
    new_tracks = [t for t in board.GetTracks() if t.m_Uuid.AsString() in added]
    in1 = reference_plane(board, pcb.In1_Cu)
    plane_delta = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        old = reference_plane(base, layer)
        new = reference_plane(board, layer)
        old_only = pcb.SHAPE_POLY_SET(old)
        old_only.BooleanSubtract(new)
        new.BooleanSubtract(old)
        plane_delta[board.GetLayerName(layer)] = dict(
            lost_mm2=old_only.Area()/1e12, gained_mm2=new.Area()/1e12)
    coverage = []
    for track in new_tracks:
        outline = pcb.SHAPE_POLY_SET()
        track.TransformShapeToPolygon(outline, pcb.F_Cu, 0, 1000, pcb.ERROR_OUTSIDE)
        total = outline.Area()
        outline.BooleanSubtract(in1)
        coverage.append(dict(net=track.GetNetname(), start=list(track.GetStart()), end=list(track.GetEnd()),
                             in1_coverage_pct=100*(1-outline.Area()/total)))
    bounds = {}
    for row in rows:
        footprint = board.FindFootprintByReference(row["ref"])
        box = footprint.GetBoundingBox(False, False)
        bounds[row["ref"]] = [u/1e6 for u in (box.GetX(), box.GetY(), box.GetRight(), box.GetBottom())]
    return dict(plane_delta_mm2=plane_delta, reference_coverage=sorted(
        coverage, key=lambda row: (row["net"], row["start"], row["end"])),
        footprint_bounds_mm=bounds)


def model(length_in, length_out):
    # Historical XTAL24-LOAD-BUDGET, coupon via R1502.2, best straight-line reference.
    results = {}
    for stack, per_mm in (("3313", 0.166), ("7628", 0.113)):
        by_pin = {}
        for pin_pf in (0, 1, 2):
            def effective(cap):
                a = cap + 0.5 + pin_pf + per_mm * (length_in + 6.763 + 12.721)
                b = cap + 0.5 + pin_pf + per_mm * (length_out + 10.302 + 12.731 + 4.121)
                return a * b / (a + b) + 0.25
            by_pin[pin_pf] = dict(cl_pf=[effective(v) for v in (19, 20, 21)],
                                 high_corner_margin_pf=12-effective(21))
        results[stack] = dict(pin_pf=by_pin,
                              local_parasitic_pf=[per_mm*length_in, per_mm*length_out])
    return results


def main():
    before = ROOT / PCB
    baseline = load("baseline/refill.json")
    adopted = load("adopted-drc.json")
    assert len(baseline["unconnected_items"]) == len(adopted["unconnected_items"]) == 287
    assert signatures(baseline, "violations") == signatures(adopted, "violations")
    assert digest(ROOT/"baseline"/PCB) == digest(before)
    manifest = load("manifest.json")
    pairs = manifest["verified_pairs"]
    assert len(pairs) == 921 and pairs[-4:] == load("adopted-verification.json")["new_pad_pair_checks"]
    if sys.argv[1:] == ["--combine"]:
        assert digest(ROOT/"usb-common.kicad_pcb") == "02a1533baeddff4eacdbcbc8b6e6ea209aa1dd280f7ff08d73bccf7d0e228c8d"
        assert digest(ROOT/"usb-selector.kicad_pcb") == "3b39cf42dd30dd5c18a20fcce554d182d98656b10774aeb05a910601d339f05f"
        original = ROOT/"usb-common.kicad_pcb"
        selector = ROOT/"usb-selector.kicad_pcb"
        moved = write_combined_layout(original, ROOT/"candidate"/PCB, selector, ROOT/"usb"/PCB)
        baseline_moved = write_combined_layout(original, before, selector, ROOT/"baseline-usb"/PCB)
        assert {"C1612", "R1503"} <= set(baseline_moved), baseline_moved
        assert set(moved) - set(baseline_moved) == set(CAPS), (moved, baseline_moved)
        return
    base_board = parent()
    base_board.BuildConnectivity()
    old_groups = pad_groups(base_board)
    old_records = records(before.read_text())
    base_planes = ground_planes(base_board)
    rows = load("screen.json")["pairs"]["rame_GND+rame_GND"]["rows"]
    result = {}
    for label, base, index in (("candidate", baseline, 0), ("alternate", baseline, 1),
                               ("usb", load("baseline-usb/drc.json"), 0)):
        path = ROOT/label/PCB
        report = load(f"{label}/drc.json")
        b = load_board(path)
        assert signatures(report, "violations") == signatures(load(f"{label}/refill.json"), "violations")
        vdelta = delta(base, report, "violations")
        assert not vdelta["added"] and not vdelta["removed"], vdelta
        assert len(report["unconnected_items"]) == len(base["unconnected_items"])-2
        expected = open_nets(base)
        expected.subtract(("XIN24M", "XTAL24_DRIVE"))
        assert open_nets(report) == expected
        for link in CAP_LINKS:
            check_pair(b, *link)
        if label == "usb":
            check_connectivity(b, pairs)
        else:
            for a, z in pairs:
                check_pair(b, *a.split("."), *z.split("."))
        summary = dict(violations=vdelta, open_delta=delta(base, report, "unconnected_items"),
                       open_count=len(report["unconnected_items"]), open_nets=len(open_nets(report)),
                       historical_pairs=917, adopted_pairs=4, local_pairs=4,
                       usb_pairs=4 if label == "usb" else 0)
        if label != "usb":
            new_groups = pad_groups(b)
            assert all(group <= new_groups[key] for key, group in old_groups.items())
            new_records = records(path.read_text())
            removed = set(old_records)-set(new_records)
            added = set(new_records)-set(old_records)
            changed = {k for k in set(old_records) & set(new_records)
                       if old_records[k] != new_records[k]}
            assert removed == {TRACK_C1501, VIA_C1501, *OLD_C1502_RETURN}, removed
            assert len(added) == 4 and all(new_records[k].startswith("\t(segment") for k in added)
            assert changed == {b.FindFootprintByReference(r).m_Uuid.AsString() for r in CAPS}, changed
            summary.update(ground_planes_equal=ground_planes(b) == base_planes,
                           all_prior_pad_groups_preserved=True,
                           removed_objects=sorted(removed), changed_objects=sorted(changed))
            summary["geometry"] = geometry(b, base_board, added, rows[index])
            summary["load_screen"] = model(*(row["lengths_mm"][0] for row in rows[index]))
        result[label] = summary
    (ROOT/"verification.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()
