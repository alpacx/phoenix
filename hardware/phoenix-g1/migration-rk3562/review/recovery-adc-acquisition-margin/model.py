"""Bilancio parametrico a un polo, con unità V, ohm, µs e pF."""
import json
from math import exp, expm1, inf, log, pi

RAIL = 1.8
GUARD = 0.020
NORMAL_MIN = 1.500
RECOVERY_MAX = 0.100
FIXED_PF = 5.0
PROBES = {"none": (inf, 0), "10x": (10e6, 12), "1x": (1e6, 100)}


def pole(route_pf, probe, contact=inf, pullup=1e4, route_ohm=0.1):
    probe_ohm, probe_pf = PROBES[probe]
    # Resistenza serie aggregata dal rail al nodo ADC e dal nodo al contatto.
    upstream = pullup + route_ohm
    ground_g = 1 / probe_ohm + 1 / (contact + route_ohm)
    resistance = 1 / (1 / upstream + ground_g)
    return resistance / upstream, resistance * (FIXED_PF + route_pf + probe_pf) * 1e-6


def step(initial, target, time, tau):
    return initial + (target - initial) * -expm1(-time / tau)


def ramp(target, time, rise, tau):
    if rise == 0:
        return step(0, target, time, tau)
    during = min(time, rise)
    x = during / tau
    if x < 0.001:
        kernel = x * (0.5 - x / 6 + x * x / 24)
    else:
        kernel = 1 + expm1(-x) / x
    at_ramp = target * during / rise * kernel
    return step(at_ramp, target, max(0, time - rise), tau)


def levels(route_pf, contact, probe, normal_time, rise, contact_time, rail=RAIL,
           pullup=1e4):
    normal_gain, normal_tau = pole(route_pf, probe, pullup=pullup)
    low_gain, low_tau = pole(route_pf, probe, contact, pullup=pullup)
    normal_dc, low_dc = rail * normal_gain, rail * low_gain
    normal = ramp(normal_dc, normal_time, rise, normal_tau)
    release = step(0, normal_dc, normal_time, normal_tau)
    late = step(normal_dc, low_dc, contact_time, low_tau)
    early = ramp(low_dc, normal_time, rise, low_tau)
    return {
        "normal_mv": 1000 * normal,
        "normal_after_release_on_stable_rail_mv": 1000 * release,
        "recovery_held_from_power_on_mv": 1000 * early,
        "recovery_late_contact_mv": 1000 * late,
        "normal_margin_mv": 1000 * (min(normal, release) - NORMAL_MIN - GUARD),
        "recovery_margin_mv": 1000 * (RECOVERY_MAX - max(early, late) - GUARD),
        "normal_t99_after_full_step_us": log(100) * normal_tau,
        "recovery_t99_after_full_step_us": log(100) * low_tau,
    }


def limit(passes):
    """Confine di una regione monotona, oppure regione vuota."""
    if not passes(0):
        return None
    lo, hi = 0, 1
    while passes(hi):
        hi *= 2
        if hi > 1e12:
            return "unbounded_within_search"
    for _ in range(60):
        mid = (lo + hi) / 2
        if passes(mid):
            lo = mid
        else:
            hi = mid
    return lo


def envelope(probe, at, rise, held, route_pf, contact):
    # Corner opposti per la soglia bassa del boot e quella alta del recovery.
    def margins(c, r):
        normal = levels(c, r, probe, at, rise, held, rail=1.71, pullup=10100)
        high_gain, _ = pole(c, probe, pullup=9900)
        low_gain, _ = pole(c, probe, r, pullup=9900)
        _, slow_tau = pole(c, probe, r, pullup=10100)
        # Combina il livello iniziale, il livello finale e la costante di tempo
        # massimi anche quando appartengono a estremi diversi del pull-up.
        recovery_upper = step(1.89 * high_gain, 1.89 * low_gain, held, slow_tau)
        return normal["normal_margin_mv"], 1000 * (RECOVERY_MAX - GUARD - recovery_upper)

    return {
        "probe": probe, "normal_sample_us_after_ramp_start": at, "ramp_us": rise,
        "contact_age_at_aperture_us": held, "fixed_route_pf": route_pf,
        "fixed_contact_ohm": contact, "corner_margins_mv": margins(route_pf, contact),
        "max_route_pf_at_fixed_contact": limit(lambda c: min(margins(c, contact)) >= 0),
        "max_contact_ohm_at_fixed_route": limit(lambda r: min(margins(route_pf, r)) >= 0),
    }


def verify():
    gain, tau = pole(10, "10x", 100)
    assert abs(step(0, gain, log(100) * tau, tau) / gain - 0.99) < 1e-12
    assert ramp(1, 0, 2, tau) == 0
    assert ramp(1, 20, 0, tau) == step(0, 1, 20, tau)
    # Confronto indipendente con integrazione Euler della rampa e del plateau.
    gain, tau = pole(10, "10x")
    dt = 0.00005
    value = 0
    for i in range(20000):
        value += dt * (gain * min((i * dt) / 0.8, 1) - value) / tau
    assert abs(value - ramp(gain, 1, 0.8, tau)) < 0.0001
    assert levels(10, 100, "10x", 2, 100, 1)["normal_margin_mv"] < 0
    assert levels(10, 100, "1x", 2, 1, 1)["normal_margin_mv"] < 0
    assert levels(10, 100, "10x", 2, 1, 1)["normal_margin_mv"] > 0
    assert levels(10, 1000, "10x", 2, 1, 1)["recovery_margin_mv"] < 0
    assert levels(10, 100, "10x", 2, 1, 0)["recovery_margin_mv"] < 0


if __name__ == "__main__":
    verify()
    plate_pf = 8.8541878128e-3 * 4.1 * (pi * 0.5**2 + 1.9 * 0.20) / 0.0994
    cases = []
    for label, probe, c, r, t, tr, a in (
        ("senza sonda", "none", 10, 100, 2, 1, 1),
        ("sonda 10x", "10x", 10, 100, 2, 1, 1),
        ("sonda 1x", "1x", 10, 100, 2, 1, 1),
        ("capacità elevata", "10x", 100, 100, 2, 1, 1),
        ("rampa lenta", "10x", 10, 100, 2, 100, 1),
        ("contatto resistivo", "10x", 10, 1000, 2, 1, 1),
        ("contatto 10 ns prima del campione", "10x", 10, 100, 2, 1, 0.010),
    ):
        cases.append({
            "case": label, "probe": probe, "route_pf": c, "contact_ohm": r,
            "sample_us_after_ramp_start": t, "rail_rise_us": tr, "contact_age_us": a,
            **levels(c, r, probe, t, tr, a),
        })
    print(json.dumps({
        "rail_v": RAIL, "fixed_pf": FIXED_PF, "guard_mv": 1000 * GUARD,
        "normal_min_mv": 1000 * NORMAL_MIN, "recovery_max_mv": 1000 * RECOVERY_MAX,
        "tp10_and_stub_parallel_plate_pf": plate_pf,
        "scenarios": cases,
        "corner_envelope": [
            envelope(probe, at, rise, age, c, r)
            for probe, at, rise, age, c, r in (
                ("none", 2, 1, 1, 10, 100),
                ("10x", 2, 1, 1, 10, 100),
                ("10x", 2, 1, 1, 50, 100),
                ("10x", 2, 1, 1, 10, 400),
                ("1x", 2, 1, 1, 10, 100),
                ("1x", 5, 1, 1, 10, 100),
                ("10x", 2, 100, 1, 10, 100),
                ("10x", 2, 1, 0.010, 10, 100),
            )
        ],
    }, indent=2, allow_nan=False))
