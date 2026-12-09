"""Audit the reloaded C1612 trial; optionally build the private USB combination."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb

from route import GROUND_VIA, OLD_RETURN, PARENT, point, uid

stage = Path(sys.argv[1]).resolve()
layout = stage / "hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import check_connectivity, records, write_combined_layout

parent_path = stage / "phy-joint.kicad_pcb"
candidate_path = stage / "candidato/phy-joint.kicad_pcb"
combined_path = stage / "usb/phy-joint.kicad_pcb"


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    board = pcb.LoadBoard(str(path))
    board.BuildConnectivity()
    return board


def pad(board, reference):
    part, number = reference.split(".")
    return board.FindFootprintByReference(part).FindPadByNumber(number)


def objects(board, item, flags=0):
    return {uid(obj) for obj in board.GetConnectivity().GetConnectedItems(item, flags)}


def partitions(board, ignored=()):
    pads = {uid(pad): pad for part in board.GetFootprints() for pad in part.Pads()
            if pad.GetNetCode() > 0 and uid(pad) not in ignored}
    pending = set(pads)
    groups = set()
    while pending:
        key = min(pending)
        group = (objects(board, pads[key]) | {key}) & pads.keys()
        pending -= group
        groups.add(frozenset(group))
    return groups


def signatures(report):
    return Counter((v["type"], v["severity"], tuple(sorted(
        (i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in v["items"])))
        for v in report["violations"])


def counts(report):
    return Counter(v["type"] for v in report["violations"])


def poly_hash(board, layer):
    def ring(chain):
        return [tuple(chain.CPoint(i)) for i in range(chain.PointCount())]

    polygons = []
    for zone in board.Zones():
        if zone.GetNetname() != "GND" or not zone.HasFilledPolysForLayer(layer):
            continue
        poly = zone.GetFilledPolysList(layer)
        polygons.extend((ring(poly.COutline(i)), [ring(poly.CHole(i, j))
                        for j in range(poly.HoleCount(i))]) for i in range(poly.OutlineCount()))
    assert polygons
    return hashlib.sha256(json.dumps(polygons).encode()).hexdigest()


def assert_pairs(board, pairs):
    for first, second in pairs:
        assert uid(pad(board, second)) in objects(board, pad(board, first)), (first, second)


def main():
    manifest = read(layout / "layout-eth-cfg-ext-lcsc.json")
    pairs = manifest["verified_pairs"]
    assert len(pairs) == 917
    assert sha(parent_path) == PARENT == manifest["sha256"]
    if sys.argv[2:] == ["--combine"]:
        shared = read(layout / "layout-pmic-image-c468.json")
        old = layout / shared["board"]
        usb = selector / "phy-joint.kicad_pcb"
        usb_metadata = read(selector / "verification.json")
        assert sha(old) == shared["sha256"] == usb_metadata["parent"]
        assert sha(usb) == usb_metadata["pcb_sha256"]
        moved = write_combined_layout(old, candidate_path, usb, combined_path)
        assert set(moved) == set(read(stage / "usb.json")["changed_footprint_poses"]) | {"C1612"}
        return

    baseline = read(stage / "drc.json")
    candidate_drc = read(candidate_path.with_name("drc.json"))
    assert signatures(baseline) == signatures(candidate_drc)
    assert counts(candidate_drc) == {"via_dangling": 121}
    assert len(baseline["unconnected_items"]) == 289
    assert len(candidate_drc["unconnected_items"]) == 288
    assert sha(candidate_path) == sha(stage / "repeat/phy-joint.kicad_pcb")
    for suffix in ("pro", "dru"):
        assert sha(parent_path.with_suffix(".kicad_" + suffix)) == sha(
            candidate_path.with_suffix(".kicad_" + suffix))
    parent = load(parent_path)
    candidate = load(candidate_path)
    a, g = (pad(candidate, ref) for ref in ("C1612.1", "C1612.2"))
    via = next(t for t in candidate.GetTracks() if uid(t) == GROUND_VIA)
    old = next(t for t in parent.GetTracks() if uid(t) == OLD_RETURN)
    before, after = (records(path.read_text()) for path in (parent_path, candidate_path))
    cap_id = uid(candidate.FindFootprintByReference("C1612"))
    assert before.keys() - after.keys() == {OLD_RETURN}
    assert {key for key in before.keys() & after.keys() if before[key] != after[key]} == {cap_id}
    additions = after.keys() - before.keys()
    assert len(additions) == 3 and all(after[key].startswith("\t(segment\n") for key in additions)
    contacts = sorted(uid(item) for item in
                      [*parent.GetTracks(), *(p for f in parent.GetFootprints() for p in f.Pads())]
                      if uid(item) != OLD_RETURN and item.GetNetname() == "GND"
                      and item.IsOnLayer(pcb.B_Cu)
                      and old.GetEffectiveShape(pcb.B_Cu).Collide(item.GetEffectiveShape(pcb.B_Cu), 0))
    assert contacts == sorted([uid(g), "ee7da055-d85f-4154-9845-aad04a5baef7",
                               "eff79721-f620-46d1-ad60-51985d045736"])
    old_group = partitions(parent, (uid(a), uid(g)))
    parent.Remove(old)
    parent.BuildConnectivity()
    assert partitions(parent, (uid(a), uid(g))) == old_group
    assert partitions(candidate, (uid(a), uid(g))) == old_group
    assert_pairs(candidate, [*pairs, ("C1612.1", "C1610.1"), ("C1612.1", "C1614.1"),
                             ("C1612.2", "C1614.2")])
    assert GROUND_VIA in objects(candidate, g)
    assert via.GetPosition() == point(54, 21.8)
    endpoints = [t for t in candidate.GetTracks() if uid(t) in additions]
    assert any(t.GetNetname() == "GND" and t.GetEnd() == via.GetPosition() for t in endpoints)
    plane_hashes = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        plane_hash = poly_hash(candidate, layer)
        assert plane_hash == poly_hash(parent, layer)
        plane_hashes[candidate.GetLayerName(layer)] = plane_hash

    residual = [item["items"] for item in candidate_drc["unconnected_items"]
                if any(entry["uuid"] in additions and "VDD_LOGIC" in entry["description"]
                       for entry in item["items"])]
    assert len(residual) == 1
    assert any(entry["uuid"] == "4ffbc8fb-a055-4326-a3ac-97dbe7bdd6d8" for entry in residual[0])
    access = read(stage / "access/drc.json")
    access_delta = signatures(access) - signatures(candidate_drc)
    assert len(access_delta) == 1 and next(iter(access_delta))[0] == "track_dangling"
    assert not (signatures(candidate_drc) - signatures(access))
    assert len(access["unconnected_items"]) == 288

    combined = load(combined_path)
    check_connectivity(combined, pairs)
    combined_drc = read(combined_path.with_name("drc.json"))
    assert signatures(combined_drc) == signatures(candidate_drc)
    assert len(combined_drc["unconnected_items"]) == 288
    trial_results = {}
    for name in ("nominale", "sud-ortogonale", "sud-diagonale", "sud-est-diagonale", "candidato"):
        report = read(stage / name / "drc.json")
        trial_results[name] = {
            "violations": dict(Counter(key[0] for key in
                                       (signatures(report) - signatures(baseline)).elements())),
            "open": len(report["unconnected_items"]),
            "sha256": sha(stage / name / parent_path.name),
        }

    result = {
        "parent_git": "ab8873555671c71e396678ca0be54854265abeb7",
        "parent_pcb_sha256": sha(parent_path),
        "candidate_sha256": sha(candidate_path),
        "repeat_byte_identical": True,
        "drc_uuid_xy_preserved": 121,
        "new_drc": 0,
        "layout_pairs": len(pairs),
        "usb_selector_pairs": 4,
        "open_drc": [289, 288],
        "open_nets": [len({group[0]["description"].split("[")[1].split("]")[0]
                           for group in (entry["items"] for entry in report["unconnected_items"])})
                      for report in (baseline, candidate_drc)],
        "fixed_pad_islands": len(old_group),
        "fixed_in1_in4_fill_sha256": plane_hashes,
        "old_return_contacts": contacts,
        "removed": OLD_RETURN,
        "c1612_uuid": cap_id,
        "added": sorted(additions),
        "existing_ground_via": GROUND_VIA,
        "load_residual": residual,
        "access_probe": {"end_mm": [52.22, 20.95], "width_mm": .20, "new_drc": ["track_dangling"]},
        "trials": trial_results,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
