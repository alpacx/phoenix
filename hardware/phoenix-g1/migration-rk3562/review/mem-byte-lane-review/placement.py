"""Measure rigid placement alternatives without creating or changing a PCB."""
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

import pcbnew as p

review = Path(__file__).resolve().parent
board_path = review.parent.parent / "experiments/phy-power-parallel/runs/eth-cfg-ext/phy-joint.kicad_pcb"
digest = hashlib.sha256(board_path.read_bytes()).hexdigest()
assert digest == "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0"
board = p.LoadBoard(str(board_path))
u2 = board.FindFootprintByReference("U2")
u1 = board.FindFootprintByReference("U1")
flash = board.FindFootprintByReference("U8001")
xy = lambda obj: tuple(p.ToMM(c) for c in obj.GetPosition())
uid = lambda obj: obj.m_Uuid.AsString()

def courtyard(fp):
    layer = "B.Courtyard" if fp.IsFlipped() else "F.Courtyard"
    drawing = [d for d in fp.GraphicalItems() if d.GetLayerName() == layer]
    if drawing:
        points = [tuple(p.ToMM(c) for c in q) for d in drawing for q in (d.GetStart(), d.GetEnd())]
        return tuple(op(pt[i] for pt in points) for op in (min, max) for i in (0, 1))
    box = fp.GetBoundingBox(False, False)
    return tuple(map(p.ToMM, (box.GetX(), box.GetY(), box.GetRight(), box.GetBottom())))

def clearance(a, b):
    dx = max(a[0] - b[2], b[0] - a[2])
    dy = max(a[1] - b[3], b[1] - a[3])
    return math.hypot(max(0, dx), max(0, dy)) if max(dx, dy) >= 0 else max(dx, dy)

def overlap(a, b):
    return math.prod(max(0, min(a[i + 2], b[i + 2]) - max(a[i], b[i])) for i in (0, 1))

front = {fp.GetReference(): courtyard(fp) for fp in board.GetFootprints()
         if fp.GetReference() != "U2" and not fp.IsFlipped()}
bounds = courtyard(u2)
flash_bounds = courtyard(flash)
origin = xy(u2)
relative_bounds = [(bounds[0] - origin[0], bounds[1] - origin[1]),
                   (bounds[0] - origin[0], bounds[3] - origin[1]),
                   (bounds[2] - origin[0], bounds[1] - origin[1]),
                   (bounds[2] - origin[0], bounds[3] - origin[1])]
pads = list(u2.Pads())
lane_nets = {f"LPDDR4_DQ{i}_B" for i in range(8)} | {
    "LPDDR4_DM0_B", "LPDDR4_DQS0N_B", "LPDDR4_DQS0P_B"}
signal_pattern = re.compile(r"LPDDR4_(DQ\d+|DM\d+|DQS\d+[NP]|CLK[NP]|A\d+|CS0N|CKE0)_([AB])")
u1_signals = {pad.GetNetname(): xy(pad) for pad in u1.Pads() if signal_pattern.fullmatch(pad.GetNetname())}
u1_lane = {net: pos for net, pos in u1_signals.items() if net in lane_nets}
memory_signals = {pad.GetNetname(): pad for pad in pads if pad.GetNetname() in u1_signals}
lane = {pad.GetNetname(): pad for pad in pads if pad.GetNetname() in lane_nets}
rail = [pad for pad in pads if pad.GetNetname() == "+1V1_LPDDR4"]
back_caps = {fp.GetReference(): courtyard(fp) for fp in board.GetFootprints()
             if fp.GetReference().startswith("C16") and any(
                 pad.GetNetname() == "+1V1_LPDDR4" for pad in fp.Pads())}
vias = [item for item in board.GetTracks() if isinstance(item, p.PCB_VIA)]
rail_vias = [v for v in vias if v.GetNetname() == "+1V1_LPDDR4"]
board.BuildConnectivity()
connectivity = board.GetConnectivity()
source = board.FindFootprintByReference("L403").FindPadByNumber("2")
source_group = {uid(item) for item in connectivity.GetConnectedItems(source)}
rail_present = {pad.GetNumber() for pad in rail if uid(pad) in source_group}
assert source.GetNetname() == "+1V1_LPDDR4"
board_tracks = [item for item in board.GetTracks()
                if not isinstance(item, p.PCB_VIA) and item.GetLayer() == p.F_Cu]
rail_front = [item for item in board_tracks if item.GetNetname() == "+1V1_LPDDR4"
              and uid(item) in source_group]
all_vias = [v for v in vias if 18 <= xy(v)[0] <= 40 and xy(v)[1] <= 24]

def transform(relative, center, degrees):
    x, y = relative
    dx, dy = {0: (x, y), 90: (y, -x), 180: (-x, -y), 270: (-y, x)}[degrees]
    return round(center[0] + dx, 6), round(center[1] + dy, 6)

def moved_pad(pad, center, angle):
    return transform(tuple(a - b for a, b in zip(xy(pad), origin)), center, angle)

def placed(center, angle):
    corners = [transform(pt, center, angle) for pt in relative_bounds]
    return tuple(op(pt[i] for pt in corners) for op in (min, max) for i in (0, 1))

def screen(center, angle):
    rect = placed(center, angle)
    front_dist = sorted((round(clearance(rect, box), 6), ref) for ref, box in front.items())
    runs = {net: (moved_pad(pad, center, angle), u1_lane[net]) for net, pad in lane.items()}
    distance = {net: round(math.dist(*ends), 3) for net, ends in runs.items()}
    shift = math.sqrt(sum((a-b)**2 for a,b in zip(center, origin)))
    edge = round(min(rect[0], rect[1], 90 - rect[2], 40 - rect[3]), 6)
    return {"center_mm": center, "angle_deg": angle, "courtyard_mm": rect,
            "edge_mm": edge, "nearest_front": front_dist[:5],
            "shift_mm": round(shift, 3),
            "projected_flash_overlap_mm2": round(overlap(rect, flash_bounds), 3),
            "lane_distance_mm": distance, "lane_average_mm": round(sum(distance.values()) / 11, 3),
            "minmax_distance_mm": [min(distance.values()), max(distance.values())]}

def details(row):
    center, angle = row["center_mm"], row["angle_deg"]
    rect = row["courtyard_mm"]
    row["caps_projected_below"] = sorted(ref for ref, box in back_caps.items() if overlap(rect, box))
    families = {}
    for net, pad in sorted(memory_signals.items()):
        signal, channel = signal_pattern.fullmatch(net).groups()
        if signal.startswith("DQ") and not signal.startswith("DQS"):
            family = "byte-" + str(int(signal[2:]) // 8)
        elif signal.startswith(("DQS", "DM")):
            family = "byte-" + signal[-2 if signal.startswith("DQS") else -1]
        else:
            family = "CK/CA"
        families.setdefault(f"{family}-{channel}", []).append(
            math.dist(moved_pad(pad, center, angle), u1_signals[net]))
    row["signal_chord_summary_mm"] = {
        group: {"count": len(values), "average": round(sum(values) / len(values), 3),
                "maximum": round(max(values), 3)}
        for group, values in sorted(families.items())
    }
    rail_ends = {}
    for pad in sorted(rail, key=lambda item: item.GetNumber()):
        pos = moved_pad(pad, center, angle)
        nearest = min(rail_vias, key=lambda via: math.dist(pos, xy(via)))
        point = p.VECTOR2I(*(round(p.FromMM(x)) for x in pos))
        retained_copper = any(item.GetEffectiveShape(p.F_Cu).Collide(
            point, min(tuple(pad.GetSize())) // 2) for item in rail_front)
        rail_ends[pad.GetNumber()] = {
            "source_connected_on_checkpoint": pad.GetNumber() in rail_present,
            "projected_contact_with_source_front_track": retained_copper,
            "xy_mm": pos, "offset_from_existing_pad_mm": round(math.dist(pos, xy(pad)), 3),
            "nearest_rail_via_mm": xy(nearest),
            "nearest_rail_via_distance_mm": round(math.dist(pos, xy(nearest)), 3),
        }
    row["rail_pads"] = rail_ends
    row["source_connected_rail_pads"] = len(rail_present)
    row["source_connected_pads_moved_off_existing_front_rail_track"] = sorted(
        name for name, pad in rail_ends.items() if pad["source_connected_on_checkpoint"]
        and not pad["projected_contact_with_source_front_track"])
    row["lane_pads"] = {net: {"pad": pad.GetNumber(), "xy_mm": moved_pad(pad, center, angle)}
                        for net, pad in sorted(lane.items())}
    conflicts = []
    for pad in pads:
        pos = moved_pad(pad, center, angle)
        for via in all_vias:
            if via.GetNetname() == pad.GetNetname():
                continue
            distance = math.dist(pos, xy(via))
            # Centre-only sensitivity: solid pad intersects projected drill envelope
            # if the centre distance is below 0.125 (pad radius) + 0.100 (drill radius).
            if distance < 0.225:
                conflicts.append({"pad": pad.GetNumber(), "net": pad.GetNetname(),
                                  "pad_xy_mm": pos, "via_net": via.GetNetname(),
                                  "via_xy_mm": xy(via), "via_uuid": uid(via),
                                  "distance_mm": round(distance, 3)})
    row["foreign_via_projection_proxy"] = sorted(conflicts, key=lambda h: h["distance_mm"])
    row["foreign_via_projection_net_counts"] = dict(sorted(Counter(
        hit["via_net"] for hit in conflicts).items()))
    return row

def rank(row):
    return (row["lane_average_mm"], row["projected_flash_overlap_mm2"], row["shift_mm"])

rows = {}
for angle in (0, 90, 180, 270):
    trial = [screen((x / 4, y / 4), angle) for x in range(96, 137) for y in range(20, 57)]
    feasible = [row for row in trial if row["edge_mm"] >= .2 and row["nearest_front"][0][0] >= .2]
    best = min(feasible, key=rank) if feasible else None
    least_flash = min(feasible, key=lambda row: (row["projected_flash_overlap_mm2"], *rank(row))) if feasible else None
    best_clearance = max(trial, key=lambda row: min(row["edge_mm"], row["nearest_front"][0][0]))
    rows[angle] = {"screened": len(trial), "feasible_bbox": len(feasible),
                   "best_static_clearance": best_clearance,
                   "best_pad_distance": details(best) if best else None,
                   "least_flash_projection": details(least_flash) if least_flash else None}
result = {"board_sha256": digest, "u1_courtyard_mm": front["U1"],
          "emmc_back_courtyard_mm": flash_bounds, "baseline": details(screen(origin, 0)),
          "alternatives": rows}
assert hashlib.sha256(board_path.read_bytes()).hexdigest() == digest
print(json.dumps(result, indent=2))
