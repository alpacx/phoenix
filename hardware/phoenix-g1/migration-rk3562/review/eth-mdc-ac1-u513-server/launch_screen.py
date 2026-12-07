"""Repeat the historical launch screen on the native DRC coupons."""
import argparse
import json
from pathlib import Path
import runpy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("historical", type=Path, help="study.py from commit db5823a")
    parser.add_argument("board", type=Path, help="private phy-joint.kicad_pcb with coupons alongside")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    historical = runpy.run_path(str(args.historical))
    result = {}
    endpoints = (
        ("U1.AC1", (36, 24, 39, 27), "txd3_retreat"),
        ("U5.13", (64, 30, 66, 33), "reset_retreat"),
    )
    for pad, window, retreat in endpoints:
        result[pad] = {}
        for layout in (args.board.stem, retreat):
            path = args.board.with_name(layout + ".kicad_pcb")
            pads, copper, holes, _ = historical["inventory"](historical["read_board"](path))
            for step in (0.05, 0.025):
                summary = historical["screen_front_launch"](
                    pads[pad], copper, holes, window, step
                )
                result[pad].setdefault(layout, []).append(summary)
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
