#!/usr/bin/env python3
"""Screen two off-pad via landings for an asymmetric USB2 contact crossover."""
import argparse
import hashlib
import heapq
import json
import math
from pathlib import Path
import sys
import subprocess
import os
import tempfile

import pcbnew as pcb

from screen import BASE, HERE, TOOLS, pad
from screen_joint_contacts import CC2_LOCAL_PREFIXES, TERMINALS

sys.path.insert(0, str(TOOLS))
from route_open_join import Grid, build, island_cells, route

PADS = {"USB_DP": ("J1.B6", "J1.A6"), "USB_DM": ("J1.B7", "J1.A7")}
BOX = (4.25, 17.75, 10.25, 22.75)
WIDTH = CLEARANCE = .2
GRID = .025
MAX_LEAD = 2.0
MIN_BARREL_SPACING = .65


def launch_candidates(grid, track_mask, via_mask, initial):
    frontier = [(0, i, j) for _, i, j in initial]
    heapq.heapify(frontier)
    distance = {(i, j): 0 for _, i, j in initial}
    sites = {}
    steps = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
    while frontier:
        length, i, j = heapq.heappop(frontier)
        if length != distance[i, j]:
            continue
        if not via_mask[i, j]:
            sites[grid.world(i, j)] = length
        for di, dj in steps:
            x, y = i + di, j + dj
            if not (0 <= x < grid.nx and 0 <= y < grid.ny) or track_mask[x, y]:
                continue
            if di and dj and (track_mask[x, j] or track_mask[i, y]):
                continue
            delta = length + grid.g * math.hypot(di, dj)
            if delta > MAX_LEAD or delta >= distance.get((x, y), math.inf):
                continue
            distance[x, y] = delta
            heapq.heappush(frontier, (delta, x, y))
    return sites, len(distance)


def screen_case(board, release_dm, release_cc2, guard):
    removed = []
    detached = []
    for track in list(board.GetTracks()):
        uid, net = track.m_Uuid.AsString(), track.GetNetname()
        if ((release_dm and net == "USB_DM")
                or (release_cc2 and net == "USB_CC2" and uid[:8] in CC2_LOCAL_PREFIXES)):
            removed.append(uid)
            detached.append(track)
    for track in detached:
        board.Remove(track)
    grid = Grid(board, BOX, GRID)
    front = pcb.F_Cu
    results = []
    for net, terminals in PADS.items():
        track, via, own = build(board, grid, net, WIDTH, CLEARANCE,
                              [front, pcb.In2_Cu, pcb.In3_Cu, pcb.B_Cu], CLEARANCE, guard)
        # A barrel must give access to at least one of the three alternatives.
        via |= track[pcb.In2_Cu] & track[pcb.In3_Cu] & track[pcb.B_Cu]
        launches = []
        for terminal in terminals:
            initial = island_cells(grid, [pad(board, terminal)], track, [front], WIDTH / 2)
            sites, visited = launch_candidates(grid, track[front], via, initial)
            launches.append({"terminal": terminal, "visited": visited, "sites": [
                {"position_mm": list(position), "lead_mm": round(length, 5)}
                for position, length in sorted(sites.items())]})
        left, right = (launch["sites"] for launch in launches)
        count = sum(math.dist(a["position_mm"], b["position_mm"]) >= MIN_BARREL_SPACING
                    for a in left for b in right)
        row = {"net": net, "separated_site_pairs": count, "launches": launches}
        # Only this released-CC2 case keeps the previously verified DM copper.
        if release_cc2 and not release_dm and guard == .45 and net == "USB_DP":
            assert len(left) == 1
            a = grid.cell(*left[0]["position_mm"])
            segments = []
            for site in right:
                b = grid.cell(*site["position_mm"])
                for layer in (pcb.In2_Cu, pcb.In3_Cu, pcb.B_Cu):
                    if track[layer][a] or track[layer][b]:
                        continue
                    path, cost = route(track, via, own, grid, [(layer, *a)], [(layer, *b)], 1.5, [layer])
                    if path:
                        segments.append({"layer": board.GetLayerName(layer),
                                         "b6_mm": left[0]["position_mm"],
                                         "a6_mm": site["position_mm"], "length_mm": round(cost, 5)})
            row["crossovers_within_window"] = segments
        results.append(row)
    return {"removed_uuids": sorted(removed), "via_guard_mm": guard, "signals": results}


def add_dp_barrel_after_cc2_release(board, position):
    detached = [t for t in board.GetTracks()
                if t.GetNetname() == "USB_CC2" and t.m_Uuid.AsString()[:8] in CC2_LOCAL_PREFIXES]
    assert len(detached) == len(CC2_LOCAL_PREFIXES)
    for track in detached:
        board.Remove(track)
    via = pcb.PCB_VIA(board)
    via.SetViaType(pcb.VIATYPE_THROUGH)
    via.SetWidth(pcb.FromMM(.45))
    via.SetDrill(pcb.FromMM(.2))
    via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
    via.SetPosition(pcb.VECTOR2I(*(pcb.FromMM(coord) for coord in position)))
    board.Add(via)
    via.SetNetCode(board.FindNet("USB_DP").GetNetCode())
    return via.m_Uuid.AsString()


def assert_serialized_dp_barrel(path, uuid):
    # KiCad can reassign a via to copper at the same location when serializing.
    # Inspect the saved record that the next router process actually reads.
    import re
    copper = path.read_text()
    record = next(part.group() for part in re.finditer(r'^\t\(via\b.*?^\t\)', copper, re.M | re.S)
                  if f'(uuid "{uuid}")' in part.group())
    assert '(net "USB_DP")' in record and '(layers "F.Cu" "B.Cu")' in record, record


def probe_cc2_recovery(source, position):
    board = pcb.LoadBoard(str(source))
    uuid = add_dp_barrel_after_cc2_release(board, position)
    first, second = TERMINALS["CC2"]
    with tempfile.TemporaryDirectory() as directory:
        temporary = Path(directory) / source.name
        pcb.SaveBoard(str(temporary), board)
        assert_serialized_dp_barrel(temporary, uuid)
        run = subprocess.run(
            [sys.executable, str(TOOLS / "route_open_join.py"), str(temporary), str(temporary),
             "--a", first, "--b", second, "--layers", "F,In2,In3,B", "--margin", "1.65",
             "--guard", ".45", "--grid", str(GRID), "--dry"],
            capture_output=True, text=True)
    if run.returncode not in (0, 2, 3):
        raise RuntimeError(run.stderr + run.stdout)
    result = json.loads(next(line for line in run.stdout.splitlines() if line.startswith("{")))
    return {"occupied_dp_via_mm": position, "serialized_barrel_net": "USB_DP",
            "cc2_anchor": second, "margin_mm": 1.65, "via_guard_mm": .45, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", default="layout-eth-rxd2-usb-vbus-width.json")
    parser.add_argument("--output", type=Path, default=HERE / "eth-rxd2-connector-via-pairs.json")
    parser.add_argument("--case", type=int, choices=range(6), help=argparse.SUPPRESS)
    args = parser.parse_args()
    checkpoint = json.loads((BASE / args.checkpoint).read_text())
    source = BASE / checkpoint["board"]
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == checkpoint["sha256"]
    setups = [(release_dm, release_cc2, guard)
              for release_dm, release_cc2 in ((False, False), (False, True), (True, True))
              for guard in (.45, .7)]
    if args.case is not None:
        board = pcb.LoadBoard(str(source))
        print(json.dumps(screen_case(board, *setups[args.case])), flush=True)
        os._exit(0)
    cases = []
    for index in range(len(setups)):
        output = subprocess.run([sys.executable, __file__, "--checkpoint", args.checkpoint,
                                 "--case", str(index)], check=True, capture_output=True, text=True)
        cases.append(json.loads(next(line for line in output.stdout.splitlines() if line.startswith("{"))))
    release_cc2_dp = cases[2]["signals"][0]
    shared_b6_site = release_cc2_dp["launches"][0]["sites"][0]["position_mm"]
    recovery = probe_cc2_recovery(source, shared_b6_site)
    for case in cases:
        for signal in case["signals"]:
            for launch in signal["launches"]:
                launch["site_count"] = len(launch["sites"])
                if signal is not release_cc2_dp:
                    del launch["sites"]
    report = {
        "pcb_sha256": sha, "window_mm": BOX, "grid_mm": GRID, "track_width_mm": WIDTH,
        "clearance_mm": CLEARANCE, "lead_limit_mm": MAX_LEAD, "barrel_spacing_min_mm": MIN_BARREL_SPACING,
        "via_diameter_drill_mm": [.45, .2], "cases": cases,
        "cc2_recovery_with_only_shared_dp_barrel": recovery,
        "scope": "Necessary landing-site screen only, with no route or rule changes to the saved PCB."
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
