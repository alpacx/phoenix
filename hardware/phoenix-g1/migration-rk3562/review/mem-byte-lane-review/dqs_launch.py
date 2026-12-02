"""Measure DQS launch order and nearby immovable copper without creating PCB objects."""
import hashlib
import json
import math
from pathlib import Path

import pcbnew as p

review = Path(__file__).resolve().parent
study = review.parent.parent / "experiments" / "phy-power-parallel"
path = study / "runs/eth-cfg-ext/phy-joint.kicad_pcb"
digest = hashlib.sha256(path.read_bytes()).hexdigest()
assert digest == "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0"
board = p.LoadBoard(str(path))
n = "LPDDR4_DQS0N_B"
s = "LPDDR4_DQS0P_B"
rail = "+1V1_LPDDR4"
positions = {
    "U1": {n: (46.10, 16.10), s: (46.10, 15.45)},
    "U2": {n: (27.60, 12.90), s: (27.60, 13.55)},
}
gates = {
    "U1": (45.40, 14.24),
    "U2": (30.60, 9.875),
}
xy = lambda obj: tuple(p.ToMM(c) for c in obj.GetPosition())
mm = lambda coord: tuple(p.ToMM(c) for c in coord)
uid = lambda obj: obj.m_Uuid.AsString()
layers = (p.F_Cu, p.In3_Cu)
vias = [t for t in board.GetTracks() if isinstance(t, p.PCB_VIA)]
for ref, pair in positions.items():
    for net, center in pair.items():
        assert any(t.GetNetname() == net and xy(t) == center for t in vias), (ref, net)
pads = {
    ref: {pad.GetNetname(): xy(pad) for pad in board.FindFootprintByReference(ref).Pads()
          if pad.GetNetname() in (n, s)}
    for ref in positions
}

def point_segment(pt, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx == dy == 0:
        return math.dist(pt, a)
    t = min(1., max(0., ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(pt, (a[0] + t * dx, a[1] + t * dy))

def signed_area(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

def segment_distance(a, b, c, d):
    if (signed_area(a,b,c) * signed_area(a,b,d) < 0
            and signed_area(c,d,a) * signed_area(c,d,b) < 0):
        return 0.
    return min(point_segment(a,c,d), point_segment(b,c,d),
               point_segment(c,a,b), point_segment(d,a,b))

def obstacles(layer):
    found = []
    for item in board.GetTracks():
        if isinstance(item, p.PCB_VIA):
            if item.GetNetname() in (n,s):
                continue
            center = xy(item)
            # Width is read separately from drill. A suppressed internal pad contributes drill only.
            radius = p.ToMM(item.GetWidth(layer)) / 2 if item.FlashLayer(layer) else 0
            found.append((item, center, center, radius, p.ToMM(item.GetDrillValue()) / 2))
        elif item.GetLayer() == layer and item.GetNetname() not in (n,s):
            # For these local layers all nearby route objects are straight segments.
            if isinstance(item, p.PCB_ARC):
                continue
            found.append((item, mm(item.GetStart()), mm(item.GetEnd()), p.ToMM(item.GetWidth()) / 2, 0))
    return found

all_obstacles = {layer: obstacles(layer) for layer in layers}
front_land = []
for ref in ("U1", "U2"):
    for pad in board.FindFootprintByReference(ref).Pads():
        if pad.GetNetname() in (n, s):
            continue
        if not pad.IsOnLayer(p.F_Cu):
            continue
        # Native BGA body pads are round. Attribute any unexpected shape explicitly.
        size = tuple(pad.GetSize())
        if size[0] == size[1] and pad.GetShape() == p.PAD_SHAPE_CIRCLE:
            front_land.append((pad, xy(pad), xy(pad), p.ToMM(size[0]) / 2, 0))
all_obstacles[p.F_Cu].extend(front_land)

def near_rectangle(obstacles_for_layer, xmin, ymin, xmax, ymax):
    return [obs for obs in obstacles_for_layer
            if min(obs[1][0], obs[2][0]) <= xmax and max(obs[1][0], obs[2][0]) >= xmin
            and min(obs[1][1], obs[2][1]) <= ymax and max(obs[1][1], obs[2][1]) >= ymin]

def hits(test, fixed):
    name, a, b, radius, clearance, hole_clearance = test
    for item, x, y, copper, drill in fixed:
        distance = segment_distance(a, b, x, y)
        copper_gap = distance - radius - copper if copper else math.inf
        drill_gap = distance - radius - drill if drill else math.inf
        if copper_gap < clearance - 1e-8 or drill_gap < hole_clearance - 1e-8:
            yield {"test": name, "net": item.GetNetname(), "uuid": uid(item),
                   "object_xy_mm": [x,y], "copper_gap_mm": round(copper_gap, 4) if copper else None,
                   "hole_gap_mm": round(drill_gap, 4) if drill else None,
                   "object_is_via": isinstance(item,p.PCB_VIA)}

def gate_positions(side, positive_first, spacing):
    x, y = gates[side]
    order = (s, n) if positive_first else (n, s)
    return dict(zip(order, ((x, y - spacing / 2), (x, y + spacing / 2))))

def local_context(side):
    x, y = positions[side][n]
    gx,gy = gates[side]
    return {
        layer: near_rectangle(all_obstacles[layer], min(x,gx)-2, min(y,gy)-2,
                              max(x,gx)+2, max(y,gy)+2) for layer in layers
    }

def component_blockers(side, net, center, gate, nearby):
    fo = list(hits(("barrel_front",center,center,.225,.20,.25), nearby[p.F_Cu]))
    fo += list(hits(("front_raccordo",pads[side][net],center,.05,.0762,.25), nearby[p.F_Cu]))
    io = list(hits(("barrel_in3",center,center,.225,.20,.25), nearby[p.In3_Cu]))
    io += list(hits(("in3_raccordo",center,gate,.1,.20,.25),nearby[p.In3_Cu]))
    return fo + io

def cost(side, a, b):
    shifts = [math.dist(positions[side][n], a), math.dist(positions[side][s], b)]
    return round(max(shifts), 6), round(sum(shifts), 6)

def serialise(side, a, b, hg, pair_gap, front_gap, gs, gate_side):
    return {
        "new_vias_mm": {n:a,s:b}, "max_shift_mm": cost(side,a,b)[0],
        "sum_shift_mm": cost(side,a,b)[1], "in3_pair_edge_gap_mm": round(pair_gap,4),
        "front_pair_edge_gap_mm": round(front_gap,4),
        "front_barrel_edge_gap_mm": round(math.dist(a,b)-.45,4),
        "gate_positions_mm": gs, "dqs_order_changed_at": gate_side,
        "rail_hits": [item for item in hg if item["net"] == rail],
        "all_hits": hg,
    }

def try_order(side, positive_first, spacing):
    gs = gate_positions(side, positive_first, spacing)
    nearby = local_context(side)
    def candidates(net):
        x,y = positions[side][net]
        for ix in range(-12,13):
            for iy in range(-36,37):
                a = round(x + ix*.025, 6), round(y + iy*.025, 6)
                hg = component_blockers(side, net, a, gs[net], nearby)
                yield a,hg
    # True edge gap of 0.20 between nominal 0.45 mm landing pads requires 0.65 mm c-c.
    # Preserving the fixed x column and reversing the vertical order therefore needs
    # at least (0.65 + 0.65)/2 = 0.65 mm motion of one or both centres.
    cand_n, cand_p = list(candidates(n)), list(candidates(s))
    counters = {"n_no_rail":sum(not any(h["net"] == rail for h in hs) for _,hs in cand_n),
                "p_no_rail":sum(not any(h["net"] == rail for h in hs) for _,hs in cand_p),
                "n_no_foreign":sum(not hs for _,hs in cand_n),
                "p_no_foreign":sum(not hs for _,hs in cand_p)}
    best = {}
    for a,ah in cand_n:
        if any(h["net"] == rail for h in ah):
            continue
        for b,bh in cand_p:
            if any(h["net"] == rail for h in bh):
                continue
            if (a[1] <= b[1]) == positive_first or math.dist(a,b) < .65 - 1e-8:
                continue
            pair = segment_distance(a,gs[n],b,gs[s]) - .2
            fr = segment_distance(pads[side][n],a,pads[side][s],b) - .1
            same_rank = (len(ah)+len(bh), *cost(side,a,b))
            choices = {
                "least_motion_rail_and_via_spacing": (*cost(side,a,b), len(ah)+len(bh), -pair),
                "largest_in3_gap_preserving_rail": (-round(pair, 6), len(ah)+len(bh), *cost(side,a,b)),
            }
            if pair >= .2 - 1e-8:
                choices["least_motion_preserving_rail_and_in3_gap"] = (*cost(side,a,b), len(ah)+len(bh))
                choices["least_blocked_preserving_rail_and_in3_gap"] = same_rank
                if fr >= .0762 - 1e-8:
                    choices["least_blocked_with_both_pair_gaps"] = same_rank
                    if not (ah or bh):
                        choices["all_criteria"] = cost(side,a,b)
            for name,key in choices.items():
                if name not in best or key < best[name][0]:
                    best[name] = (key, serialise(side,a,b,ah+bh,pair,fr,gs,side))
    mid = sum(positions[side][net][1] for net in (n,s))/2
    x = positions[side][n][0]
    opposite = (x,round(mid-.325, 6)), (x,round(mid+.325, 6))
    p0,n0 = opposite if positive_first else opposite[::-1]
    theoretical_hits = component_blockers(side,n,n0,gs[n],nearby) + component_blockers(side,s,p0,gs[s],nearby)
    other = "U1" if side == "U2" else "U2"
    other_gates = gate_positions(other, positive_first, spacing)
    other_nearby = local_context(other)[p.In3_Cu]
    fixed_hits = {
        net: list(hits(("in3_raccordo_fixed", positions[other][net], other_gates[net],
                         .1, .2, .25), other_nearby))
        for net in (n, s)
    }
    return {
        "unchanged_end": {
            "package": other,
            "gate_positions_mm": other_gates,
            "in3_pair_edge_gap_mm": round(segment_distance(
                positions[other][n], other_gates[n], positions[other][s], other_gates[s]) - .2, 4),
            "hits": fixed_hits,
        },
        "candidates_per_net":len(cand_n),"filter_counts":counters,
        "theoretical_same_column":serialise(side,n0,p0,theoretical_hits,
            segment_distance(n0,gs[n],p0,gs[s])-.2,
            segment_distance(pads[side][n],n0,pads[side][s],p0)-.1,gs,side),
        "grid_results":{key:value[1] for key,value in best.items()},
    }

if __name__ == "__main__":
    result = {
        "board_sha256":digest,"pads":pads,"original_vias":positions,"gate_centers":gates,
        "geometry_only_lower_bounds_mm": {
            "same_column_max_shift": .65, "same_column_sum_shift": 1.3,
            "max_shift_infimum_unrestricted_x": round(math.hypot(.65, .65) / 2, 6),
            "max_shift_with_0p3_each_x": round(math.hypot(.6, .9) / 2, 6),
        },
        "options": {
            name: {str(spacing): try_order(side, order, spacing) for spacing in (.4, .8)}
            for name, side, order in (("A_reverse_U2_keep_U1_order", "U2", True),
                                       ("B_reverse_U1_keep_U2_order", "U1", False))
        },
    }
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    print(json.dumps(result, indent=2))
