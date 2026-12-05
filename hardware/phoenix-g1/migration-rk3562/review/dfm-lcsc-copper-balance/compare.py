"""Summarize copper balance and compare repeated measurements and native DRC."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re


PARENT = "f95e00b8de3b48ce6268ef79607daae1b3f0eb28"


def read(path):
    return json.loads(path.read_text())


def difference(reference, candidate):
    assert reference["inputs_sha256"] == candidate["inputs_sha256"]
    assert reference["bga"] == candidate["bga"]
    layer_deltas = {layer: candidate["totals_mm2"][layer] - baseline
                    for layer, baseline in reference["totals_mm2"].items()}
    largest_window_delta = 0.0
    limits = {}
    for phase, base in reference["phases"].items():
        other = candidate["phases"][phase]
        assert len(base["windows"]) == len(other["windows"])
        for left, right in zip(base["windows"], other["windows"]):
            assert left["xyxy_mm"] == right["xyxy_mm"]
            for layer, area in left["copper_mm2"].items():
                largest_window_delta = max(largest_window_delta, abs(right["copper_mm2"][layer] - area))
        limits[phase] = {}
        for pair, peaks in base["limits"].items():
            limits[phase][pair] = {}
            for kind, peak in peaks.items():
                if peak is None:
                    assert other["limits"][pair][kind] is None
                    continue
                new = other["limits"][pair][kind]
                limits[phase][pair][kind] = {
                    "xyxy_mm": new["xyxy_mm"],
                    "same_window": peak["xyxy_mm"] == new["xyxy_mm"],
                    "delta_pp_signed": new["delta_pp_signed"],
                    "change_pp": new["delta_pp_signed"] - peak["delta_pp_signed"],
                }
    return {"layer_deltas_mm2": layer_deltas, "largest_window_delta_mm2": largest_window_delta,
            "limits": limits}


def drc_compare(baseline, candidate):
    def signatures(rows):
        return Counter(
            (row["type"], row["severity"],
             tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"]) for i in row["items"])))
            for row in rows
        )

    def open_counts(report):
        counts = Counter()
        for row in report["unconnected_items"]:
            nets = {re.search(r"\[(.*)\]", item["description"])[1] for item in row["items"]}
            assert len(nets) == 1
            counts.update(nets)
        return counts

    before, after = open_counts(baseline), open_counts(candidate)
    expected, actual = signatures(baseline["violations"]), signatures(candidate["violations"])
    return {
        "violations_by_type": dict(sorted(Counter(r["type"] for r in candidate["violations"]).items())),
        "added_violation_signatures": sum((actual - expected).values()),
        "missing_violation_signatures": sum((expected - actual).values()),
        "open_joins": sum(after.values()),
        "open_nets": len(after),
        "same_open_counts_per_net": before == after,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("saved", "refill", "coarse", "reference_drc", "private_drc",
                 "saved_pairs", "refilled_pairs"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    saved, refill, coarse, reference_drc, private_drc = (
        read(getattr(args, name)) for name in ("saved", "refill", "coarse", "reference_drc", "private_drc")
    )
    assert saved["curve_nm"] == refill["curve_nm"] == 100
    assert coarse["curve_nm"] == 400
    assert not saved["refill"] and refill["refill"] and not coarse["refill"]
    connectivity = {"saved": read(args.saved_pairs), "refilled": read(args.refilled_pairs)}
    assert connectivity["saved"] == {"refill": False, "verified_layout_pairs": 917}
    assert connectivity["refilled"] == {"refill": True, "verified_layout_pairs": 917}

    pair_summary = {}
    for pair in saved["phases"]["(0, 0)"]["limits"]:
        first, second = pair.split(" / ")
        global_delta = saved["totals_mm2"][first] - saved["totals_mm2"][second]
        maxima = {}
        for kind in ("full", "clipped"):
            candidates = [(phase, row["limits"][pair][kind])
                          for phase, row in saved["phases"].items() if row["limits"][pair][kind]]
            phase, peak = max(candidates, key=lambda item: abs(item[1]["delta_pp_signed"]))
            delta = abs(peak["delta_pp_signed"])
            maxima[kind] = {"phase": phase, "xyxy_mm": peak["xyxy_mm"],
                            "observed_maximum_pp": delta,
                            "threshold_rounded_up_to_0.01_pp": math.ceil(delta * 100) / 100}
        pair_summary[pair] = {
            "local_peaks": maxima,
            "board_delta_mm2_signed": global_delta,
            "board_delta_pp_signed": global_delta / 36,
            "ideal_external_differential_copper_mm2_for_panel_area_parity": abs(global_delta),
            "external_copper_to_add_to": second if global_delta > 0 else first,
        }
    max_partition_error = max(abs(value)
                              for run in (saved, refill, coarse)
                              for phase in run["phases"].values()
                              for value in phase["partition_error_mm2"].values())
    output = {"git_parent": PARENT, "maximum_partition_error_mm2": max_partition_error,
              "pairs": pair_summary, "refill_comparison": difference(saved, refill),
              "curve_comparison": difference(saved, coarse),
              "native_drc": drc_compare(reference_drc, private_drc), "connectivity": connectivity}
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
