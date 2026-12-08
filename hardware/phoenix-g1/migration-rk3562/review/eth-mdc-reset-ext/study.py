"""Replay ETH-MDC-RESET-EXT on a private KiCad project copy."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import sys

import prior as p

WALL_ENDS = ((66.05, 32.375), (66.05, 31.625))
POSES = {
    "power_margin": [WALL_ENDS[0], (66.07, 32.355), (66.07, 31.645), WALL_ENDS[1]],
    "parallel": [WALL_ENDS[0], (66.3, 32.375), (66.3, 31.625), WALL_ENDS[1]],
    "chamfer": [WALL_ENDS[0], (66.3, 32.125), (66.3, 31.875), WALL_ENDS[1]],
}
POSES["restored_reset"] = POSES["power_margin"]
MDC = ("U1.AC1", "U5.13")
RESET = ("U5.12", "R515.2")
BYPASS = ("R514.2", "C515.1")
MANIFEST_HASH = "f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tracks_in_scope(board, name):
    by_uuid = {p.uid(item): item for item in board.GetTracks()}
    assert not by_uuid[p.WALL].IsLocked()
    p.replace(board, by_uuid, (p.WALL,), POSES[name], name + "/wall",
              (66.05, 31.625, 66.3, 32.375))
    if name != "restored_reset":
        end_x = 65.75 if name == "power_margin" else 65.9
        p.tracks(board, "ETH_MDC", p.pcb.F_Cu, [(65.4, 32.0), (end_x, 32.0)],
                 name + "/phy")
    if name == "chamfer":
        assert not any(by_uuid[key].IsLocked() for key in p.TXD3)
        p.replace(board, by_uuid, p.TXD3,
                  [(36.3, 24.05), (36.1, 24.25), (36.1, 24.85),
                   (36.05, 24.9), (36.05, 24.95)], name + "/txd3", (36, 24, 39, 27))
        p.tracks(board, "ETH_MDC", p.pcb.F_Cu, [(36.5, 24.5), (36.25, 24.5)],
                 name + "/mac")


def front_certificate(board):
    """Bound the east side of the pin-13 pocket with the immovable power copper."""
    local = p.certificate(board)
    power_id = "f8340131-9a64-4b0a-b9f7-ebd0bf201f6f"
    power = next(item for item in board.GetTracks() if p.uid(item) == power_id)
    assert power.GetNetname() == "+3V3_PHY" and power.GetLayer() == p.pcb.F_Cu
    assert p.xy(power.GetEnd()) == (66.9, 32.0)
    assert p.pcb.ToMM(power.GetWidth()) == 1.05
    # The disk at the power endpoint excludes the reset centre within 0.825 mm.
    # A reset route in the window must cross every y in [31.8, 32.2].
    # U5.41 and U5.13 exclude x below 65.6 at those crossings in this window.
    reset_max = 66.9 - math.sqrt((.525 + .1 + .2)**2 - .2**2)
    east_distance = max(65.75 - 65.6, reset_max - 65.75)
    east_copper_distance = east_distance - .1
    assert east_copper_distance < .3
    return {
        "rectangle_mm": local["enclosed_rectangle_mm"],
        "fixed_pad_uuids": local["pad_uuids"],
        "fixed_power_uuid": power_id,
        "max_reset_center_x_mm": round(reset_max, 6),
        "east_max_distance_to_reset_copper_mm": round(east_copper_distance, 6),
        "other_sides_mm": {key: value for key, value in
                           local["max_distance_to_foreign_copper_on_rectangle_sides_mm"].items()
                           if key != "right_reset"},
        "required_distance_to_foreign_copper_mm": .3,
        "pth_max_distance_to_nearest_foreign_pad_inside_mm":
            local["max_distance_to_nearest_foreign_pad_inside_mm"],
        "pth_required_distance_mm": .425,
    }


def main(parent, manifest_path, output):
    assert digest(parent) == p.BASE_HASH
    assert digest(manifest_path) == MANIFEST_HASH
    manifest = json.loads(manifest_path.read_text())
    pairs = manifest["verified_pairs"]
    baseline = p.drc("kicad-cli", parent)
    signatures = p.signatures(baseline["violations"])
    openings = p.net_counts(baseline)
    archived = json.loads(parent.with_name("drc.json").read_text())
    assert signatures == p.signatures(archived["violations"])
    assert openings == p.net_counts(archived)
    reference = p.reference_records(parent)
    result = {
        "parent_sha256": p.BASE_HASH, "manifest_sha256": MANIFEST_HASH,
        "kicad": p.pcb.Version(), "baseline": [sum(openings.values()), len(openings),
                                              len(signatures), len(pairs)],
        "front_certificate": front_certificate(p.pcb.LoadBoard(str(parent))),
        "trials": {},
    }
    for name in POSES:
        board = p.pcb.LoadBoard(str(parent))
        tracks_in_scope(board, name)
        candidate = parent.with_name(f"reset-ext-{name}.kicad_pcb")
        for suffix in (".kicad_pro", ".kicad_dru"):
            shutil.copyfile(parent.with_suffix(suffix), candidate.with_suffix(suffix))
        assert p.pcb.SaveBoard(str(candidate), board)
        initial_hash = digest(candidate)
        reloaded = p.pcb.LoadBoard(str(candidate))
        failures = p.continuity(reloaded, pairs)
        local_failures = p.continuity(reloaded, [MDC, RESET, BYPASS])
        report = p.drc("kicad-cli", candidate)
        current = p.signatures(report["violations"])
        after = p.net_counts(report)
        assert initial_hash == digest(candidate)
        result["trials"][name] = {
            "sha256_after_reload": initial_hash,
            "new_drc": [
                {"type": row["type"], "description": row["description"],
                 "items": [{key: item[key] for key in ("uuid", "pos", "description")}
                           for item in row["items"]]}
                for row in report["violations"] if p.signatures([row]) - signatures
            ],
            "lost_drc": sorted(signatures - current),
            "openings": sum(after.values()), "open_nets": len(after),
            "opening_delta": {net: after[net] - openings[net]
                              for net in sorted(after.keys() | openings.keys())
                              if after[net] != openings[net]},
            "failed_prior_pairs": failures,
            "local_status": {"--".join(pair): list(pair) not in local_failures
                             for pair in (MDC, RESET, BYPASS)},
            "ground_zone_records_identical": p.reference_records(candidate) == reference,
        }
    restored = result["trials"]["restored_reset"]
    assert not restored["new_drc"] and not restored["lost_drc"]
    assert not restored["failed_prior_pairs"] and not restored["opening_delta"]
    assert restored["ground_zone_records_identical"]
    assert restored["local_status"] == {"--".join(MDC): False, "--".join(RESET): True,
                                        "--".join(BYPASS): True}
    output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
