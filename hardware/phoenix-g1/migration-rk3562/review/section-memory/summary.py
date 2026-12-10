"""Consolidate and assert the checks that gate the private combined copper."""
from collections import Counter
import json
from hashlib import sha256
from pathlib import Path
import sys


def load(path):
    return json.loads(path.read_text())


def signatures(drc):
    return Counter(
        (row["type"], row["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in row["items"])))
        for row in drc["violations"]
    )


def main(work):
    baseline = load(work / "baseline-fresh.json")
    usb = load(work / "combined-usb/drc.json")
    assert len(usb["unconnected_items"]) == 285
    assert signatures(baseline) == signatures(usb)
    audits = {}
    for name in ("F3", "U3", "F3-shadow", "U3-shadow", "initial-combined", "trimmed",
                 "alternate", "west", "combined", "refill"):
        audits[name] = load(work / name / "audit.json")
    final = audits["combined"]
    assert final["old_open"] == 287 and final["new_open"] == 285
    assert final["net_open_reduced"] == {"+1V1_LPDDR4": 2} and not final["net_open_increased"]
    assert final["closed_to_l403"] == {"U2.F3": True, "U2.U3": True}
    assert final["preserved_drc"] == 121 and not (final["added_drc"] or final["lost_drc"])
    assert not final["existing_tracks_losing_reference"]
    assert audits["refill"]["candidate_sha256"] == load(work / "parent-audit.json")["parent_sha256"]
    assert final["prior_pairs"] == 921
    assert all(audits[name]["existing_tracks_losing_reference"]
               for name in ("F3", "U3", "F3-shadow", "U3-shadow", "initial-combined", "trimmed", "alternate"))
    assert not audits["west"]["existing_tracks_losing_reference"]
    assert all(r["nearest_foreign_pad_gap_mm"] >= .25 for r in load(work / "barrels.json"))
    repeat = sha256((work / "combined-repeat/phy-joint.kicad_pcb").read_bytes()).hexdigest()
    assert final["candidate_sha256"] == repeat
    print(json.dumps({"parent": load(work / "parent-audit.json"), "audits": audits,
                      "usb_combined": {"prior_pairs": 921, "new_pairs": 2, "selector_pairs": 4,
                                       "open": 285, "identical_drc_signatures_by_uuid_xy": 121},
                      "identical_combined_replay": repeat}, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
