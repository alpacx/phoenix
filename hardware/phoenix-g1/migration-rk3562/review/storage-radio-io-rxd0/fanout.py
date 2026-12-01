"""Find geometric eMMC escape limits while explicitly removing copper on temporary boards."""
from pathlib import Path
import hashlib
import json
import sys
import tempfile

import pcbnew as pcb

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "storage-radio-io-rxd2"))
from launch_screen import expose_flash_lands, name, screen, shielded_ground_sites, without

SHA = "08c392aa7f8707220e50f7ea5b22a68cfd1b7bab8b17f3bc5ad74350945c0389"
PINS = ("U8001.M5", "U8001.M6", "U8001.C2", "U8001.N4")
LOCAL = (34.0, 4.5, 40.0, 13.0)


def local(item):
    a, z = item.GetStart(), item.GetEnd()
    x0, y0, x1, y1 = [pcb.FromMM(value) for value in LOCAL]
    return (x0 <= a.x <= x1 and y0 <= a.y <= y1
            and x0 <= z.x <= x1 and y0 <= z.y <= y1)


def main():
    source = Path(sys.argv[1])
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SHA
    output = Path(sys.argv[2])
    board = pcb.LoadBoard(str(source))
    board.BuildConnectivity()
    grounding = shielded_ground_sites(board)
    fixed_refs, prior_tracks, parts = expose_flash_lands(board)
    groups = {}
    for item in board.GetTracks():
        net = item.GetNetname()
        if local(item) and (net == "GND" or net.startswith("EMMC_")):
            groups.setdefault(net, set()).add(name(item))
    variants = [
        ("untouched", set()),
        ("prior_release", prior_tracks),
        ("local_emmc", set().union(*(ids for net, ids in groups.items() if net != "GND"))),
        ("local_emmc_with_ground", set().union(*groups.values())),
    ]
    report = {"source_sha256": SHA, "local_window_mm": LOCAL,
              "pad_pitch_mm": .5, "baseline_via_mm": [.45, .2],
              "released_candidate_groups_by_net": {k: len(v) for k, v in sorted(groups.items())},
              "variants": {}}
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        for label, copper in variants:
            test = path / (label + ".kicad_pcb")
            removed = copper | (parts if label == "prior_release" else set())
            test.write_text(without(source, removed))
            trial = pcb.LoadBoard(str(test))
            report["variants"][label] = {
                "virtual_track_via_removals": sorted(copper),
                "virtual_removed_passives": list(fixed_refs) if label == "prior_release" else [],
                "screen": [screen(trial, terminal, grounding, .50, span=4) for terminal in PINS],
            }
    output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
