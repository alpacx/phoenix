#!/usr/bin/env python3
"""Read KiCad and archived DRC files for the J2 CHASSIS audit."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

MIGRATION = Path("hardware/phoenix-g1/migration-rk3562")
LOT = MIGRATION / "experiments/phy-power-parallel"
CHECKPOINTS = {
    "batch13": "c0f5cbd0d09839608ac64f4faee5bc33324c5e2d9c1dd30c5398b45004ef4d90",
    "eth-cfg-ext": "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0",
}
ALL_LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
CHASSIS = {"P10", "SHIELD0", "SHIELD1"}
EXPECTED = {"P10": (72.35, 14.28), "SHIELD0": (75.64, 12.26), "SHIELD1": (75.64, 27.74)}
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+')


def tree(path):
    stack = []
    for match in TOKEN.finditer(path.read_text()):
        value = match[0]
        if value == "(":
            stack.append([])
        elif value == ")":
            node = stack.pop()
            if not stack:
                return node
            stack[-1].append(node)
        else:
            stack[-1].append(json.loads(value) if value.startswith('"') else value)
    raise ValueError(f"Incomplete S-expression: {path}")


def children(node, key):
    return [child for child in node if isinstance(child, list) and child[0] == key]


def item(node, key, default=None):
    rows = children(node, key)
    return rows[0][1:] if rows else default


def scalar(node, key):
    value = item(node, key)
    return value[0] if value else None


def prop(node, key):
    return next(row[2] for row in children(node, "property") if row[1] == key)


def point(node, key):
    return tuple(map(float, item(node, key)[:2]))


def distance_to_line(xy, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    denom = dx*dx + dy*dy
    t = ((xy[0]-a[0])*dx + (xy[1]-a[1])*dy)/denom if denom else 0
    t = max(0, min(1, t))
    nearest = (a[0]+t*dx, a[1]+t*dy)
    return math.dist(xy,nearest), nearest


def compile_pad(fp, pad):
    dx, dy = point(pad, "at")
    ox, oy = point(fp, "at")
    angle = math.radians(float((item(fp, "at") + ["0"])[2]))
    xy = (round(ox+dx*math.cos(angle)+dy*math.sin(angle), 6),
          round(oy-dx*math.sin(angle)+dy*math.cos(angle), 6))
    return dict(pos=xy, kind=pad[2], shape=pad[3], size=point(pad,"size"),
                drill=scalar(pad,"drill"), layers=item(pad,"layers"), net=scalar(pad,"net"),
                keep=scalar(pad,"remove_unused_layers"), uuid=scalar(pad,"uuid"))


def circle_distance(a,b):
    assert a["shape"] == b["shape"] == "circle"
    assert a["size"][0] == a["size"][1] and b["size"][0] == b["size"][1]
    return math.dist(a["pos"],b["pos"])-(a["size"][0]+b["size"][0])/2


def signed_zone_distance(xy, polygon):
    edges = list(zip(polygon, polygon[1:] + polygon[:1]))
    x, y = xy
    inside = sum((py > y) != (qy > y) and
                 x < px+(qx-px)*(y-py)/(qy-py) for (px,py),(qx,qy) in edges) % 2
    distance, nearest = min(distance_to_line(xy,a,b) for a,b in edges)
    return (-distance if inside else distance), nearest


def trace_components(traces, pads):
    nodes = defaultdict(set)
    for t in traces:
        assert t[0] == "segment" and scalar(t,"layer") == "F.Cu"
        a, b = point(t,"start"), point(t,"end")
        nodes[a].add(b)
        nodes[b].add(a)
    for first in pads:
        reached = {first}
        todo = [first]
        while todo:
            fresh = nodes[todo.pop()] - reached
            todo.extend(fresh)
            reached.update(fresh)
        if all(xy in reached for xy in pads):
            return True
    return False


def audit_board(root, name, schematic_ids):
    metadata = json.loads((root / LOT / f"layout-{name}.json").read_text())
    path = root / LOT / metadata["board"]
    digest = sha256(path.read_bytes()).hexdigest()
    assert digest == metadata["sha256"] == CHECKPOINTS[name]
    board = tree(path)
    assert [row[1] for row in item(board,"layers") if row[1].endswith(".Cu")] == ALL_LAYERS
    fps = {prop(fp,"Reference"): fp for fp in children(board,"footprint")}
    all_pads = defaultdict(list)
    for ref, footprint in fps.items():
        for pad in children(footprint,"pad"):
            all_pads[scalar(pad,"net")].append((ref,pad[1],compile_pad(footprint,pad)))
    traces = defaultdict(list)
    for obj in board:
        if isinstance(obj, list) and obj[0] in ("segment","arc","via"):
            traces[scalar(obj,"net")].append(obj)
    zones = defaultdict(list)
    for zone in children(board,"zone"):
        zones[scalar(zone,"net")].append(zone)
    pads = {pin: pad for ref,pin,pad in all_pads["CHASSIS"] if ref == "J2"}
    assert len(all_pads["CHASSIS"]) == len(pads) == 3 and set(pads) == CHASSIS
    assert not traces["CHASSIS"] and not zones["CHASSIS"]
    assert not [obj for obj in board if isinstance(obj,list)
                and obj[0].startswith("gr_") and scalar(obj,"layer") in ALL_LAYERS]
    assert all(not children(fp,"net_tie_pad_groups") for fp in fps.values())
    for pin,pad in sorted(pads.items()):
        assert pad["pos"] == EXPECTED[pin]
        assert pad["kind"] == "thru_hole" and pad["keep"] == "no" and "*.Cu" in pad["layers"]
        print("pad", pin, json.dumps(pad))
    center = all_pads["ETH_CENTER_TAP"]
    assert {(ref,pin) for ref,pin,_ in center} == {("J2","P1"),("C531","1")}
    ground_cap, = [pad for ref,pin,pad in all_pads["GND"] if (ref,pin) == ("C531","2")]
    print("C531", prop(fps["C531"],"Value"), "pin2", json.dumps(ground_cap))
    assert scalar(fps["J2"], "layer") == "F.Cu"
    print("J2 pose", item(fps["J2"], "at"), prop(fps["J2"],"Value"))
    print("All zones", [(scalar(z,"net"), item(z,"layer") or item(z,"layers"),
                         bool(children(z,"keepout"))) for z in children(board,"zone")])
    for ref,pin,pad in center:
        print("ETH_CENTER_TAP", ref, pin, json.dumps(pad))
    center_tracks = traces["ETH_CENTER_TAP"]
    assert trace_components(center_tracks, [pad["pos"] for _,_,pad in center])
    print("ETH_CENTER_TAP count, F.Cu length", len(center_tracks),
          f"{sum(math.dist(point(t,'start'),point(t,'end')) for t in center_tracks):.6f}")
    for ref, symbol_uid in schematic_ids.items():
        fp = fps[ref]
        assert scalar(fp,"path").split("/")[-1] == symbol_uid
        print("footprint",ref,scalar(fp,"uuid"),scalar(fp,"path"))
    for a,b in combinations(sorted(pads),2):
        print("distance", a,b,f"centers={math.dist(pads[a]['pos'],pads[b]['pos']):.6f}",
              f"copper={circle_distance(pads[a],pads[b]):.6f}",
              f"bores={math.dist(pads[a]['pos'],pads[b]['pos'])-(float(pads[a]['drill'])+float(pads[b]['drill']))/2:.6f}")
    ground = defaultdict(list)
    for zone in zones["GND"]:
        for poly in children(zone,"filled_polygon"):
            ground[scalar(poly,"layer")].append(
                [tuple(map(float,p[1:])) for p in item(poly,"pts")])
    assert set(ground) == {"In1.Cu","In4.Cu"}
    for first, last in (("P10","SHIELD0"),("SHIELD0","SHIELD1")):
        a,b = pads[first]["pos"],pads[last]["pos"]
        midpoint = tuple((x+y)/2 for x,y in zip(a,b))
        print("GND under historical straight-link midpoint",first,last,midpoint,
              {layer: any(signed_zone_distance(midpoint,poly)[0] < 0 for poly in polygons)
               for layer,polygons in sorted(ground.items())})
    required_pairs = {frozenset(("C531.1","J2.P1")),frozenset(("C531.2","U20.2"))}
    assert required_pairs <= {frozenset(pair) for pair in metadata["verified_pairs"]}
    print("Archived checkpoint connectivity pairs",sorted(sorted(pair) for pair in required_pairs))
    edge_lines = [obj for obj in board if isinstance(obj,list) and obj[0].startswith("gr_")
                  and scalar(obj,"layer") == "Edge.Cuts"]
    assert len(edge_lines) == 4 and all(obj[0] == "gr_line" for obj in edge_lines)
    jack = [(pad[1],compile_pad(fps["J2"],pad)) for pad in children(fps["J2"],"pad")]
    for pin,pad in sorted(pads.items()):
        for layer,polygons in sorted(ground.items()):
            distance, nearest = min(signed_zone_distance(pad["pos"],poly) for poly in polygons)
            distance -= pad["size"][0]/2
            assert distance > 0
            print("GND zone distance",pin,layer,f"{distance:.6f}", tuple(round(x,6) for x in nearest))
        distance, nearest = min(distance_to_line(pad["pos"],point(t,"start"),point(t,"end")) for t in edge_lines)
        print("Edge.Cuts distance",pin,f"{distance-pad['size'][0]/2:.6f}", nearest)
        distance, track_uid = min(
            (distance_to_line(pad["pos"],point(t,"start"),point(t,"end"))[0]
             - float(scalar(t,"width"))/2 - pad["size"][0]/2,scalar(t,"uuid"))
            for t in center_tracks)
        print("ETH_CENTER_TAP trace distance",pin,f"{distance:.6f}",track_uid)
        other_net = [(number,other) for number,other in jack if other["net"] and
                     other["net"] != "CHASSIS" and other["shape"] == "circle"]
        distance, number = min((circle_distance(pad,other),number) for number,other in other_net)
        print("Nearest J2 circular pad of another net",pin,number,f"{distance:.6f}")
        distance, xy = min((circle_distance(pad,other),other["pos"]) for _,other in jack
                           if other["kind"] == "np_thru_hole")
        print("Nearest J2 mounting NPTH",pin,xy,f"{distance:.6f}")
    drc_path = root / LOT / metadata["drc"]
    drc = json.loads(drc_path.read_text())
    assert drc["coordinate_units"] == "mm" and drc["source"] == path.name
    print("DRC", drc["date"], drc["kicad_version"], sha256(drc_path.read_bytes()).hexdigest(),
          len(drc["unconnected_items"]), dict(Counter(row["type"] for row in drc["violations"])))
    ids = {pad["uuid"]: pin for pin,pad in pads.items()}
    markers = set()
    for row in drc["unconnected_items"]:
        if not any(entry["uuid"] in ids for entry in row["items"]):
            continue
        assert row["type"] == "unconnected_items" and row["severity"] == "error"
        pins = set()
        for entry in row["items"]:
            pin = ids[entry["uuid"]]
            assert pads[pin]["pos"] == (entry["pos"]["x"],entry["pos"]["y"])
            pins.add(pin)
        assert len(row["items"]) == 2 and len(pins) == 2
        frozen = frozenset(pins)
        assert frozen not in markers
        markers.add(frozen)
        print("open", json.dumps(row["items"],sort_keys=True))
    assert markers == {frozenset(("P10","SHIELD1")),frozenset(("P10","SHIELD0"))}
    return pads, markers, (center, ground_cap, center_tracks)


def audit_schematic(root):
    netlist = ET.parse(root / MIGRATION / "review/integrated.xml").getroot()
    print("XML design", Path(netlist.findtext("design/source")).name,
          netlist.findtext("design/date"),netlist.findtext("design/tool"))
    for net, expected in {
        "CHASSIS": {("J2",pin) for pin in CHASSIS},
        "ETH_CENTER_TAP": {("J2","P1"),("C531","1")},
        "GND": {("C531","2")},
    }.items():
        nodes = {(n.attrib["ref"],n.attrib["pin"]) for n in netlist.findall(f"nets/net[@name='{net}']/node")}
        if net == "GND":
            nodes = {pair for pair in nodes if pair[0] in ("J2","C531")}
        assert nodes == expected
        print("XML",net,sorted(nodes))
    sch = tree(root / MIGRATION / "kicad/integrated/ethernet-magnetics.kicad_sch")
    wires = [tuple(tuple(map(float,p[1:])) for p in item(w,"pts")) for w in children(sch,"wire")]
    labels = {point(label,"at"): label[1] for label in children(sch,"global_label")}
    lib = {sym[1]: sym for sym in children(item(sch,"lib_symbols"),"symbol")}
    symbol_ids = {}
    for sym in children(sch,"symbol"):
        ref = prop(sym,"Reference")
        expected = {
            "J2": {"P10":"CHASSIS","SHIELD0":"CHASSIS","SHIELD1":"CHASSIS","P1":"ETH_CENTER_TAP"},
            "C531": {"1":"ETH_CENTER_TAP","2":"GND"},
        }[ref]
        library = lib[scalar(sym,"lib_id")]
        assert item(sym,"at")[2] == "0" and not item(sym,"mirror")
        symbol_ids[ref] = scalar(sym,"uuid")
        print("schematic symbol",ref,prop(sym,"Value"),symbol_ids[ref])
        comp = netlist.find(f"components/comp[@ref='{ref}']")
        assert scalar(sym,"uuid") in comp.findtext("tstamps").split()
        assert prop(sym,"Value") == comp.findtext("value")
        x,y = point(sym,"at")
        for unit in children(library,"symbol"):
            for pin in children(unit,"pin"):
                number = scalar(pin,"number")
                if number not in expected:
                    continue
                dx,dy = point(pin,"at")
                pos = (round(x+dx,4),round(y-dy,4))
                end, = [b if a == pos else a for a,b in wires if pos in (a,b)]
                assert labels[end] == expected.pop(number)
                print("schematic pin",ref,number,pos,end,labels[end])
        assert not expected
    return symbol_ids


if __name__ == "__main__":
    root = Path(sys.argv[1])
    schematic_ids = audit_schematic(root)
    values = []
    for name in CHECKPOINTS:
        print("CHECKPOINT",name,CHECKPOINTS[name])
        values.append(audit_board(root,name,schematic_ids))
    assert values[0] == values[1], "Changes to CHASSIS or ETH_CENTER_TAP"
    print("CHASSIS pads, DRC markers, ETH_CENTER_TAP and C531.2 agree between checkpoints")
