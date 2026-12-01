"""Screen ordinary through-via access after clearing eligible peripheral branches."""
from collections import deque
from pathlib import Path
import hashlib
import json
import math
import re
import sys
import tempfile

import pcbnew as pcb

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from route_open_join import Grid, build, island_cells

RADIO = ("U25.10", "U25.11", "U25.15", "U25.16", "U25.17", "U25.18", "U25.19")
FLASH = ("U8001.C2", "U8001.M5", "U8001.M6")
GROUND = ("U8001.N2", "U8001.N5", "U8001.C4")
MOVES = ("C2002", "C2008", "C2009", "R2012")


def name(item):
    return item.m_Uuid.AsString()


def pos(item):
    return tuple(pcb.ToMM(value) for value in item.GetPosition())


def pad(board, endpoint):
    ref, pin = endpoint.split(".")
    return board.FindFootprintByReference(ref).FindPadByNumber(pin)


def shielded_ground_sites(board):
    ground = board.GetConnectivity().GetConnectedItems(pad(board, "U4.69"))
    return [pos(item) for item in ground if item.GetClass() == 'PCB_VIA']


def reachable(grid, blocked, seeds):
    steps = ((0, 1), (1, 0), (0, -1), (-1, 0),
             (1, 1), (1, -1), (-1, 1), (-1, -1))
    reached = set(seeds)
    queue = deque(seeds)
    while queue:
        i, j = queue.popleft()
        for dx, dy in steps:
            x, y = i + dx, j + dy
            if not (0 <= x < grid.nx and 0 <= y < grid.ny):
                continue
            if (x, y) in reached or blocked[x, y]:
                continue
            if dx and dy and (blocked[x, j] or blocked[i, y]):
                continue
            reached.add((x, y))
            queue.append((x, y))
    return reached


def screen(board, endpoint, gnd, guard, span=3):
    source = pad(board, endpoint)
    x, y = pos(source)
    grid = Grid(board, (x-span, y-span, x+span, y+span), .025)
    track, via, _ = build(board, grid, source.GetNetname(), .20, .20,
                          [pcb.B_Cu], .0762, guard)
    seeds = {(i, j) for layer, i, j in island_cells(grid, [source], track, [pcb.B_Cu], 0)}
    cells = reachable(grid, track[pcb.B_Cu], seeds)
    sites = [grid.world(i, j) for i, j in cells if not via[i, j]]
    sites.sort(key=lambda site: (math.dist((x, y), site), site))
    referenced = [site for site in sites if any(math.dist(site, g) <= 1.50 for g in gnd)]
    picks = []
    for site in sites:
        if all(math.dist(previous, site) >= .3 for previous in picks):
            picks.append(site)
    return {
        "terminal": endpoint,
        "network": source.GetNetname(),
        "reached": len(cells),
        "max_extent_mm": round(max((math.dist((x, y), grid.world(i, j)) for i, j in cells), default=0), 4),
        "ordinary_sites": len(sites),
        "within_1p50_mm_ground_via": len(referenced),
        "closest_representatives": [
            {"position_mm": site,
             "nearest_existing_ground_via_mm": round(min(math.dist(site, g) for g in gnd), 5)}
            for site in picks[:12]
        ],
    }


def expose_peripheral_lands(board):
    terminal_tracks = {}
    part_ids = set()
    conditional_nets = {"WIFI_D2", "WIFI_VBAT", "WIFI_XIN", "WIFI_XTAL_OUT", "+3V3_IO", "GND"}
    for ref in MOVES:
        part = board.FindFootprintByReference(ref)
        part_ids.add(name(part))
        for terminal in part.Pads():
            for track in board.GetConnectivity().GetConnectedTracks(terminal):
                if track.GetClass() == 'PCB_VIA':
                    continue
                assert track.GetNetname() in conditional_nets
                terminal_tracks[name(track)] = track.GetNetname()
    return terminal_tracks, part_ids


def lift_vbat_tail(board):
    """Clear the rear capacitor branch while keeping the two module VBAT barrels."""
    prefixes = {"5e010159", "353e0242", "33f29c45", "86f4cc23",
                "26b8a13d", "31aa9ce9", "feb925f3", "3fa4d0c6"}
    cut = {name(t) for t in board.GetTracks()
           if t.GetNetname() == "WIFI_VBAT" and t.GetLayer() == pcb.B_Cu
           and name(t)[:8] in prefixes}
    assert len(cut) == len(prefixes)
    return cut


def expose_flash_lands(board):
    """Test a collective local fanout release while keeping the eMMC ball map."""
    window = pcb.BOX2I(pcb.VECTOR2I(34000000, 4500000), pcb.VECTOR2I(6000000, 8500000))
    refs = ("R8002", "R8004", "C8001")
    parts = [board.FindFootprintByReference(ref) for ref in refs]
    tracks = {name(t) for part in parts for terminal in part.Pads()
              for t in board.GetConnectivity().GetConnectedTracks(terminal)
              if t.GetClass() != "PCB_VIA"}
    fanout_nets = {"EMMC_RESET_N", "EMMC_IO_1V8"}
    tracks.update(name(t) for t in board.GetTracks()
                  if t.GetNetname() in fanout_nets
                  and window.Contains(t.GetStart()) and window.Contains(t.GetEnd()))
    return refs, tracks, {name(part) for part in parts}


RECORD = re.compile(r'^\t\((segment|arc|via|footprint)\b[^\n]*\n.*?^\t\)\n', re.M | re.S)
UUID = re.compile(r'^\t\t\(uuid "([^"]+)"\)', re.M)


def without(source, removed):
    records_seen = set()

    def keep(match):
        record = match.group()
        key = UUID.search(record).group(1)
        if key not in removed:
            return record
        records_seen.add(key)
        return ""

    text = RECORD.sub(keep, source.read_text())
    assert records_seen == removed
    return text


def main():
    source = Path(sys.argv[1]).resolve()
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert digest == "0e53e2d6db129e6a80131e5e06d34a22ea74e3e25eb4090569c2e4f655907cd1"
    output = Path(sys.argv[2])
    baseline = pcb.LoadBoard(str(source))
    baseline.BuildConnectivity()
    gnd = shielded_ground_sites(baseline)
    result = {
        "source_sha256": digest,
        "grid_mm": .025,
        "window_each_side_mm": 3.0,
        "guards_mm": [.35, .5],
        "width_mm": .20,
        "baseline": [screen(baseline, endpoint, gnd, .5) for endpoint in RADIO + FLASH + GROUND],
    }
    removed, parts = expose_peripheral_lands(baseline)
    tail = lift_vbat_tail(baseline)
    result["passives_removed_from_search"] = list(MOVES)
    result["terminal_tracks_removed_from_search"] = removed
    result["vbat_tail_tracks_removed_from_search"] = sorted(tail)
    flash_refs, flash_copper, flash_parts = expose_flash_lands(baseline)
    result["flash_passives_removed_from_search"] = flash_refs
    result["flash_tracks_removed_from_search"] = sorted(flash_copper)
    with tempfile.TemporaryDirectory() as directory:
        location = Path(directory)
        for variant, ids in (
            ("passives", parts | removed.keys()),
            ("passives-and-tail", parts | removed.keys() | tail),
            ("flash-repack-window", flash_parts | flash_copper),
        ):
            (location / (variant + ".kicad_pcb")).write_text(without(source, ids))
        jointly = pcb.LoadBoard(str(location / "passives.kicad_pcb"))
        result["passives_only"] = [screen(jointly, endpoint, gnd, .5) for endpoint in RADIO]
        flash = pcb.LoadBoard(str(location / "flash-repack-window.kicad_pcb"))
        result["flash_after_local_fanout_release"] = [screen(flash, endpoint, gnd, .5)
                                                      for endpoint in FLASH + GROUND]
        exposed = pcb.LoadBoard(str(location / "passives-and-tail.kicad_pcb"))
        result["passives_and_vbat_tail"] = {
            str(guard): [screen(exposed, endpoint, gnd, guard) for endpoint in RADIO[:2]]
            for guard in (.35, .5)
        }
    output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
