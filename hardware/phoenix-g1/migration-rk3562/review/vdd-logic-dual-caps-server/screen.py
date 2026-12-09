"""Read-only KiCad screening of the two movable capacitors near L401.2."""
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
import time

import pcbnew as p

started = time.perf_counter()
path = Path(sys.argv[1])
digest = hashlib.sha256(path.read_bytes()).hexdigest()
assert digest == "4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2"
board = p.LoadBoard(str(path))
board.BuildConnectivity()
parts = {f.GetReference(): f for f in board.GetFootprints()}
refs = ("C1613", "C1615")
source = parts["L401"].FindPadByNumber("2")
anchor = tuple(source.GetPosition())
step = int(sys.argv[2])
rotation_step = int(sys.argv[3])
uid = lambda item: item.m_Uuid.AsString()
conn = board.GetConnectivity()

def group(pad):
    return [pad, *conn.GetConnectedItems(pad)]

def members(pad):
    return sorted({f"{x.GetParentFootprint().GetReference()}.{x.GetNumber()}"
                   for x in group(pad) if isinstance(x, p.PAD)})

def local_return(ref):
    pad = parts[ref].FindPadByNumber("2")
    return [{"uuid": uid(t), "type": t.GetClass(),
             "start_nm": list(t.GetStart()), "end_nm": list(t.GetEnd())}
            for t in board.GetTracks()
            if t.IsOnLayer(p.B_Cu) and t.GetNetCode() == pad.GetNetCode()
            and t.GetEffectiveShape(p.B_Cu).Collide(pad.GetEffectiveShape(p.B_Cu))]

window = p.BOX2I(p.VECTOR2I(anchor[0] - 6500000, anchor[1] - 6500000),
                 p.VECTOR2I(13000000, 13000000))
copper = [*board.GetTracks(), *(q for f in parts.values()
                                if f.GetReference() not in refs for q in f.Pads())]
copper = [o for o in copper if window.Intersects(o.GetBoundingBox())]
source_ids = {uid(x) for x in group(source)}
output = {}
for side in (p.F_Cu, p.B_Cu):
    courts = [(ref, f.GetCourtyard(side)) for ref, f in parts.items()
              if ref not in refs and f.GetLayer() == side
              and window.Intersects(f.GetBoundingBox())]
    # Apply the projected J2 envelope to either face of this study.
    courts = [(ref, court) for ref, court in courts if ref != "J2"]
    courts.append(("J2", parts["J2"].GetCourtyard(p.F_Cu)))
    foil = [(o.GetNetCode(), o.GetBoundingBox(), o.GetEffectiveShape(side))
            for o in copper if o.IsOnLayer(side)]
    source_copper = [o for o in copper if o.IsOnLayer(side) and uid(o) in source_ids]
    grid = [(x, y) for x in range(-4000000, 4000001, step)
            for y in range(-4000000, 4000001, step)
            if math.hypot(x, y) <= 4000000]
    sites = {}
    counts = {}
    for ref in refs:
        cap = p.FOOTPRINT(parts[ref])
        if cap.GetLayer() != side:
            cap.Flip(cap.GetPosition(), False)
        placements = []
        mechanical = 0
        direct = 0
        blockers = Counter()
        for angle, (dx, dy) in itertools.product(range(0, 360, rotation_step), grid):
            xy = (anchor[0] + dx, anchor[1] + dy)
            cap.SetOrientationDegrees(angle)
            cap.SetPosition(p.VECTOR2I(*xy))
            court = cap.GetCourtyard(side).Clone()
            hits = [name for name, other in courts if court.Collide(other, 100000)]
            if hits:
                blockers.update(hits)
                continue
            mechanical += 1
            clear = True
            for pad in cap.Pads():
                box = pad.GetBoundingBox()
                box.Inflate(202000)
                shape = pad.GetEffectiveShape(side)
                if any(net != pad.GetNetCode() and box.Intersects(bounds)
                       and shape.Collide(obstacle, 202000)
                       for net, bounds, obstacle in foil):
                    clear = False
                    break
            if clear:
                positive = cap.FindPadByNumber("1").GetEffectiveShape(side)
                direct += any(positive.Collide(o.GetEffectiveShape(side))
                              for o in source_copper)
                placements.append((xy, angle, court))
        sites[ref] = placements
        counts[ref] = {"courtyard_pass": mechanical, "pad_clearance_pass": len(placements),
                       "direct_source_contacts": direct,
                       "courtyard_blockers": dict(blockers.most_common(8))}
    pairs = [(a[0], a[1], b[0], b[1]) for a, b in itertools.product(*(sites[r] for r in refs))
             if not a[2].Collide(b[2], 100000)]
    output[board.GetLayerName(side)] = {"sites": counts, "pair_count": len(pairs),
                                      "examples_nm_deg": pairs[:5]}

pads = ["L401.2", "C1613.1", "C1615.1", "C1612.1"]
manifest = json.loads(Path(sys.argv[4]).read_text())
pad_lookup = {f"{ref}.{pad.GetNumber()}": pad
              for ref, part in parts.items() for pad in part.Pads()}
pairs = manifest["verified_pairs"]
failed = [[a, b] for a, b in pairs if uid(pad_lookup[b]) not in
          {uid(x) for x in group(pad_lookup[a])}]
print(json.dumps({
    "sha256": digest,
    "baseline_pairs": len(pairs), "failed_baseline_pairs": failed,
    "pad_groups": {key: members(parts[key.split(".")[0]].FindPadByNumber(key.split(".")[1]))
                   for key in pads},
    "origin_returns": {ref: local_return(ref) for ref in refs},
    "grid_mm": step / 1e6, "rotation_step_deg": rotation_step, "center_radius_mm": 4,
    "courtyard_margin_mm": 0.1, "foreign_copper_margin_mm": 0.202,
    "faces": output, "elapsed_s": round(time.perf_counter() - started, 3),
}, indent=2))
