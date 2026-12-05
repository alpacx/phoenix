#!/usr/bin/env python3
"""Generate conditional rail-decay curves, crossings and example shunt bounds."""
import csv
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import sys


@dataclass(frozen=True)
class Decay:
    start: float
    capacitance_uf: float
    load_us: float
    reverse_ua: float = 0

    def voltage(self, time_ms):
        if not self.load_us:
            return self.start + self.reverse_ua * time_ms / (1000 * self.capacitance_uf)
        floor = self.reverse_ua / self.load_us
        return floor + (self.start - floor) * math.exp(
            -time_ms * self.load_us / (1000 * self.capacitance_uf))

    def crossing(self, threshold):
        if threshold >= self.start:
            return 0
        if not self.load_us or threshold <= self.reverse_ua / self.load_us:
            return math.inf
        floor = self.reverse_ua / self.load_us
        return 1000 * self.capacitance_uf / self.load_us * math.log(
            (self.start - floor) / (threshold - floor))

    def shunt_bound(self, threshold, budget_ms):
        if self.crossing(threshold) <= budget_ms:
            return None
        # Find the required extra conductance, including any modeled reverse current.
        low, high = 0, 1000
        def time(extra):
            return Decay(self.start, self.capacitance_uf, self.load_us + extra,
                         self.reverse_ua).crossing(threshold)
        while time(high) > budget_ms:
            high *= 2
        for _ in range(60):
            mid = (low + high) / 2
            if time(mid) <= budget_ms:
                high = mid
            else:
                low = mid
        return 1e6 / high


def microfarads(value):
    match = re.match(r"(\d+(?:\.\d+)?)\s*([un])", value)
    assert match, value
    return float(match[1]) * {"u": 1, "n": .001}[match[2]]


def generate(topology, destination):
    nominal = {
        net: round(sum(microfarads(cap["value"]) for cap in rail["caps"].values()
                       if cap["return_to_TP1"]), 6)
        for net, rail in topology["rails"].items()
    }
    # The installed 0-ohm links are an explicit assembly assumption.
    io_links_uf = sum([4.7, .1, .1, .1, 1, .1, .1, 4.7])
    io = nominal["+3V3_IO"] + io_links_uf
    cases = {
        "carico_minimo": {
            "+5V_MAIN": Decay(5, nominal["+5V_MAIN"], 100),
            "+3V3_SYS": Decay(3.3, nominal["+3V3_SYS"], 1e6 / 280000),
            "+3V3_IO": Decay(3.3, io, 1e6 / 1100000),
        },
        "carico_massimo": {
            "+5V_MAIN": Decay(5, .35 * nominal["+5V_MAIN"], 10000),
            "+3V3_SYS": Decay(3.3, .35 * nominal["+3V3_SYS"], 5000),
            "+3V3_IO": Decay(3.3, .35 * nominal["+3V3_IO"], 5000),
        },
        "backfeed_persistente": {
            "+5V_MAIN": Decay(5, nominal["+5V_MAIN"], 100, 100),
            "+3V3_SYS": Decay(3.3, nominal["+3V3_SYS"], 1e6 / 280000, 5),
            "+3V3_IO": Decay(3.3, io, 1e6 / 1100000, 2),
        },
        "5v_senza_carico_garantito": {
            "+5V_MAIN": Decay(5, nominal["+5V_MAIN"], 0),
        },
    }
    for rails in cases.values():
        for decay in rails.values():
            assert decay.voltage(0) == decay.start
            crossing = decay.crossing(.5)
            if math.isfinite(crossing):
                assert math.isclose(decay.voltage(crossing), .5, abs_tol=1e-12)
            shunt = decay.shunt_bound(.5, 100)
            if shunt is not None:
                with_shunt = Decay(decay.start, decay.capacitance_uf,
                                   decay.load_us + 1e6 / shunt, decay.reverse_ua)
                assert math.isclose(with_shunt.crossing(.5), 100)

    times = sorted({0, 0.1, 0.2, 0.5, 1, 2, 5, *range(10, 201, 5),
                    *(10 ** (n / 20) for n in range(0, 121))})
    with (destination / "curves.csv").open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["case", "rail", "time_ms", "voltage_v"])
        for case, rails in cases.items():
            for rail, decay in rails.items():
                writer.writerows((case, rail, f"{time:.6f}", f"{decay.voltage(time):.8f}")
                                 for time in times)

    def rounded(number):
        return round(number, 6) if math.isfinite(number) else None

    summary = {
        "nominal_direct_uf": nominal, "optional_io_linked_uf": round(io_links_uf, 6),
        "example_budget_ms": 100,
        "scenarios": {
            case: {
                rail: {
                    **vars(decay),
                    "crossing_ms": {str(v): rounded(decay.crossing(v))
                                    for v in (3.0, 1.54, 1.0, .5, .3, .1) if v < decay.start},
                    "extra_shunt_max_ohm_at_100_ms": {
                        str(v): decay.shunt_bound(v, 100) for v in (1.0, .5, .3, .1)
                    },
                } for rail, decay in rails.items()
            } for case, rails in cases.items()
        },
    }
    (destination / "model.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    path = Path(__file__).resolve().parent
    generate(json.loads((path / "topology.json").read_text()), Path(sys.argv[1]))
