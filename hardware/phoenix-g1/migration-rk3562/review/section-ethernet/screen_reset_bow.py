"""Measure MDC access with a bowed reset trace and fixed reset endpoints."""
import json
import math
from pathlib import Path
import sys

from historical import digest, inventory, read_board, segment_distance
from screen_resume import PARENT, RESET, screen, xy_records


def main(path):
    if digest(path) != PARENT:
        raise ValueError("Unexpected parent PCB hash")
    board = read_board(path)
    pads, copper, holes, _ = inventory(board)
    records = xy_records(board)
    track_ids = {uid for uid, record in records.items() if record["kind"] == "segment"}
    reset = records[RESET]
    start, end = reset["xy_mm"]
    assert reset["net"] == "PHY_RESET_N" and start == (66.05, 32.375)
    assert end == (66.05, 31.625)

    # Model only the movement of the middle segment. The two terminal
    # connections and the balance of the reset trace remain fixed.
    foreign = [item for item in copper if item[5] != RESET]
    bounds = (64, 30, 66.3, 33)
    pad = pads["U5.13"]
    cases = {}
    limiters = set()
    for x in (66.05, 66.06, 66.075, 66.15, 66.25, 66.30, None):
        model = foreign.copy()
        path_xy = None
        clearance = None
        if x is not None:
            offset = x - start[0]
            path_xy = [start, (x, start[1] - offset), (x, end[1] + offset), end] if offset else [start, end]
            local = [item for item in foreign if item[1] != reset["net"]
                     and ("F.Cu" in item[0] or "*.Cu" in item[0])
                     and math.dist(item[3], (66.175, 32)) <= item[4] + 1.5]
            margins = []
            for a, b in zip(path_xy, path_xy[1:]):
                def distance(p, a=a, b=b):
                    return segment_distance(p, a, b) - 0.1

                model.append((["F.Cu"], reset["net"], 0.2,
                              tuple((i + j) / 2 for i, j in zip(a, b)),
                              math.dist(a, b) / 2 + 0.1, RESET, distance))
                steps = math.ceil(math.dist(a, b) / 0.005)
                for i in range(steps + 1):
                    xy = tuple(s + (t - s) * i / steps for s, t in zip(a, b))
                    margins.extend((item[6](xy) - 0.1 - item[2], item[5], xy)
                                   for item in local)
            margin, uid, xy = min(margins)
            clearance = dict(margin_mm=round(margin, 6), uuid=uid, xy_mm=xy)
            limiters.add(uid)

        result = screen(pad, model, holes, bounds, 0.01, track_ids)
        limiters.update(result["frontier_uuids"])
        if result["best_sampled_pth"]:
            limiters.add(result["best_sampled_pth"]["limiting_uuid"])
        cases[str(x) if x is not None else "middle_segment_omitted_in_model"] = dict(
            reset_centerline_mm=path_xy, sampled_reset_clearance=clearance, mdc=result)

    print(json.dumps(dict(parent_sha256=PARENT, original_reset={RESET: reset},
                          mdc_pad=pad, bounds_mm=bounds, trials=cases,
                          limiting_objects={uid: records[uid] for uid in sorted(limiters)}),
                     indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
