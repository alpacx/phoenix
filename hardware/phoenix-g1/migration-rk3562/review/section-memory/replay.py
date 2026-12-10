"""Replay named rail coupons on a private PCB and save the pre-delta geometry."""
from hashlib import sha256
from pathlib import Path
import json

import sys
import uuid

import pcbnew as p

from screen import PARENT, RAIL, uid


def xy(point):
    return [p.ToMM(point.x), p.ToMM(point.y)]


def vector(point):
    return p.VECTOR2I(*(p.FromMM(v) for v in point))


def compressed(path):
    out = [path[0]]
    for i, current in enumerate(path[1:-1], 1):
        previous, following = path[i - 1], path[i + 1]
        if (previous[2] != current[2] or current[2] != following[2]
                or tuple(round(current[j] - previous[j], 5) for j in (0, 1))
                != tuple(round(following[j] - current[j], 5) for j in (0, 1))):
            out.append(current)
    return [*out, path[-1]]


def main(source, screening, dest, targets, hypothesis=2, remove_unused_lands=False):
    assert sha256(source.read_bytes()).hexdigest() == PARENT
    assert source.resolve() != dest.resolve()
    data = json.loads(screening.read_text())
    assert data["parent_sha256"] == PARENT
    traces = {row["pad"]: compressed(row["path_to_L403_2"])
              for row in data["hypotheses"][hypothesis]["pads"] if row["pad"] in targets}
    assert set(traces) == set(targets)
    board = p.LoadBoard(str(source))
    code = board.FindNet(RAIL).GetNetCode()
    existing = [*board.GetTracks(), *(q for fp in board.GetFootprints() for q in fp.Pads())]
    proposals = []
    for target, path in traces.items():
        minimum = [min(q[i] for q in path) - .55 for i in (0, 1)]
        maximum = [max(q[i] for q in path) + .55 for i in (0, 1)]
        bounds = p.BOX2I(vector(minimum), vector([b - a for a, b in zip(minimum, maximum)]))
        prior = [{"uuid": uid(obj), "type": obj.GetClass(), "net": obj.GetNetname(),
                  "xy_mm": xy(obj.GetPosition()), "layer": board.GetLayerName(obj.GetLayer())}
                 for obj in existing if bounds.Intersects(obj.GetBoundingBox())]
        proposals.append({"target": target, "bounds_mm": [minimum, maximum],
                          "prior_objects": sorted(prior, key=lambda row: row["uuid"]),
                          "path": path, "hypothesis": hypothesis, "remove_unused_lands": remove_unused_lands,
                          "width_mm": .20, "via_mm": [.45, .20]})
    dest.with_suffix(".plan.json").write_text(json.dumps(proposals, indent=2) + "\n")

    for target, path in traces.items():
        for i, (start, end) in enumerate(zip(path, path[1:])):
            if start[2] == end[2]:
                obj = p.PCB_TRACK(board)
                obj.SetStart(vector(start[:2]))
                obj.SetEnd(vector(end[:2]))
                obj.SetWidth(p.FromMM(.20))
                obj.SetLayer(board.GetLayerID(start[2]))
            else:
                assert start[:2] == end[:2]
                obj = p.PCB_VIA(board)
                obj.SetPosition(vector(start[:2]))
                obj.SetViaType(p.VIATYPE_THROUGH)
                obj.SetLayerPair(p.F_Cu, p.B_Cu)
                obj.SetWidth(p.FromMM(.45))
                obj.SetDrill(p.FromMM(.20))
                if remove_unused_lands:
                    stack = obj.Padstack()
                    stack.SetUnconnectedLayerMode(p.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END)
                    obj.SetPadstack(stack)
            obj.SetUuid(p.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, f"{PARENT}/{target}/{i}"))))
            obj.SetNetCode(code)
            board.Add(obj)
    board.BuildConnectivity()
    p.ZONE_FILLER(board).Fill(board.Zones())
    p.SaveBoard(str(dest), board)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "screening", "destination"):
        parser.add_argument(name, type=Path)
    parser.add_argument("targets", nargs="+")
    parser.add_argument("--hypothesis", type=int, default=2)
    parser.add_argument("--remove-unused-lands", action="store_true")
    args = parser.parse_args()
    main(args.source, args.screening, args.destination, args.targets, args.hypothesis, args.remove_unused_lands)
