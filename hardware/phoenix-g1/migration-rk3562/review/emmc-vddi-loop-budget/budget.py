#!/usr/bin/env python3
"""Read the pinned board in a private copy and screen the VDDI loop."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "experiments/phy-power-parallel"
MANIFEST = "layout-eth-cfg-ext-lcsc.json"
PIN = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
TARGETS = ("C8001.1", "C8001.2", "U8001.C2", "U8001.C4", "U8001.N2", "U8001.N5")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def sexp(path):
    stack = [[]]
    for token in re.finditer(r'"(?:\\.|[^"\\])*"|[^\s()"]+|[()]', path.read_text()):
        value = token[0]
        if value == "(":
            stack.append([])
        elif value == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(value)
    return stack[0][0]


def fields(node, key):
    return [child[1:] for child in node if isinstance(child, list) and child[0] == key]


def field(node, key):
    return next(iter(fields(node, key)), [])


def scalar(node, key):
    return next(iter(field(node, key)), "").strip('"')


def xy(node, key):
    return tuple(map(float, field(node, key)[:2]))


def distance_to_segment(point, start, end):
    direction = tuple(b - a for a, b in zip(start, end))
    square = sum(v*v for v in direction)
    if not square:
        return math.dist(point, start)
    fraction = sum((p-a)*v for p, a, v in zip(point, start, direction)) / square
    fraction = max(0, min(1, fraction))
    return math.dist(point, tuple(a + fraction*v for a, v in zip(start, direction)))


def inventory(board):
    pads = {}
    obstacles = []
    for footprint in fields(board, "footprint"):
        reference = next(p[1].strip('"') for p in fields(footprint, "property") if p[0] == '"Reference"')
        origin = xy(footprint, "at")
        angle = math.radians(float((field(footprint, "at") + ["0"])[2]))
        c, s = math.cos(angle), math.sin(angle)
        for pad in fields(footprint, "pad"):
            x, y = xy(pad, "at")
            at = round(origin[0]+c*x+s*y, 6), round(origin[1]-s*x+c*y, 6)
            name = reference + "." + pad[0].strip('"')
            size = xy(pad, "size")
            layer = scalar(pad, "layers")
            radius = size[0]/2 if pad[2] == "circle" else math.hypot(*size)/2
            net = scalar(pad, "net")
            uuid = scalar(pad, "uuid")
            pads[name] = dict(at=at, size=size, layer=layer, uuid=uuid, net=net)
            if 28 <= at[0] <= 40 and 4 <= at[1] <= 16:
                obstacles.append((name, at, at, radius, layer, net))
    for segment in fields(board, "segment"):
        obstacles.append((scalar(segment, "uuid"), xy(segment, "start"), xy(segment, "end"),
                          float(scalar(segment, "width"))/2, scalar(segment, "layer"), scalar(segment, "net")))
    for via in fields(board, "via"):
        at = xy(via, "at")
        obstacles.append((scalar(via, "uuid"), at, at, float(scalar(via, "size"))/2,
                          "*.Cu", scalar(via, "net")))
    return pads, obstacles


def nearby_barrels(pad, pads, obstacles, diameter):
    center = pads[pad]["at"]
    # Centers that could touch the existing round land, no trace exit assumed.
    reach = pads[pad]["size"][0]/2 + diameter/2
    steps = math.ceil(reach/.025)
    offsets = range(-steps, steps+1)
    local = [item for item in obstacles
             if item[0] != pad and (item[5] != pads[pad]["net"] or not item[5])
             and distance_to_segment(center, item[1], item[2]) < item[3] + reach + diameter/2 + .20]
    cases = []
    for ix, iy in itertools.product(offsets, repeat=2):
        at = center[0] + ix*.025, center[1] + iy*.025
        if math.dist(at, center) >= reach:
            continue
        hits = sorted(name for name, a, b, radius, _, _ in local
                      if distance_to_segment(at, a, b) < radius + diameter/2 + .20 - 1e-8)
        cases.append((len(hits), at, hits))
    cases.sort()
    minimum = cases[0][0]
    return dict(sampled=len(cases), clear=sum(count == 0 for count, _, _ in cases),
                least_blocked=[dict(at=at, blockers=hits) for n, at, hits in cases if n == minimum][:4])


def straight_screen(start, end, layer, obstacles, route_net):
    # Sample the projected VDDI centerline, including both endpoints.
    steps = math.ceil(math.dist(start, end)/.01)
    hits = []
    for name, a, b, radius, copper, net in obstacles:
        if copper not in (layer, "*.Cu") or net == route_net:
            continue
        clearance = radius + .10 + .20
        if any(min(a[axis], b[axis]) > max(start[axis], end[axis]) + clearance
               or max(a[axis], b[axis]) < min(start[axis], end[axis]) - clearance
               for axis in (0, 1)):
            continue
        if any(distance_to_segment(tuple(u+(v-u)*i/steps for u, v in zip(start, end)), a, b)
               < clearance for i in range(steps+1)):
            hits.append(name)
    return sorted(hits)


def existing_ground_sites(pad, pads, obstacles):
    center = pads[pad]["at"]
    vias = sorted((math.dist(center, a), name, a) for name, a, b, _, layer, net in obstacles
                  if layer == "*.Cu" and net == "GND" and math.dist(center, a) <= 2
                  and 29 <= a[0] <= 39 and 5 <= a[1] <= 15)
    return [dict(distance_mm=distance, uuid=name, at=at,
                 b_cu_straight_blockers=straight_screen(center, at, "B.Cu", obstacles, "GND"))
            for distance, name, at in vias]


def line_inductance(width, height):
    # Quasi-static single-reference partial model, L = Z0 / phase velocity.
    u = width / height
    air_impedance = (60 * math.log(8/u + u/4) if u <= 1 else
                     120 * math.pi / (u + 1.393 + .667 * math.log(u + 1.444)))
    return air_impedance / 299.792458  # nH/mm


def model(pads):
    positions = {"attuale": [pads[p]["at"] for p in TARGETS[:2]],
                 "vicina": [(31.50, 11.25), (30.54, 11.25)]}
    result = []
    rho = .01724 * (1 + .00393 * (60-20))  # mΩ mm, copper at 60 °C
    width, return_width, drill, plating = .20, .50, .20, .025
    annulus = math.pi * plating * (drill + plating)
    for (position, (positive, negative)), ground, stack, routing in itertools.product(
            positions.items(), TARGETS[3:], ("7628", "3313"),
            (("B.Cu", "In4.Cu"), ("In3.Cu", "In4.Cu"), ("In3.Cu", "In1.Cu"))):
        layer, reference = routing
        gap, core, middle = (.2104, .400, .2028) if stack == "7628" else (.0994, .550, .1088)
        height = {("B.Cu", "In4.Cu"): gap, ("In3.Cu", "In4.Cu"): core,
                  ("In3.Cu", "In1.Cu"): core + middle + .0152}[routing]
        lp = 1.20 * math.dist(positive, pads["U8001.C2"]["at"])
        lg = 1.20 * math.dist(negative, pads[ground]["at"])
        assert all(29 <= x <= 39 and 5 <= y <= 15 for x, y in (positive, negative, pads[ground]["at"]))
        # Center-of-copper spans B→In4, B→In3 and B→In1.
        to_in4 = gap + (.035 + .0152)/2
        to_in3 = to_in4 + core + .0152
        to_in1 = to_in3 + middle + core + 2*.0152
        spans = [to_in4 if reference == "In4.Cu" else to_in1] * 2
        if layer == "In3.Cu":
            spans.extend([to_in3] * 2)
        r_fixed = rho * sum(spans) / annulus
        l_fixed = sum(.2 * length * (math.log(4*length/drill) + 1) for length in spans)
        r_trace = rho * (lp/(width*(.035 if layer == "B.Cu" else .0152)) + lg/(return_width*.0152))
        l_trace = lp * line_inductance(width, height)
        r, inductance = r_fixed + r_trace, l_fixed + l_trace
        samples = []
        for cap, current, rise, dwell in itertools.product((.47, 1, 2.2), (.025, .05, .1),
                                                           (2, 10, 50), (0, 100)):
            esr, esl, budget = 20, .5, 25  # mΩ, nH, mV; sensitivity assumptions
            ir = r + esr
            ls = inductance + esl
            # Before the end of the ramp and at the end of the subsequent hold.
            ramp_coeff = ir + 1000*ls/rise + rise/(2*cap)
            hold_coeff = ir + (rise/2 + dwell)/cap
            peak = current * max(ramp_coeff, hold_coeff)
            # Scale projected planar lengths together and retain PTH count/spans.
            fixed_ramp = r_fixed + esr + 1000*(l_fixed+esl)/rise + rise/(2*cap)
            fixed_hold = r_fixed + esr + (rise/2+dwell)/cap
            scale = min((budget/current-fixed_ramp)/(r_trace+1000*l_trace/rise),
                        (budget/current-fixed_hold)/r_trace)
            slew_room = budget-current*(ir+rise/(2*cap))
            samples.append(dict(cap_uF=cap, step_A=current, rise_ns=rise, hold_ns=dwell,
                                droop_mV=peak, margin_at_25mV=budget-peak,
                                max_step_A_at_25mV=budget/max(ramp_coeff, hold_coeff),
                                max_slew_A_per_ns_at_25mV=slew_room/(1000*ls)
                                if current*hold_coeff <= budget and slew_room >= 0 else None,
                                max_planar_loop_mm_at_25mV=(lp+lg)*scale if scale >= 0 else None))
        result.append(dict(position=position, positive_xy_mm=positive, negative_xy_mm=negative,
                           ground_pad=ground, stack=stack, layers=routing,
                           forward_mm=lp, return_mm=lg, barrel_spans_mm=spans,
                           board_R_mOhm=r, board_L_nH=inductance, samples=samples))
    return result


def main():
    manifest = read(BASE / MANIFEST)
    source = BASE / manifest["board"]
    parent = read(BASE / manifest["parent_checkpoint"])
    if digest(source) != manifest["sha256"] or manifest["sha256"] != PIN:
        raise ValueError("Unexpected LCSC board")
    if digest(BASE / parent["board"]) != manifest["parent_sha256"] or parent["sha256"] != manifest["parent_sha256"]:
        raise ValueError("Unexpected parent board")
    with tempfile.TemporaryDirectory(prefix="phoenix-vddi-") as directory:
        private = Path(directory) / source.name
        for item in (source, source.with_suffix(".kicad_pro"), source.with_suffix(".kicad_dru")):
            shutil.copyfile(item, Path(directory) / item.name)
        pads, obstacles = inventory(sexp(private))
        if digest(private) != PIN or digest(source) != PIN:
            raise ValueError("Board changed during inventory")
    drc, verification, usb = (read(BASE / manifest[key]) for key in ("drc", "verification", "usb"))
    assert verification["pcb_sha256"] == usb["layout_sha256"] == PIN
    assert len(drc["violations"]) == 121 and all(item["type"] == "via_dangling" for item in drc["violations"])
    assert len(drc["unconnected_items"]) == manifest["remaining_minimum_joins"] == 289
    assert verification["layout_pairs"] == 917 and usb["validated_selector_pairs"] == 4
    ids = {pads[pad]["uuid"] for pad in TARGETS}
    openings = [item["items"] for item in drc["unconnected_items"]
                if any(end["uuid"] in ids for end in item["items"])]
    for ends in openings:
        for end in ends:
            for pad in TARGETS:
                if end["uuid"] == pads[pad]["uuid"]:
                    assert math.dist(pads[pad]["at"], (end["pos"]["x"], end["pos"]["y"])) < 1e-6
    assert len(openings) == 4 and all(sum(pads[pad]["uuid"] in
               {end["uuid"] for ends in openings for end in ends} for pad in group) == count
               for group, count in ((TARGETS[:2], 1), (TARGETS[2:], 4)))
    result = dict(board_sha256=PIN, parent_sha256=parent["sha256"],
                  source_hashes={key: digest(BASE / manifest[key]) for key in ("drc", "verification", "usb")},
                  rule_hashes={suffix: digest(source.with_suffix(suffix)) for suffix in (".kicad_pro", ".kicad_dru")},
                  archived_checks=dict(joins=289, open_nets=manifest["open_nets"],
                                       drc_via_dangling=121, layout_pairs=917, usb_pairs=4),
                  pads={pad: pads[pad] for pad in TARGETS}, openings=openings,
                  barrels={str(size): {pad: nearby_barrels(pad, pads, obstacles, size)
                                        for pad in TARGETS[2:]} for size in (.45, .60)},
                  ground_existing_sites={pad: existing_ground_sites(pad, pads, obstacles)
                                         for pad in (TARGETS[1], *TARGETS[3:])},
                  straight_vddi_screen={label: {layer: straight_screen(start, pads["U8001.C2"]["at"],
                                                                        layer, obstacles, "EMMC_VDDI")
                                                for layer in ("B.Cu", "In3.Cu")}
                                        for label, start in (("attuale", pads["C8001.1"]["at"]),
                                                             ("vicina", (31.50, 11.25)))},
                  model=model(pads))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
