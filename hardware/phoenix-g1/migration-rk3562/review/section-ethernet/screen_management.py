"""Reapply the historical launch model to the pinned C1612 + R1503 parent."""
import json
from pathlib import Path
import sys

from historical import digest, inventory, read_board, screen_front_launch

TXD3 = {
    "08921fa5-08c4-4fe3-8426-e1a09acf09a8",
    "7a92b59d-6180-46f7-9581-ac24077d6fb9",
    "1198342f-87a4-45f1-be52-dcad93779fff",
    "82c83394-6f8d-4b67-b8bc-491075447fff",
    "dfc20673-2ee0-4aea-9e35-6a548a9acd2c",
    "99a83ef0-a2ea-4810-8e83-ac1711812a1a",
}
board = Path(sys.argv[1])
sha = digest(board)
assert sha == "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
pads, copper, holes, _ = inventory(read_board(board))
removed = [item for item in copper if item[5] in TXD3]
assert {item[5] for item in removed} == TXD3
result = {"parent_sha256": sha, "window_mm": [36, 24, 39, 27], "hypotheses": {}}
for hypothesis, obstacles in (
    ("fixed_parent", copper),
    ("omit_txd3_in_model", [item for item in copper if item[5] not in TXD3]),
):
    result["hypotheses"][hypothesis] = {
        end: [screen_front_launch(pads[end], obstacles, holes, (36, 24, 39, 27), step)
              for step in (0.025, 0.010)]
        for end in ("U1.AC1", "U1.AC2")
    }
result["omitted_txd3_uuids"] = sorted(TXD3)
print(json.dumps(result, indent=2))
