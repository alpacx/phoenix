"""Build and audit the private combined replay with KiCad Python."""
import json
import re
import sys

import pcbnew as pcb

from audit import (
    GROUND_VIA, OLD_RETURN, PARENT, assert_pairs, check_connectivity, load,
    objects, pad, partitions, poly_hash, read, records, sha, signatures, stage,
    uid, write_combined_layout,
)

LAYOUT = stage / "hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel"
SELECTOR = LAYOUT.parent / "usb-current-selector"
BOARD = "phy-joint.kicad_pcb"
MANIFEST = LAYOUT / "layout-eth-cfg-ext-lcsc.json"
PARENT_BOARD = stage / BOARD
CAP = read(stage / "evidence.json")
MEM = read(stage / "memory.json")["candidates"]["diagonal"]
NEW_PAIRS = [("C1612.1", "C1610.1"), ("C1612.1", "C1614.1"),
             ("C1612.2", "C1614.2"), ("R1503.2", "L403.2")]


def board_path(trial):
    return stage / trial / BOARD


def changes(before, after):
    return {key for key in before.keys() | after.keys() if before.get(key) != after.get(key)}


def build():
    assert sha(PARENT_BOARD) == PARENT == read(MANIFEST)["sha256"]
    assert sha(board_path("candidato")) == CAP["candidate_sha256"]
    assert sha(board_path("memory")) == MEM["sha256"]
    before, cap, mem = (records(path.read_text()) for path in
                        (PARENT_BOARD, board_path("candidato"), board_path("memory")))
    cap_keys = changes(before, cap)
    mem_keys = changes(before, mem)
    assert cap_keys == {CAP["c1612_uuid"], OLD_RETURN, *CAP["added"]}
    assert mem_keys == {MEM["footprint_uuid"], MEM["branch"]["uuid"]}
    assert cap_keys.isdisjoint(mem_keys)
    for first, second, result in (("candidato", "memory", "ab"), ("memory", "candidato", "ba")):
        write_combined_layout(PARENT_BOARD, board_path(first), board_path(second), board_path(result))
        merged = records(board_path(result).read_text())
        assert changes(before, merged) == cap_keys | mem_keys
        assert all(merged.get(key) == cap.get(key) for key in cap_keys)
        assert all(merged.get(key) == mem.get(key) for key in mem_keys)

    # Rebase the source access probe on the combined board without keeping it.
    write_combined_layout(board_path("candidato"), board_path("access"),
                          board_path("ab"), board_path("access"))

    shared = read(LAYOUT / "layout-pmic-image-c468.json")
    usb = read(SELECTOR / "verification.json")
    assert sha(LAYOUT / shared["board"]) == shared["sha256"] == usb["parent"]
    assert sha(SELECTOR / BOARD) == usb["pcb_sha256"]
    moved = write_combined_layout(LAYOUT / shared["board"], board_path("ab"),
                                  SELECTOR / BOARD, board_path("usb"))
    baseline_usb = read((LAYOUT / read(MANIFEST)["board"]).with_name("usb.json"))
    assert set(moved) == set(baseline_usb["changed_footprint_poses"]) | {"C1612", "R1503"}


def memory_access(board):
    start = pad(board, "R1503.1")
    probe = pcb.PCB_TRACK(board)
    probe.SetLayer(pcb.F_Cu)
    probe.SetWidth(pcb.FromMM(.20))
    probe.SetStart(start.GetPosition())
    probe.SetEnd(pcb.VECTOR2I(pcb.FromMM(32.85), pcb.FromMM(25.46)))
    envelope = pcb.SHAPE_POLY_SET()
    probe.TransformShapeToPolygon(envelope, pcb.F_Cu, pcb.FromMM(.20), 500, pcb.ERROR_OUTSIDE)
    for item in [*board.GetTracks(), *(p for f in board.GetFootprints() for p in f.Pads())]:
        if item.IsOnLayer(pcb.F_Cu) and item.GetNetname() != "DDR_RZQ":
            shape = pcb.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(shape, pcb.F_Cu, 0, 500, pcb.ERROR_OUTSIDE)
            assert not envelope.Collide(shape), uid(item)


def verify():
    reports = {trial: read(board_path(trial).with_name("drc.json")) for trial in
               ("baseline", "candidato", "memory", "ab", "ba", "access", "usb")}
    parent = load(PARENT_BOARD)
    combined = load(board_path("ab"))
    assert sha(board_path("ab")) == sha(board_path("ba"))
    original = signatures(reports["baseline"])
    assert original == signatures(read((LAYOUT / read(MANIFEST)["board"]).with_name("drc.json")))
    assert sum(original.values()) == 121
    results = {}
    for trial, report in reports.items():
        current = signatures(report)
        assert not (original - current)
        new = current - original
        if trial == "access":
            assert sum(new.values()) == 1 and next(iter(new))[0] == "track_dangling"
        else:
            assert not new, (trial, new)
        opens = report["unconnected_items"]
        nets = {match for entry in opens for item in entry["items"]
                for match in re.findall(r"\[([^]]+)\]", item["description"])}
        results[trial] = {"open": len(opens), "open_nets": len(nets), "new_drc": sum(new.values()),
                          "pcb_sha256": sha(board_path(trial))}
    assert [results[t]["open"] for t in reports] == [289, 288, 288, 287, 287, 287, 287]
    assert all(r["open_nets"] == 189 for r in results.values())

    pairs = read(MANIFEST)["verified_pairs"]
    assert len(pairs) == 917
    assert_pairs(combined, [*pairs, *NEW_PAIRS])
    check_connectivity(load(board_path("usb")), [*pairs, *NEW_PAIRS])
    assert GROUND_VIA in objects(combined, pad(combined, "C1612.2"))
    r1 = pad(combined, "R1503.1")
    assert r1.GetNetname() == "DDR_RZQ"
    assert not {uid(pad(combined, pin)) for pin in ("R1503.2", "U1.1D4")} & objects(combined, r1)
    memory_access(combined)
    ignored = [uid(pad(combined, pin)) for pin in ("C1612.1", "C1612.2", "R1503.1", "R1503.2")]
    fixed = partitions(parent, ignored)
    assert partitions(combined, ignored) == fixed
    planes = {}
    for layer in (pcb.In1_Cu, pcb.In4_Cu):
        plane = poly_hash(parent, layer)
        assert poly_hash(combined, layer) == plane
        planes[combined.GetLayerName(layer)] = plane
    print(json.dumps({"trials": results, "parent_manifest_sha256": sha(MANIFEST),
                      "preserved_drc_uuid_xy": 121, "verified_layout_pairs": len(pairs),
                      "new_pad_pair_checks": NEW_PAIRS, "usb_selector_checks": 4,
                      "fixed_pad_islands": len(fixed), "ground_plane_hashes": planes,
                      "candidate_net_closures": results["baseline"]["open"] - results["ab"]["open"],
                      "adopted_closures": 0}, indent=2, sort_keys=True))


if __name__ == "__main__":
    {"build": build, "verify": verify}[sys.argv[2]]()
