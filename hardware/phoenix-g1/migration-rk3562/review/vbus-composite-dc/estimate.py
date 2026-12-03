"""Estimate DC copper losses from the VBUS donor copied into the composition."""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb

evidence_path, board_path, stackup_path = map(Path, sys.argv[1:])
evidence = json.loads(evidence_path.read_text())
assert hashlib.sha256(board_path.read_bytes()).hexdigest() == evidence["hash_vbus"]
board = pcb.LoadBoard(str(board_path))
stackup = json.loads(stackup_path.read_text())
widths = stackup["copper_layers_mm"]
rows = [
    ("U24_input", ("18219404-7e9c-46d5-aaef-6ca97da32c19",)),
    ("U24_output", ("35bcb7b9-4a74-4e1e-b56a-e80809f631cb",)),
    ("U15_input", ("34469ae4-43e9-46b3-a601-928e028775b1", "d2b7bfa6-5089-4b63-a297-30efbb2ae469")),
]
tracks = {t.m_Uuid.AsString(): t for t in board.GetTracks()}
assert {uid for _, ids in rows for uid in ids} == set(evidence["added_or_replaced"])
geometry = {}
for row, ids in rows:
    after = []
    for uid in ids:
        t = tracks[uid]
        assert isinstance(t, pcb.PCB_TRACK) and not isinstance(t, pcb.PCB_VIA)
        assert t.GetLayer() == pcb.F_Cu
        after.append({"uuid": uid, "net": t.GetNetname(),
                      "start_nm": list(t.GetStart()), "end_nm": list(t.GetEnd()),
                      "length_mm": pcb.ToMM(t.GetLength()), "width_mm": pcb.ToMM(t.GetWidth())})
    before = evidence["preservation"]["explicitly_replaced_copper"][ids[0]]
    assert before[0] == after[0]["net"]
    geometry[row] = {"before_width_mm": before[6] / 1e6, "after": after}

scenarios = {}
for thickness, scope in ((widths[0] * 1000, "documented F.Cu"),
                         (widths[1] * 1000, "documented internal foil used only as thickness sensitivity")):
    factor = 1.724e-8 / (thickness * 1e-6) * 1000
    data = {}
    for key, row in geometry.items():
        before = factor * sum(t["length_mm"] for t in row["after"]) / row["before_width_mm"]
        after = sum(factor * t["length_mm"] / t["width_mm"] for t in row["after"])
        data[key] = {"milliohm_before": before, "milliohm_after": after,
                     "drop_mV_power_mW_at_A": {i: [i * after, i * i * after] for i in (.9, 1.5, 3)}}
    after_total = sum(v["milliohm_after"] for v in data.values())
    before_total = sum(v["milliohm_before"] for v in data.values())
    scenarios[thickness] = {"scope": scope, "segments": data,
                            "all_three_same_current_milliohm_before_after": [before_total, after_total],
                            "all_three_same_current_drop_mV_power_mW_at_A": {
                                i: [i * after_total, i * i * after_total] for i in (.9, 1.5, 3)},
                            "split_1p5_1p5_1p2_A_drop_mV_power_mW_before_after": [
                                [sum(i * row[key] for i, row in zip((1.5, 1.5, 1.2), data.values())),
                                 sum(i * i * row[key] for i, row in zip((1.5, 1.5, 1.2), data.values()))]
                                for key in ("milliohm_before", "milliohm_after")],
                            "u15_neck_milliohm": factor * 0.2 / 0.5}
print(json.dumps({"composition_sha256": evidence["hash_composition"], "donor_sha256": evidence["hash_vbus"],
                  "source_geometry": geometry, "at_20c_by_copper_um": scenarios}, indent=2))
