#!/usr/bin/env python3
"""Screen moved U9 poses and local CC2 recovery on the eMMC checkpoint."""
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import pcbnew as pcb

from screen import BASE, HERE, TOOLS
from screen_connector_via_pairs import add_dp_barrel_after_cc2_release, assert_serialized_dp_barrel
from screen_joint_contacts import CC2_LOCAL_PREFIXES, TERMINALS
from widen_vbus import digest, write

sys.path.insert(0, str(TOOLS))
import route_open_join as router
from place_passive import pose_ok

U9_CUTS = {"6a27e0be", "4376e59a", "15290b69", "15523357", "8032e35f", "68fab362"}
PAIRS = {
    "GND3": ("U9.3", "01b69d23-3c32-41e4-9a96-bb01bd86077f"),
    "GND8": ("U9.8", "U9.3"),
    "CC1_A": ("U9.4", "7284835f-bb0e-46d7-99a6-7a13c9ee0dc3"),
    "CC1_B": ("U9.4", "6d6df82e-f596-44c9-bd0a-1609c84a659f"),
    "CC2_existing": ("U9.5", TERMINALS["CC2"][1]),
    "CC2_J1": ("J1.B5", "U9.5"),
    "DP": TERMINALS["DP"],
}
ORDERS = (
    ("CC2_J1", "DP", "CC2_existing", "CC1_A", "CC1_B", "GND3", "GND8"),
    ("DP", "CC2_J1", "CC2_existing", "CC1_A", "CC1_B", "GND3", "GND8"),
    ("GND3", "GND8", "CC1_A", "CC1_B", "CC2_existing", "CC2_J1", "DP"),
)
X_NM = (9500000, 13750000)
Y_NM = (14250000, 19250000)
POSE_STEP_NM = 250000


def set_pose(fp, layer, degrees, x, y):
    if fp.GetLayer() != layer:
        fp.Flip(fp.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(degrees)
    fp.SetPosition(pcb.VECTOR2I(x, y))


def generate_poses(source, folder):
    board = pcb.LoadBoard(str(source))
    u9 = board.FindFootprintByReference("U9")
    prefixes = U9_CUTS | CC2_LOCAL_PREFIXES
    detached = [t for t in board.GetTracks() if t.m_Uuid.AsString()[:8] in prefixes]
    assert len(detached) == len(prefixes)
    for t in detached:
        board.Remove(t)
    board.Remove(u9)
    grid = router.Grid(board, [7, 12, 16, 22], .05)
    masks = {net: router.build(board, grid, net, 0, .2, list(router.ALL), .2)[0]
             for net in {q.GetNetname() for q in u9.Pads()}}
    nearby = [f for f in board.GetFootprints()
              if 4 < pcb.ToMM(f.GetPosition().x) < 21 and 8 < pcb.ToMM(f.GetPosition().y) < 26]
    accepted = []
    for side in ("F", "B"):
        layer = router.NAMES[side]
        for degrees in (0, 90, 180, 270):
            for x in range(X_NM[0], X_NM[1] + 1, POSE_STEP_NM):
                for y in range(Y_NM[0], Y_NM[1] + 1, POSE_STEP_NM):
                    if (side, degrees, x, y) == ("F", 270, 11000000, 17000000):
                        continue
                    set_pose(u9, layer, degrees, x, y)
                    if pose_ok(board, u9, nearby, masks, grid, layer):
                        accepted.append({"side": side, "degrees": degrees, "x_nm": x, "y_nm": y})
    board.Add(u9)
    for i, pose in enumerate(accepted):
        set_pose(u9, router.NAMES[pose["side"]], pose["degrees"], pose["x_nm"], pose["y_nm"])
        pcb.SaveBoard(str(folder / f"u9-{i}.kicad_pcb"), board)
    print(json.dumps({"cut_uuids": sorted(t.m_Uuid.AsString() for t in detached),
                      "poses": accepted}), flush=True)
    os._exit(0)


def route_probe(source, target, terminals, margin, grid, cut=(), dry=False):
    a, b = terminals
    cmd = [sys.executable, str(TOOLS / "route_open_join.py"), str(source), str(target),
           "--a", a, "--b", b, "--layers", "F,In2,In3,B", "--margin", str(margin),
           "--guard", ".45", "--grid", str(grid)]
    if cut:
        cmd.extend(["--rip", ",".join(cut)])
    if dry:
        cmd.append("--dry")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if "already joined" in result.stderr:
        return {"result": "already_joined"}
    if result.returncode not in (0, 2, 3):
        raise RuntimeError(result.stderr + result.stdout)
    return json_record(result.stdout)


def json_record(stdout):
    return json.loads(next(line for line in stdout.splitlines() if line.startswith("{")))


def route_u9_pose(folder, index, order_index):
    order = ORDERS[order_index]
    source = folder / f"u9-{index}.kicad_pcb"
    steps = []
    for i, action in enumerate(order):
        target = folder / f"u9-{index}-{order_index}-{i}.kicad_pcb"
        row = route_probe(source, target, PAIRS[action], 1.65, .05)
        steps.append({"action": action, **row})
        if row["result"] == "already_joined":
            continue
        if row["result"] != "path":
            break
        source = target
    return {"pose_index": index, "order": order, "steps": steps}


def release_groups(source, folder):
    board = pcb.LoadBoard(str(source))
    groups = {net: sorted(
        t.m_Uuid.AsString() for t in board.GetTracks()
        if t.GetNetname() == net and min(t.GetStart().x, t.GetEnd().x) < 10000000
        and all(17500000 < value < 22750000 for value in (t.GetStart().y, t.GetEnd().y)))
        for net in ("USB_CC1", "VBUS_RAW", "+3V3_AON")}
    uid = add_dp_barrel_after_cc2_release(board, (7.05, 20.55))
    provisional = folder / "dp-barrel.kicad_pcb"
    pcb.SaveBoard(str(provisional), board)
    assert_serialized_dp_barrel(provisional, uid)
    print(json.dumps(groups), flush=True)
    os._exit(0)


def main():
    checkpoint = BASE / "layout-peripheral-rxd0-emmc-vccq.json"
    config = json.loads(checkpoint.read_text())
    source = BASE / config["board"]
    sha = digest(source)
    assert sha == config["sha256"]
    if len(sys.argv) > 1:
        action = {"--poses": generate_poses, "--cuts": release_groups}[sys.argv[1]]
        action(source, Path(sys.argv[2]))
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch)
        def helper(name):
            result = subprocess.run([sys.executable, __file__, name, scratch],
                                    check=True, capture_output=True, text=True)
            return json_record(result.stdout)

        placement = helper("--poses")
        groups = helper("--cuts")

        def recovery(nets):
            cut = [uuid for net in nets for uuid in groups[net]]
            source = folder / "dp-barrel.kicad_pcb"
            return {"released_nets": nets, **route_probe(
                source, source, TERMINALS["CC2"], 2.1, .025, cut=cut, dry=True)}

        with ThreadPoolExecutor(max_workers=4) as executor:
            orders = [executor.submit(route_u9_pose, folder, i, j)
                      for i in range(len(placement["poses"])) for j in range(len(ORDERS))]
            recoveries = list(executor.map(recovery, (group for n in range(4)
                                                      for group in combinations(groups, n))))
            tests = [future.result() for future in orders]

    write(HERE / "emmc-usb-placement.json", {
        "parent_sha256": sha,
        "placement": {**placement, "x_nm": X_NM, "y_nm": Y_NM, "step_nm": POSE_STEP_NM,
                      "tests": tests},
        "cc2_recovery": {"dp_barrel_mm": [7.05, 20.55], "dp_barrel_serialized_net": "USB_DP",
                         "cc2_cut_uuid_prefixes": sorted(CC2_LOCAL_PREFIXES),
                         "extra_released_copper_groups": groups, "trials": recoveries},
        "scope": "Geometric placement and rerouting probes on temporary copies. No layout is adopted."
    })


if __name__ == "__main__":
    main()
