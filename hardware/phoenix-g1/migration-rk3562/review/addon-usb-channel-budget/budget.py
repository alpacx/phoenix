"""Reproduce the conditional USB 2.0 channel budget from local FEM sections."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
C_MM_PER_PS = .299792458
LENGTH_LIMIT_MM = 152.4
SKEW_LIMIT_MM = .508
VIA_SOFT_MAX = 3  # Rockchip recommends fewer than four, per signal path.
VIA_HARD_MAX = 6
F_HZ = 1e9
ROHM = 90
REFLECTION_LIMIT = .2
VIA_L_NH = .6  # Differential loop series inductance, screening assumption.
VIA_C_PF = .2  # Pad/barrel shunt per line, excluding open stub.
J3_C_PF = .5   # Illustrative launch load per line, no measured value.
J3_MISMATCH_PF = .1
VIA_MISMATCH_PS = 1

SECTION_POINTS = {
    ("3313", "outside"): ((.1, .1), (.2, .2)),
    ("7628", "outside"): ((.3, .25), (.34, .25)),
    ("3313", "inner"): ((.3, .25), (.34, .25)),
    ("7628", "inner"): ((.3, .25), (.34, .25)),
}


def section(stack_name, stack, group):
    points = SECTION_POINTS[stack_name[-4:], group]
    a, b = [next(v for v in stack[group] if (v["width_mm"], v["gap_mm"]) == point)
            for point in points]
    fraction = (ROHM - a["ohms"]) / (b["ohms"] - a["ohms"])
    result = {key: a[key] + fraction * (b[key] - a[key])
              for key in ("width_mm", "gap_mm", "effective_er")}
    return dict(result, target_ohm=ROHM, interpolation_fraction=fraction,
                ps_mm=math.sqrt(result["effective_er"]) / C_MM_PER_PS)


def shunt_cost(b):
    return math.asinh(abs(b) / 2)


def capacity_limits(n, stub_ps, daughter_rho=0, nominal=False):
    # For lossless reciprocal two-ports, cascade worst-phase reflection is
    # bounded by tanh(sum(atanh(|S11|))). A matched line contributes zero.
    omega = math.tau * F_HZ
    edge_gamma = max(abs((z - ROHM) / (z + ROHM)) for z in (81, 99))
    line_cost = 0 if nominal else 2 * math.atanh(edge_gamma)
    via_cost = (shunt_cost(omega * VIA_L_NH * 1e-9 / ROHM)
                + shunt_cost(omega * ROHM / 2 * VIA_C_PF * 1e-12
                             + math.tan(omega * stub_ps * 1e-12)))
    remainder = (math.atanh(REFLECTION_LIMIT) - line_cost - n * via_cost
                 - math.atanh(daughter_rho))
    return None if remainder < 0 else 2 * math.sinh(remainder) / (omega * ROHM / 2) * 1e12


def evaluate(stack, outer, inner, layer, geometry):
    dielectric = stack["assumptions"]
    outer_h = dielectric["outer_h"] + (.035 + .0152) / 2
    core_h = dielectric["core_h"] + .0152
    middle_h = dielectric["middle_h"] + .0152
    outer_ps = outer_h * math.sqrt(dielectric["outer_er"]) / C_MM_PER_PS
    core_ps = core_h * math.sqrt(dielectric["core_er"]) / C_MM_PER_PS
    middle_ps = middle_h * math.sqrt(dielectric["middle_er"]) / C_MM_PER_PS
    depth_ps = {"F.Cu": 0, "In2.Cu": outer_ps + core_ps,
                "In3.Cu": outer_ps + core_ps + middle_ps}[layer]
    stub_ps = 0 if layer == "F.Cu" else 2 * outer_ps + 2 * core_ps + middle_ps - depth_ps
    n = 0 if layer == "F.Cu" else 2
    probe = "internal_dogbone" if n else "front_east"
    delay, length = {}, {}
    for polarity, data in geometry["nets"].items():
        route = data["probes"][probe]
        path = route["xy_mm"]
        length[polarity] = route["length_mm"]
        if n:
            launches = math.dist(path[0], path[1]) + math.dist(path[2], path[3])
            delay[polarity] = (outer["ps_mm"] * launches
                               + inner["ps_mm"] * math.dist(path[1], path[2]) + n * depth_ps)
        else:
            delay[polarity] = outer["ps_mm"] * length[polarity]
    raw_skew = abs(delay["DP"] - delay["DM"])
    slope = (inner if n else outer)["ps_mm"]
    tuned_skew = .1 * slope + ROHM / 4 * J3_MISMATCH_PF + n * VIA_MISMATCH_PS
    caps = {str(count): capacity_limits(count, stub_ps) for count in range(VIA_HARD_MAX + 1)}
    cmax = caps[str(n)]
    limit = math.atanh(REFLECTION_LIMIT)
    spent_cap = shunt_cost(math.tau * F_HZ * ROHM / 2 * J3_C_PF * 1e-12)
    total_cap = None if cmax is None else shunt_cost(math.tau * F_HZ * ROHM / 2 * cmax * 1e-12)
    reflection_daughter = None
    if total_cap is not None and total_cap >= spent_cap:
        reflection_daughter = math.tanh(total_cap - spent_cap)
        assert reflection_daughter < math.tanh(limit)
    # Reserve tuning length pessimistically on the longer conductor as well.
    carrier = max(length.values()) + raw_skew / slope
    return dict(probe=probe, transitions_per_line=n, pth_used_delay_ps=depth_ps,
                pth_stub_delay_ps=stub_ps, trace_length_mm=length, travel_delay_ps=delay,
                raw_delay_skew_ps=raw_skew, raw_length_skew_mm=abs(length["DP"] - length["DM"]),
                extra_tuning_allowance_mm=raw_skew / slope,
                tuned_skew_upper_ps=tuned_skew, c_launch_max_pf_per_line=cmax,
                c_launch_max_by_transition_count_pf_per_line=caps,
                nominal_90_ohm_c_launch_max_pf_per_line=capacity_limits(n, stub_ps, nominal=True),
                joint_boundary_examples=[
                    {"daughter_abs_s11": rho, "c_launch_max_pf_per_line": capacity_limits(n, stub_ps, rho)}
                    for rho in (0, .02, .05)],
                daughter_remaining_length_mm=LENGTH_LIMIT_MM - carrier,
                daughter_remaining_skew_mm=SKEW_LIMIT_MM - .1,
                daughter_remaining_skew_ps_at_fastest_motherboard_section=SKEW_LIMIT_MM * min(
                    outer["ps_mm"], inner["ps_mm"]) - tuned_skew,
                daughter_remaining_vias_recommended=VIA_SOFT_MAX - n,
                daughter_remaining_vias_absolute=VIA_HARD_MAX - n,
                daughter_reflection_at_example_cj3=reflection_daughter)


def main():
    source = HERE.parents[1] / "experiments/phy-power-parallel/usb-ddr-stack-simulation.json"
    stacks = json.loads(source.read_text())["stacks"]
    geometry = json.loads((HERE / "geometry.json").read_text())
    output = {}
    for name, stack in stacks.items():
        outer, inner = (section(name, stack, group) for group in ("outside", "inner"))
        output[name] = dict(sections={"F.Cu": outer, "In2.Cu": inner, "In3.Cu": inner},
                            cases={layer: evaluate(stack, outer, inner, layer, geometry)
                                   for layer in ("F.Cu", "In2.Cu", "In3.Cu")})
    for stack in output.values():
        cases = stack["cases"]
        assert cases["In2.Cu"]["pth_stub_delay_ps"] > cases["In3.Cu"]["pth_stub_delay_ps"] > 0
        assert (cases["F.Cu"]["nominal_90_ohm_c_launch_max_pf_per_line"]
                > cases["In3.Cu"]["nominal_90_ohm_c_launch_max_pf_per_line"])
        for case in cases.values():
            values = [value for value in case["c_launch_max_by_transition_count_pf_per_line"].values()
                      if value is not None]
            assert values == sorted(values, reverse=True)
    assert capacity_limits(0, 0) > .5 and capacity_limits(6, 15) is None
    print(json.dumps(dict(limits=dict(length_mm_exclusive=LENGTH_LIMIT_MM,
                                     length_skew_mm_exclusive=SKEW_LIMIT_MM,
                                     via_recommended_max=VIA_SOFT_MAX, via_absolute_max=VIA_HARD_MAX,
                                     f_hz=F_HZ, max_abs_s11=REFLECTION_LIMIT,
                                     via_loop_nh=VIA_L_NH, via_shunt_pf_line=VIA_C_PF,
                                     example_j3_pf_line=J3_C_PF),
                          stacks=output), indent=2))


if __name__ == "__main__":
    main()
