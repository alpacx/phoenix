"""Read-only KiCad geometry and SDIO timing envelopes. See README for inputs."""
import argparse
from collections import Counter
import hashlib
import json
import re
from itertools import combinations
from math import ceil, dist, sqrt
from pathlib import Path

import pcbnew as k

SHA = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
REF = {"F.Cu": "In1.Cu", "B.Cu": "In4.Cu", "In2.Cu": "In1.Cu", "In3.Cu": "In4.Cu"}
ENDPOINTS = {
    "CLK": ("U1.U25", "U25.17", (48.5, 21.5), (61.5, 25.6875)),
    "D1": ("U1.V25", "U25.19", (48.5, 22.0), (59.7, 25.6875)),
    "D2": ("U1.T25", "U25.14", (48.5, 21.0), (64.2, 25.6875)),
    "D1_stub": ("U1.V25", "R2011.1", (48.5, 22.0), (45.89, 21.42)),
}
# AP6256 pp. 21–25: MHz, minimum launch spacing, card setup/hold,
# card output latest/earliest. SDR104 output handled as a tuned data window.
MODES = {
    "Default": (25, 40, 5, 5, 14, 0),
    "High Speed": (50, 20, 6, 2, 14, 2.5),
    "SDR50": (100, 10, 3, 0.8, 7.5, 1.5),
    "DDR50": (50, 9, 3, 0.8, 7.5, 1.5),
    "SDR104": (208, 1000 / 208, 1.4, 0.8, 0, 0),
}
Z_MM = {"F.Cu": 0, "In2.Cu": 0.7074, "In3.Cu": 0.8314, "B.Cu": 1.6}
ER = {"F.Cu": (2.55, 4.1), "B.Cu": (2.55, 4.1),
      "In2.Cu": (4.16, 4.6), "In3.Cu": (4.16, 4.6)}
SLOW = {layer: sqrt(er[1]) / 299.792458 for layer, er in ER.items()}
GUARD = 0.25
HOST_CO = (1, 3)
HOST_SU = HOST_H = 1


def vector(point):
    return k.VECTOR2I(*(round(n * 1e6) for n in point))


def xy(point):
    return (point.x / 1e6, point.y / 1e6)


def mix(a, b, ratio):
    return tuple(x + ratio * (y - x) for x, y in zip(a, b))


def paths(layer, branch_site, detour):
    result = {}
    for net, (_, _, a, b) in list(ENDPOINTS.items())[:3]:
        near = mix(a, b, 0.13)
        far = mix(a, b, 0.85)
        if layer == "F.Cu":
            near = far
        chain = [("F.Cu", a, near)]
        if layer in ("In2.Cu", "In3.Cu"):
            mid = mix(near, far, 0.5)
            bend = (mid[0], mid[1] + detour)
            chain += [(layer, near, bend), (layer, bend, far)]
        chain.append(("B.Cu", near if layer == "B.Cu" else far, b))
        result[net] = chain
    res = ENDPOINTS["D1_stub"][3]
    start = result["D1"][0][2]
    if branch_site == "radio":
        start = result["D1"][-1][1]
    result["D1_stub"] = [("B.Cu", start, res)]
    return result


def signatures(entries):
    return Counter(
        (e["type"], e["severity"], tuple(sorted(
            (i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in e["items"]
        ))) for e in entries
    )


def baseline(board, manifest, native, saved):
    board.BuildConnectivity()
    connected = {}

    def pad(key):
        ref, pin = key.split(".")
        return board.FindFootprintByReference(ref).FindPadByNumber(pin)

    def has_link(a, b):
        if a not in connected:
            connected[a] = {i.m_Uuid.AsString()
                            for i in board.GetConnectivity().GetConnectedItems(pad(a))}
        return pad(b).m_Uuid.AsString() in connected[a]

    for name, (a, b, start, end) in ENDPOINTS.items():
        assert xy(pad(a).GetPosition()) == start and xy(pad(b).GetPosition()) == end
        assert pad(a).GetNetname() == pad(b).GetNetname() == "WIFI_" + name.split("_")[0]
        assert not has_link(a, b), name
    assert not has_link("U25.19", "R2011.1")
    d2 = [t for t in board.GetTracks() if t.GetNetname() == "WIFI_D2"]
    assert len(d2) == 2 and all(t.GetLayer() == k.B_Cu for t in d2)
    assert xy(d2[0].GetStart()) == xy(d2[1].GetEnd()) or xy(d2[1].GetStart()) == xy(d2[0].GetEnd())
    assert any(xy(t.GetStart()) == ENDPOINTS["D2"][3] for t in d2)
    for key, net in {"U25.22": "+3V3_IO", "U25.29": "GND", "R2011.2": "+3V3_IO"}.items():
        assert pad(key).GetNetname() == net
    pairs = manifest["verified_pairs"]
    for a, b in pairs:
        assert has_link(a, b), (a, b)
    assert signatures(native["violations"]) == signatures(saved["violations"])
    def counts(report):
        return Counter(re.search(r"\[([^\]]+)\]", e["items"][0]["description"])[1]
                       for e in report["unconnected_items"])
    assert counts(native) == counts(saved)
    return {"sha256": SHA, "KiCad": k.Version(), "verified_pairs": len(pairs),
            "drc_signatures": len(native["violations"]), "open_joins": len(native["unconnected_items"]),
            "open_nets": len(counts(native)), "scope_open_joins": list(ENDPOINTS), "closed_joins": 0,
            "D2_back_mm": sum(t.GetLength() / 1e6 for t in d2)}


class Geometry:
    def __init__(self, board):
        self.layers = {name: board.GetLayerID(name) for name in set(REF) | set(REF.values())}
        items = list(board.GetTracks()) + [p for f in board.GetFootprints() for p in f.Pads()]
        self.objects = {}
        for name, layer in self.layers.items():
            self.objects[name] = [(it, it.GetEffectiveShape(layer)) for it in items
                                  if it.IsOnLayer(layer)]
        self.ground = {
            name: [z.GetFilledPolysList(layer) for z in board.Zones() if z.GetNetname() == "GND"
                   and z.HasFilledPolysForLayer(layer)]
            for name, layer in self.layers.items() if name in REF.values()
        }

    def blockers(self, layer, shape, net):
        found = {}
        for it, effective_shape in self.objects[layer]:
            if it.GetNetname() == net or not effective_shape.Collide(shape, 200000):
                continue
            found[it.m_Uuid.AsString()] = it.GetNetname()
        return found

    def segment(self, net, layer, a, b):
        assert all(45 <= x <= 65 and 20 <= y <= 27 for x, y in (a, b))
        length = dist(a, b)
        count = ceil(length / 0.05)
        covered = sum(any(poly.Contains(vector(mix(a, b, i / count)))
                          for poly in self.ground[REF[layer]]) for i in range(count + 1))
        shape = k.SHAPE_SEGMENT(vector(a), vector(b), 200000)
        return {"layer": layer, "from": a, "to": b, "mm": length,
                "reference_samples_covered_total": [covered, count + 1],
                "blockers": self.blockers(layer, shape, net)}

    def route(self, name, chain, branch_via=None):
        net = "WIFI_" + name.split("_")[0]
        segments = [self.segment(net, *leg) for leg in chain]
        changes = [(point, old, new)
                   for (old, _, point), (new, _, _) in zip(chain, chain[1:]) if old != new]
        electrical_changes = changes.copy()
        if branch_via:
            electrical_changes.append(branch_via)
        vias = []
        for point, old, new in changes:
            shape = k.SHAPE_SEGMENT(vector(point), vector(point), 450000)
            vias.append({"at": point, "from_layer": old, "to_layer": new,
                         "blockers": {layer: self.blockers(layer, shape, net) for layer in REF}})
        lo = sum(s["mm"] * sqrt(ER[s["layer"]][0]) / 299.792458 for s in segments)
        hi = sum(s["mm"] * SLOW[s["layer"]] for s in segments)
        dz = sum(abs(Z_MM[a] - Z_MM[b]) for _, a, b in electrical_changes)
        return {"segments": segments, "PTH": vias, "shared_PTH": branch_via,
                "delay_ns": [lo + dz * sqrt(4.1) / 299.792458,
                             hi + dz * sqrt(4.6) / 299.792458]}


def mutual_conflicts(routes):
    objects = {}
    for name, route in routes.items():
        objects[name] = [
            (s["layer"], k.SHAPE_SEGMENT(vector(s["from"]), vector(s["to"]), 200000))
            for s in route["segments"]
        ]
        for via in route["PTH"]:
            point = vector(via["at"])
            barrel = k.SHAPE_SEGMENT(point, point, 450000)
            objects[name].extend((layer, barrel) for layer in REF)
    return {
        f"{a}/{b}": sorted({layer for layer, shape in objects[a] for other, test in objects[b]
                            if layer == other and shape.Collide(test, 200000)})
        for a, b in combinations(routes, 2) if a.split("_")[0] != b.split("_")[0]
    }


def timing(mode, clock, data, tuned_phase=None, host_co=HOST_CO):
    freq, ui, card_su, card_h, late, early = MODES[mode]
    c0, c1 = clock
    d0, d1 = data
    skew_lo, skew_hi = d0 - c1, d1 - c0
    sum_lo, sum_hi = d0 + c0, d1 + c1
    write = [ui - card_su - host_co[1] - GUARD - skew_hi,
             host_co[0] - card_h - GUARD + skew_lo]
    # Phase relative to launch; for SDR104 relative to the tuned card-output opening.
    if mode == "SDR104":
        opening, closing = 1.55, 0.60 * ui - 0.35
        phase = tuned_phase
    else:
        opening, closing = late, ui + early
        phase = ui - 2 if mode in ("Default", "High Speed") else ui
    read_open, read_close = opening + sum_hi, closing + sum_lo
    read = [phase - read_open - HOST_SU - GUARD,
            read_close - phase - HOST_H - GUARD]
    shorter = min(write[1], read[1])
    longer = min(write[0], read[0])
    skew_min = max(card_h + GUARD - host_co[0],
                   phase + HOST_H + GUARD - closing - 2 * c0)
    skew_max = min(ui - card_su - host_co[1] - GUARD,
                   phase - opening - HOST_SU - GUARD - 2 * c1)
    # Delay adjustment bounds for fixed clock and phase. A positive lower bound
    # requires adding length. A negative upper bound requires shortening.
    return {"MHz": freq, "V": 3.3 if mode in ("Default", "High Speed") else 1.8,
            "data_minus_clk_ns": [skew_lo, skew_hi], "clk_plus_data_ns": [sum_lo, sum_hi],
            "setup_hold_read_ns": read, "setup_hold_write_ns": write,
            "sample_phase_ns": phase,
            "host_phase_window_ns": [read_open + HOST_SU + GUARD, read_close - HOST_H - GUARD],
            "max_host_setup_plus_hold_plus_2guard_ns": read_close - read_open,
            "max_host_tCO_ns": ui - card_su - GUARD - skew_hi,
            "min_host_tCO_ns": card_h + GUARD - skew_lo,
            "same_layer_equivalent_skew_interval_ns": [skew_min, skew_max],
            "same_layer_equivalent_D_minus_CLK_mm": {
                layer: [skew_min / delay_per_mm, skew_max / delay_per_mm]
                for layer, delay_per_mm in SLOW.items()
            },
            "data_delay_adjustment_ns": [-shorter, longer],
            "data_length_adjustment_by_layer_mm": {
                layer: [-shorter / delay_per_mm, longer / delay_per_mm]
                for layer, delay_per_mm in SLOW.items()
            }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("board", "manifest", "native_drc", "saved_drc"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    digest = lambda: hashlib.sha256(args.board.read_bytes()).hexdigest()
    manifest = json.loads(args.manifest.read_text())
    assert digest() == manifest["sha256"] == SHA
    board = k.LoadBoard(str(args.board))
    verified = baseline(board, manifest, json.loads(args.native_drc.read_text()),
                        json.loads(args.saved_drc.read_text()))
    geometry = Geometry(board)
    hypotheses = {}
    for layer, site, detour in [("F.Cu", "radio", 0), ("B.Cu", "host", 0),
                                ("In2.Cu", "host", -1.5), ("In3.Cu", "radio", 1.5)]:
        chain = paths(layer, site, detour)
        main_d1 = chain["D1"]
        # The PTH at the In2 launch also taps B.Cu for the host-side pull-up.
        tap = (main_d1[0][2], layer, "B.Cu") if layer == "In2.Cu" else None
        routes = {name: geometry.route(name, legs, tap if name == "D1_stub" else None)
                  for name, legs in chain.items()}
        stub = routes["D1_stub"]["delay_ns"]
        routes["D1_stub"]["round_trip_ns"] = [2 * t for t in stub]
        routes["D1_stub"]["line_capacitance_pF_at_45_to_65_ohm"] = [
            1000 * stub[0] / 65, 1000 * stub[1] / 45]
        clock = routes["CLK"]["delay_ns"]
        data = {name: routes[name]["delay_ns"] for name in ("D1", "D2")}
        def calculate(mode, phase=None):
            return {name: timing(mode, clock, delay, phase) for name, delay in data.items()}
        windows = [v["host_phase_window_ns"] for v in calculate("SDR104", 0).values()]
        tuned_phase = (max(window[0] for window in windows) +
                       min(window[1] for window in windows)) / 2
        results = {mode: calculate(mode, tuned_phase) for mode in MODES}
        hs = {name: timing("High Speed", clock, delay, host_co=(2.5, 4.5))
              for name, delay in data.items()}
        uhs = {name: timing("SDR50", clock, delay, host_co=(1.2, 3))
               for name, delay in data.items()}
        hypotheses[layer] = {
            "D1_branch": site, "routes": routes, "timing": results,
            "hypothetical_mutual_clearance_conflicts_by_layer": mutual_conflicts(routes),
            "High_Speed_with_host_tCO_2p5_to_4p5_ns": hs,
            "SDR50_with_host_tCO_1p2_to_3_ns": uhs,
        }
    assert digest() == SHA
    print(json.dumps({"checkpoint": verified, "ns_per_mm_worst": SLOW,
                      "host_assumptions_ns": {"tCO": HOST_CO, "setup": HOST_SU,
                                              "hold": HOST_H, "guard_per_edge": GUARD},
                      "hypotheses": hypotheses}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
