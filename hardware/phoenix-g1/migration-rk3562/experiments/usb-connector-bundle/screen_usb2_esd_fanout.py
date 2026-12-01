#!/usr/bin/env python3
"""Screen paired USB2 connector-to-ESD routes on moved U9 poses."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from itertools import product
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import pcbnew as pcb

from screen import BASE, HERE, pad
from screen_emmc_usb_placement import (
    PAIRS, U9_CUTS, json_record, pose_ok, route_probe, router, set_pose,
)
from screen_connector_via_pairs import launch_candidates
from screen_joint_contacts import CC2_LOCAL_PREFIXES, TERMINALS
from widen_vbus import write

CHECKPOINT = "layout-eth-cfg-ext.json"
BOX = (7250000, 15750000, 11500000, 23000000)
STEP = 500000
SIGNAL_PAIRS = {"D+": ("J1.A6", "U9.1"), "D-": ("J1.A7", "U9.2")}


def generate(source, folder, release_launch):
    board = pcb.LoadBoard(str(source))
    u9 = board.FindFootprintByReference("U9")
    released = U9_CUTS | CC2_LOCAL_PREFIXES if release_launch else U9_CUTS
    detached = [t for t in board.GetTracks() if t.m_Uuid.AsString()[:8] in released]
    assert len(detached) == len(released)
    for t in detached:
        board.Remove(t)
    board.Remove(u9)

    x0, x1, y0, y1 = BOX
    grid = router.Grid(board, [5.5, 9.5, 17.5, 25], .05)
    masks = {net: router.build(board, grid, net, 0, .2, list(router.ALL), .2)[0]
             for net in {pad.GetNetname() for pad in u9.Pads()}}
    nearby = [f for f in board.GetFootprints()
              if 3 < pcb.ToMM(f.GetPosition().x) < 23 and 5 < pcb.ToMM(f.GetPosition().y) < 30]
    viable = []
    for side, degrees in product(("F", "B"), (0, 90, 180, 270)):
        candidates = []
        layer = router.NAMES[side]
        for x, y in product(range(x0, x1 + 1, STEP), range(y0, y1 + 1, STEP)):
            if (side, degrees, x, y) == ("F", 270, 11000000, 17000000):
                continue
            set_pose(u9, layer, degrees, x, y)
            if pose_ok(board, u9, nearby, masks, grid, layer):
                candidates.append((x, y))
        chosen = []
        for point in ((9250000, 19000000), (10000000, 14500000),
                      (14750000, 16500000), (14750000, 21500000)):
            if candidates:
                choice = min(candidates, key=lambda a: math.dist(a, point))
                if choice not in chosen:
                    chosen.append(choice)
        viable.append({"side": side, "degrees": degrees, "pose_count": len(candidates),
                       "tested": [{"x_nm": x, "y_nm": y} for x, y in chosen]})
    board.Add(u9)
    index = 0
    for row in viable:
        for pose in row["tested"]:
            set_pose(u9, router.NAMES[row["side"]], row["degrees"], pose["x_nm"], pose["y_nm"])
            pose["index"] = index
            pcb.SaveBoard(str(folder / f"u9-{index}.kicad_pcb"), board)
            index += 1
    print(json.dumps({"placement_groups": viable,
                      "released_uuids": sorted(t.m_Uuid.AsString() for t in detached)}), flush=True)
    os._exit(0)


def try_order(folder, pose, order_index, cc2_first=False):
    keys = list(SIGNAL_PAIRS)
    if order_index:
        keys.reverse()
    path = folder / f"u9-{pose}.kicad_pcb"
    results = []
    stages = {"CC2_B5": TERMINALS["CC2"], **PAIRS}
    cc2 = ["CC2_existing", "CC2_B5"]
    first = cc2 + keys if cc2_first else keys + cc2
    for stage, key in enumerate(first + ["CC1_A", "CC1_B", "GND3", "GND8", "DP"]):
        next_path = folder / f"fanout-{pose}-{order_index}-{stage}.kicad_pcb"
        terminals = SIGNAL_PAIRS[key] if key in SIGNAL_PAIRS else stages[key]
        trial = route_probe(path, next_path, terminals, 2.4, .05)
        results.append({"action": key, **trial})
        if trial["result"] == "already_joined":
            continue
        if trial["result"] != "path":
            break
        path = next_path
    return {"pose_index": pose, "order": keys, "steps": results}


def screen_u9_barrels(source):
    board = pcb.LoadBoard(str(source))
    grid = router.Grid(board, [8, 13, 14, 19], .025)
    front = pcb.F_Cu
    other = [pcb.In2_Cu, pcb.In3_Cu, pcb.B_Cu]
    rows = []
    for guard in (.45, .7):
        launches = []
        for net, terminal in (("USB_DP", "U9.1"), ("USB_DM", "U9.2")):
            track, via, _ = router.build(board, grid, net, .2, .2, [front, *other], .2, guard)
            unused = track[other[0]] & track[other[1]] & track[other[2]]
            initial = router.island_cells(grid, [pad(board, terminal)], track, [front], .1)
            sites, _ = launch_candidates(grid, track[front], via | unused, initial)
            launches.append({
                "terminal": terminal,
                "sites": [{"position_mm": position, "lead_mm": round(length, 5)}
                          for position, length in sorted(sites.items())]})
        geometric = sum(math.dist(a["position_mm"], b["position_mm"]) >= .65
                        for a in launches[0]["sites"] for b in launches[1]["sites"])
        rows.append({"guard_mm": guard, "launches": launches, "via_spacing_pairs": geometric})
    return rows


def main():
    data = json.loads((BASE / CHECKPOINT).read_text())
    source = BASE / data["board"]
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == data["sha256"]
    if sys.argv[1:2] == ["--prepare"]:
        generate(source, Path(sys.argv[2]), sys.argv[3] == "release")
    cc2_first = "--cc2-first" in sys.argv
    previous_path = HERE / "eth-cfg-ext-usb2-esd-fanout.json"
    if cc2_first:
        previous = json.loads(previous_path.read_text())
        assert previous["parent_sha256"] == sha
        successful = next(row for row in previous["scenarios"] if row["cc2_launch"] == "release")
        specific_poses = {trial["pose_index"] for trial in successful["trials"]
                          if len(trial["steps"]) >= 2
                          and all(step["result"] == "path" for step in trial["steps"][:2])}
    scenarios = []
    for mode in (("release",) if cc2_first else ("retain", "release")):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            generation = subprocess.run([sys.executable, __file__, "--prepare", work, mode],
                                        check=True, capture_output=True, text=True)
            placement = json_record(generation.stdout)
            handles = [pose["index"] for row in placement["placement_groups"] for pose in row["tested"]]
            if cc2_first:
                handles = sorted(set(handles) & specific_poses)
            with ThreadPoolExecutor(max_workers=4) as executor:
                jobs = [executor.submit(try_order, folder, i, order, cc2_first)
                        for i, order in product(handles, range(2))]
                trials = [job.result() for job in jobs]
            scenarios.append({"cc2_launch": mode, **placement, "trials": trials})
    output = HERE / "eth-cfg-ext-usb2-esd-cc2-first.json" if cc2_first else previous_path
    write(output, {
        "parent_sha256": sha, "pose_window_nm": BOX, "pose_step_nm": STEP,
        "pair": SIGNAL_PAIRS, "scenarios": scenarios,
        "order_cc2_before_data": cc2_first,
        **({} if cc2_first else {"u9_fixed_two_via_screen": screen_u9_barrels(source)}),
        "scope": "Temporary fanout and CC2 recovery search, preserving existing J1 and USB_DM bridge.",
    })


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
