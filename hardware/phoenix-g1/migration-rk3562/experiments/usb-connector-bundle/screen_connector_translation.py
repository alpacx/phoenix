#!/usr/bin/env python3
"""Screen reversible edge-parallel translations of J1 and its ESD group."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import pcbnew as pcb

from screen import BASE, HERE
from screen_emmc_usb_placement import route_probe
from screen_joint_contacts import CC2_LOCAL_PREFIXES, TERMINALS
from widen_vbus import write

REFERENCES = ("J1", "U7", "U8", "U9")
OFFSETS_MM = (-1.0, -.75, -.5, -.25, .25, .5, .75, 1.0)
CHECKPOINT = "layout-eth-cfg-ext.json"
CARRY_NETS = {"USB_CC1", "USB_CC2", "USB_DM", "VBUS_RAW", "GND", "CHASSIS_GND"}


def pad_copper_near(board, moving):
    copper = [item for item in board.GetTracks()
              if pcb.ToMM(min(item.GetStart().x, item.GetEnd().x)) < 17
              and 10 < pcb.ToMM(item.GetStart().y) < 33]
    fixed = [footprint for footprint in board.GetFootprints()
             if footprint.GetReference() not in REFERENCES
             and pcb.ToMM(footprint.GetPosition().x) < 17
             and 7 < pcb.ToMM(footprint.GetPosition().y) < 34]
    court_hits = set()
    copper_hits = set()
    for footprint in moving:
        court = footprint.GetCourtyard(pcb.F_Cu)
        for other in fixed:
            their_court = other.GetCourtyard(pcb.F_Cu)
            if court.OutlineCount() and their_court.OutlineCount() and court.Collide(their_court):
                court_hits.add((footprint.GetReference(), other.GetReference()))
        for pad in footprint.Pads():
            pad_shape = pad.GetEffectiveShape(pcb.F_Cu)
            pad_copper = pad.GetBoundingBox()
            pad_copper.Inflate(pcb.FromMM(.21))
            for track in copper:
                if not track.IsOnLayer(pcb.F_Cu) or track.GetNetCode() == pad.GetNetCode():
                    continue
                if pad_copper.Intersects(track.GetBoundingBox()) and pad_shape.Collide(
                        track.GetEffectiveShape(pcb.F_Cu), pcb.FromMM(.2)):
                    copper_hits.add((footprint.GetReference(), pad.GetNumber(), track.GetNetname(),
                                     track.m_Uuid.AsString()))
    j1 = moving[0].GetCourtyard(pcb.F_Cu).BBox()
    return {"court_overlap": sorted(court_hits), "foreign_track_interference": sorted(copper_hits),
            "j1_courtyard_mm": [pcb.ToMM(j1.GetLeft()), pcb.ToMM(j1.GetTop()),
                                pcb.ToMM(j1.GetRight()), pcb.ToMM(j1.GetBottom())]}


def generate_pose(source, folder, offset):
    board = pcb.LoadBoard(str(source))
    shift = pcb.VECTOR2I(0, pcb.FromMM(offset))
    moving = [board.FindFootprintByReference(ref) for ref in REFERENCES]
    moved_copper = []
    for item in board.GetTracks():
        start, end = item.GetStart(), item.GetEnd()
        if (item.GetNetname() in CARRY_NETS and max(start.x, end.x) < 9200000
                and 14250000 < min(start.y, end.y) and max(start.y, end.y) < 25750000):
            moved_copper.append(item)
    for footprint in moving:
        footprint.Move(shift)
    for item in moved_copper:
        item.Move(shift)
    rows = pad_copper_near(board, moving)
    rows["moved_local_copper_uuids"] = sorted(item.m_Uuid.AsString() for item in moved_copper)
    rows["offset_y_mm"] = offset
    candidate = folder / f"shift-{offset}.kicad_pcb"
    pcb.SaveBoard(str(candidate), board)
    print(json.dumps(rows), flush=True)
    os._exit(0)


def run_probe(scratch, offset):
    directory = Path(scratch)
    placement = subprocess.run([sys.executable, __file__, "--pose", scratch, str(offset)],
                               check=True, capture_output=True, text=True)
    row = json.loads(next(line for line in placement.stdout.splitlines() if line.startswith("{")))
    pose_board = directory / f"shift-{offset}.kicad_pcb"
    # This relaxation gives the moved geometry its best chance at a new D+ route.
    for release in (False, True):
        dp = route_probe(pose_board, pose_board, TERMINALS["DP"], 2.1, .025,
                         cut=sorted(CC2_LOCAL_PREFIXES) if release else (), dry=True)
        row["dp_after_cc2_release" if release else "dp_with_shifted_copper"] = dp
    return row


def main():
    checkpoint = json.loads((BASE / CHECKPOINT).read_text())
    source = BASE / checkpoint["board"]
    sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert sha == checkpoint["sha256"]
    if sys.argv[1:2] == ["--pose"]:
        generate_pose(source, Path(sys.argv[2]), float(sys.argv[3]))
    with tempfile.TemporaryDirectory() as scratch:
        with ThreadPoolExecutor(max_workers=4) as executor:
            jobs = [executor.submit(run_probe, scratch, offset) for offset in OFFSETS_MM]
            poses = [job.result() for job in jobs]
    write(HERE / "eth-cfg-ext-usb-translation.json", {
        "parent_sha256": sha, "references": REFERENCES, "tested_direction": "parallel to left board edge",
        "scope": ("Reversible footprint/copper geometry probes. Boundary reconnection, all-pad groups, "
                  "case opening and native DRC need verification for an actual candidate."),
        "poses": poses,
    })


if __name__ == "__main__":
    main()
