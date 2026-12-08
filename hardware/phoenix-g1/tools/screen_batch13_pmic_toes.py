"""Screen actual front pad toes for local PMIC routes at the retained copper clearance."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

import pcbnew as pcb

from pcb_bounds import inflated_box
from pcb_power_leg import make

PINS = ("44", "46", "48", "20", "21", "23", "25", "26", "27", "31", "61", "65", "9", "12", "13")


def direction(number):
    if number <= 17:
        return -1, 0
    if number <= 34:
        return 0, 1
    if number <= 51:
        return 1, 0
    return 0, -1


def label(item):
    if isinstance(item, pcb.PAD):
        return item.GetParentFootprint().GetReference() + "." + item.GetNumber()
    return item.GetNetname() + ":" + item.m_Uuid.AsString()


def screen(board, pad, objects, width):
    layer = pcb.F_Cu
    position = tuple(pad.GetPosition())
    vx, vy = direction(int(pad.GetNumber()))
    search_area = inflated_box(pad, 650000)
    obstacles = [(label(item), item.GetEffectiveShape(layer))
                 for item in objects
                 if item.IsOnLayer(layer) and item.GetNetCode() != pad.GetNetCode()
                 and search_area.Intersects(item.GetBoundingBox())]
    pad_shape = pad.GetEffectiveShape(layer)
    blocked = collections.Counter()
    valid = []
    considered = 0
    for radial in range(360000, 470001, 5000):
        for lateral in range(-40000, 40001, 5000):
            start = (position[0] + vx * radial - vy * lateral, position[1] + vy * radial + vx * lateral)
            end = (start[0] + vx * 40000, start[1] + vy * 40000)
            # Requiring a hit with the smaller disc leaves 15 µm nominal radial overlap.
            contact = pcb.SHAPE_CIRCLE(pcb.VECTOR2I(*start), width // 2 - 15000)
            if not pad_shape.Collide(contact):
                continue
            considered += 1
            stub = make(board, start, end, width, pad.GetNetCode(), layer)
            copper = stub.GetEffectiveShape(layer)
            failures = [name for name, obstacle in obstacles if copper.Collide(obstacle, 199999)]
            if failures:
                blocked.update(failures)
            else:
                valid.append((start, end))
    return {
        "width_mm": width / 1e6,
        "toe_contacts_tested": considered,
        "clear_radial_stubs": len(valid),
        "first_clear_stubs_nm": valid[:5],
        "obstacle_counts": dict(blocked.most_common()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    b = pcb.LoadBoard(str(args.board))
    pmic = b.FindFootprintByReference("U4")
    objects = [*b.GetTracks(), *(pad for footprint in b.GetFootprints() for pad in footprint.Pads())]
    rows = []
    for pin in PINS:
        pad = pmic.FindPadByNumber(pin)
        widths = (200000, 350000) if pad.GetNetname().startswith("PMIC_SW") else (200000,)
        rows.append({
            "pad": "U4." + pin,
            "net": pad.GetNetname(),
            "cases": [screen(b, pad, objects, width) for width in widths],
        })
    report = {
        "board_sha256": hashlib.sha256(args.board.read_bytes()).hexdigest(),
        "clearance_mm": 0.20,
        "radial_length_mm": 0.04,
        "step_mm": 0.005,
        "minimum_radial_contact_mm": 0.015,
        "cases": rows,
        "scope": "Bounded no-via radial contact screen. A clear stub still requires a full route and native DRC.",
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
