"""Screen U1.AC1 on the parent and on a relaxed TXD3 geometry."""
import importlib.util
import json
from pathlib import Path
import sys

from prior import BASE_HASH, TXD3
from study import digest


def main(historical, board, output):
    spec = importlib.util.spec_from_file_location("historical", historical)
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    assert digest(board) == BASE_HASH
    pads, copper, holes, _ = model.inventory(model.read_board(board))
    windows = (36, 24, 39, 27)
    result = {}
    for pose, obstacles in (
        ("parent", copper),
        ("without_six_txd3_segments", [item for item in copper if item[5] not in TXD3]),
    ):
        result[pose] = [
            model.screen_front_launch(pads["U1.AC1"], obstacles, holes, windows, step)
            for step in (.025, .01)
        ]
    output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
