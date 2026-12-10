"""Screen MDC launch alternatives on the private parent without writing PCB copper."""
from collections import deque
import json
import math
from pathlib import Path
import sys

from historical import digest, entries, field, inventory, number, read_board, rotate

PARENT = "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
RESET = "d07609f3-aed3-43c6-b085-263dfb28f009"
TRACK_RADIUS = 0.1
ANNULUS_RADIUS = 0.225
DRILL_RADIUS = 0.1
HOLE_CLEARANCE = 0.25


def inside(xy, window, inset=0):
    x, y = xy
    left, top, right, bottom = window
    return left + inset <= x <= right - inset and top + inset <= y <= bottom - inset


def xy_records(board):
    records = {}
    for kind in ("segment", "via"):
        for record in entries(board, kind):
            uuid = field(record, "uuid")[0]
            xy = ([number(record, "start"), number(record, "end")] if kind == "segment"
                  else [number(record, "at")])
            records[uuid] = dict(net=field(record, "net")[0], xy_mm=xy,
                                 layer=field(record, "layer") or field(record, "layers"),
                                 kind=kind)
    for footprint in entries(board, "footprint"):
        reference = next(item[2] for item in entries(footprint, "property")
                         if item[1] == "Reference")
        x, y, *angle = number(footprint, "at")
        for pad in entries(footprint, "pad"):
            px, py, *_ = number(pad, "at")
            dx, dy = rotate(px, py, angle[0] if angle else 0)
            records[field(pad, "uuid")[0]] = dict(
                kind="pad", pad=f"{reference}.{pad[1]}", xy_mm=[x + dx, y + dy],
                net=field(pad, "net", [""])[0], layer=field(pad, "layers"))
    return records


def screen(pad, copper, holes, window, step, track_uuids):
    origin = tuple(pad["xy"])
    span = math.hypot(window[2] - window[0], window[3] - window[1])
    local = [item for item in copper if item[1] != pad["net"]
             and math.dist(item[3], origin) <= item[4] + span + 0.5]
    front = [item for item in local if "F.Cu" in item[0] or "*.Cu" in item[0]]
    drills = [hole for hole in holes if math.dist(hole[0], origin) <= span + 0.6]
    source_outline = next(item[6] for item in copper if item[5] == pad["uuid"])
    pending = deque([(0, 0)])
    seen = {(0, 0)}
    reachable = exits = sites = 0
    frontier = set()
    closest_site = None
    while pending:
        i, j = pending.popleft()
        xy = tuple(round(p + d * step, 6) for p, d in zip(origin, (i, j)))
        if not inside(xy, window):
            continue
        blockers = {item[5] for item in front
                    if item[6](xy) < TRACK_RADIUS + item[2] - 1e-8}
        if blockers:
            frontier.update(blockers)
            continue
        reachable += 1
        exits += not inside(xy, window, step)
        if inside(xy, window, ANNULUS_RADIUS) and source_outline(xy) >= ANNULUS_RADIUS:
            margins = []
            for item in local:
                clearance = ANNULUS_RADIUS + item[2]
                if item[5] not in track_uuids:
                    clearance = max(clearance, DRILL_RADIUS + HOLE_CLEARANCE)
                margins.append((item[6](xy) - clearance, item[5]))
            margins.extend(
                (math.dist(xy, center) - radius - DRILL_RADIUS - HOLE_CLEARANCE, uuid)
                for center, radius, uuid in drills)
            margin, limiter = min(margins)
            if closest_site is None or margin > closest_site["margin_mm"]:
                closest_site = {"xy_mm": xy, "margin_mm": round(margin, 9),
                                "limiting_uuid": limiter}
            sites += margin >= -1e-8
        for neighbor in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
            if neighbor not in seen:
                pending.append(neighbor)
                seen.add(neighbor)
    return dict(reachable=reachable, boundary_samples=exits, pth_samples=sites,
                best_sampled_pth=closest_site, frontier_uuids=sorted(frontier))


def main(path):
    assert digest(path) == PARENT
    board = read_board(path)
    pads, copper, holes, _ = inventory(board)
    records = xy_records(board)
    assert records[RESET]["net"] == "PHY_RESET_N"
    report = {}
    tracks = {uuid for uuid, record in records.items() if record["kind"] == "segment"}
    for endpoint, window in (("U1.AC1", (36, 24, 39, 27)),
                             ("U5.13", (64, 30, 66, 33))):
        layers = {"F.Cu", "In2.Cu", "In3.Cu"}
        # Over-approximate repositioning by omitting local objects entirely in
        # this model. Their omission is neither a PCB edit nor a route replay.
        local = {uuid for uuid, record in records.items()
                 if record["kind"] in {"segment", "via"}
                 and all(inside(xy, window) for xy in record["xy_mm"])
                 and (record["kind"] == "via" or layers.intersection(record["layer"]))}
        reset = {RESET} if endpoint == "U5.13" else set()
        trials = {}
        hypotheses = [("fixed", set()), ("omit_local_for_screen", local | reset)]
        if reset:
            hypotheses.insert(1, ("omit_reset_for_screen", reset))
        hypotheses = [(name, omitted, window) for name, omitted in hypotheses]
        if reset:
            hypotheses.append(("full_east_strip_in_model", local | reset, (64, 30, 66.3, 33)))
        for name, omitted, bounds in hypotheses:
            obstacles = [item for item in copper if item[5] not in omitted]
            drills = [item for item in holes if item[2] not in omitted]
            trials[name] = dict(
                bounds_mm=bounds,
                omitted_objects={uuid: records[uuid] for uuid in sorted(omitted)},
                steps={step: screen(pads[endpoint], obstacles, drills, bounds, step, tracks)
                       for step in (0.025, 0.01)})
        report[endpoint] = dict(pad=pads[endpoint], window_mm=window, trials=trials)
    limiting_objects = set()
    for launch in report.values():
        for trial in launch["trials"].values():
            for result in trial["steps"].values():
                limiting_objects.update(result["frontier_uuids"])
                if result["best_sampled_pth"]:
                    limiting_objects.add(result["best_sampled_pth"]["limiting_uuid"])
    print(json.dumps({
        "parent_sha256": PARENT,
        "launches": report,
        "limiting_objects": {uuid: records[uuid] for uuid in sorted(limiting_objects)},
    }, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
