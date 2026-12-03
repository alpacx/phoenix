"""Screen bounded VDC transitions and paired DDR feedback/codec transitions."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

import pcbnew as pcb

RUN = Path(__file__).resolve().parent
sys.path.insert(0, str(RUN.parents[4] / "tools"))

from screen_batch13_pmic_toes import screen

LAYERS = (pcb.F_Cu, pcb.In2_Cu, pcb.In3_Cu, pcb.B_Cu)
CLEARANCE_NM = 199999


def obstacle_shapes(board, area, omitted_nets, layers=LAYERS):
    objects = [*board.GetTracks(), *(a for f in board.GetFootprints() for a in f.Pads())]
    for item in objects:
        if not area.Intersects(item.GetBoundingBox()) or item.GetNetname() in omitted_nets:
            continue
        label = item.m_Uuid.AsString()
        if isinstance(item, pcb.PAD):
            label = item.GetParentFootprint().GetReference() + "." + item.GetNumber()
        for layer in layers:
            if item.IsOnLayer(layer):
                yield (label, item.GetNetname(), board.GetLayerName(layer), item.GetEffectiveShape(layer))


def via_grid(board, obstacles, x_limits, y_limits):
    barrel = pcb.PCB_VIA(board)
    barrel.SetWidth(450000)
    barrel.SetViaType(pcb.VIATYPE_THROUGH)
    barrel.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
    for x in range(x_limits[0], x_limits[1] + 1, 25000):
        for y in range(y_limits[0], y_limits[1] + 1, 25000):
            barrel.SetPosition(pcb.VECTOR2I(x, y))
            shape = barrel.GetEffectiveShape(pcb.F_Cu)
            yield ((x, y), [entry[:3] for entry in obstacles if shape.Collide(entry[3], CLEARANCE_NM)])


def box(origin, extents):
    return pcb.BOX2I(pcb.VECTOR2I(*origin), pcb.VECTOR2I(*extents))


def main():
    source = RUN / "phy-joint.kicad_pcb"
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == "1afb68a2c683cd364cc7046079fc671257d8911779725a60b1c1ac4c3c24de1b"
    board = pcb.LoadBoard(str(source))
    u4 = board.FindFootprintByReference("U4")
    objects = [*board.GetTracks(), *(a for f in board.GetFootprints() for a in f.Pads())]
    radial = {}
    for number, widths in (("25", (200000, 350000)), ("27", (200000,)),
                           ("46", (200000,)), ("61", (200000,))):
        radial[number] = [screen(board, u4.FindPadByNumber(number), objects, width) for width in widths]

    vdc_area = box((58700000, 4000000), (2000000, 2000000))
    obstacles = list(obstacle_shapes(board, vdc_area, {"PMIC_VDC"}))
    vdc = list(via_grid(board, obstacles, (59350000, 60050000), (4475000, 5125000)))
    counts = Counter(len(items) for _, items in vdc)
    best = sorted(vdc, key=lambda row: len(row[1]))[:10]
    vdc_after_rail_rework = [
        (xy, [entry for entry in items if entry[1] not in {"+1V8_SYS", "+3V3_SYS"}])
        for xy, items in vdc
    ]
    rail_rework_histogram = Counter(len(items) for _, items in vdc_after_rail_rework)

    vdc_inner_area = box((58800000, 5540000), (2200000, 2450000))
    inner_obstacles = list(obstacle_shapes(board, vdc_inner_area, {"PMIC_VDC"}))
    vdc_inner = list(via_grid(board, inner_obstacles, (59300000, 60000000), (6025000, 7500000)))

    feedback_area = box((59100000, 12200000), (3500000, 3400000))
    obstacles = list(obstacle_shapes(board, feedback_area, {"VCCIO_ACODEC", "DDR_FB"}))
    codec, feedback = (
        [xy for xy, blockers in via_grid(board, obstacles, x, y) if not blockers]
        for x, y in (((60600000, 62000000), (13200000, 14700000)),
                     ((59900000, 60500000), (13200000, 14300000)))
    )
    pairs = [(math.dist(a, b), a, b) for a in codec for b in feedback]
    pmu_rework = ("076dd4f1", "fc0ed385", "51fcd7f0", "2af2c852")
    pmu_obstacles = [
        item for item in obstacle_shapes(board, box((60500000, 12200000), (2300000, 2800000)), {"+3V3_PMU"})
        if not item[0].startswith(pmu_rework)
    ]
    pmu_sites, sys_sites = (
        [xy for xy, blockers in via_grid(board, pmu_obstacles, x, (13150000, 14300000)) if not blockers]
        for x in ((61650000, 62100000), (60950000, 61400000))
    )
    pmu_pairs = [(math.dist(a, b), a, b) for a in pmu_sites for b in sys_sites]
    extended_area = box((59750000, 11750000), (5250000, 5900000))
    extended = [entry for entry in obstacle_shapes(board, extended_area, {"+3V3_PMU"}, LAYERS + (pcb.In4_Cu,))
                if not entry[0].startswith(pmu_rework)]
    pmu_extended = list(via_grid(board, extended, (61650000, 63900000), (13150000, 16300000)))
    sys_extended = list(via_grid(board, extended, (60500000, 61400000), (12950000, 15050000)))
    ext_a = [xy for xy, blockers in pmu_extended if not blockers]
    ext_b = [xy for xy, blockers in sys_extended if not blockers]
    extended_pairs = [(math.dist(a, b), a, b) for a in ext_a for b in ext_b]
    vref_rework = ("eb5f23b3", "ffe27362", "390d7407", "d9b002d0", "2db43995",
                   "60fd3415", "42613239", "032c214e", "3978b4e7")
    vref_obstacles = [
        item for item in obstacle_shapes(board, box((62800000, 6450000), (4150000, 2800000)),
                                         {"PMIC_VREF"}, LAYERS + (pcb.In4_Cu,))
        if not item[0].startswith(vref_rework)
    ]
    vref_sites = list(via_grid(board, vref_obstacles, (64050000, 65950000), (7380000, 8230000)))
    report = {
        "board_sha256": sha,
        "radial_toes_by_u4_pad": radial,
        "vdc_transition": {"tested_centers": len(vdc), "histogram_layer_object_collisions": counts,
                           "best_centers_and_blockers": best,
                           "histogram_excluding_both_local_supply_nets": rail_rework_histogram,
                           "best_centers_excluding_both_local_supply_nets": sorted(
                               vdc_after_rail_rework, key=lambda row: len(row[1]))[:10]},
        "vdc_transition_towards_exposed_pad": {
            "tested_centers": len(vdc_inner),
            "histogram_layer_object_collisions": Counter(len(items) for _, items in vdc_inner),
            "best_centers_and_blockers": sorted(vdc_inner, key=lambda row: len(row[1]))[:10],
        },
        "feedback_after_removing_codec_in_screen": {
            "individual_codec_sites": len(codec), "individual_feedback_sites": len(feedback),
            "pairs_with_center_separation_at_least_650_um": sum(distance >= 650000 for distance, _, _ in pairs),
            "maximum_pair_separation_and_sites_nm": max(pairs),
        },
        "pmu_after_removing_sys_pin30_via_and_local_branches_in_screen": {
            "individual_pmu_sites": len(pmu_sites), "individual_sys_sites": len(sys_sites),
            "pairs_with_center_separation_at_least_650_um": sum(distance >= 650000 for distance, _, _ in pmu_pairs),
            "maximum_pair_separation_and_sites_nm": max(pmu_pairs),
        },
        "pmu_extended_with_in4_sys_trunk": {
            "tested_pmu_sites": len(pmu_extended), "tested_sys_sites": len(sys_extended),
            "individual_pmu_sites": len(ext_a), "individual_sys_sites": len(ext_b),
            "pairs_with_center_separation_at_least_650_um": sum(distance >= 650000 for distance, _, _ in extended_pairs),
            "maximum_pair_separation_and_sites_nm": max(extended_pairs, default=None),
        },
        "vref_other_layer_transition": {
            "tested_centers": len(vref_sites),
            "histogram_layer_object_collisions": Counter(len(items) for _, items in vref_sites),
            "best_centers_and_blockers": sorted(vref_sites, key=lambda row: len(row[1]))[:10],
        },
        "scope": "Local geometry screen on F.Cu, In2, In3 and B.Cu. No actual routing, plane refill or PCB modification.",
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
