"""Inventory SECTION-RADIO and replay the unchanged CAD baseline in a scratch project."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import re
import shutil
import sys

import pcbnew

root = Path(sys.argv[2]).resolve()
layout = root / "hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import check_connectivity, records, write_combined_layout

board_name = "phy-joint.kicad_pcb"
source = root / board_name
read = lambda path: json.loads(path.read_text())
manifest_path = layout / "layout-c1612-r1503.json"
manifest = read(manifest_path)
refs = {"U25", "U26", "J2001", "FB2001", "L2001", "L2201", "Y2001", "Y2002"}
refs.update(f"C{n}" for n in (*range(2001, 2010), *range(2201, 2205)))
refs.update(f"R{n}" for n in (2001, 2002, 2003, 2004, *range(2010, 2015), 2201, 2202, 2203))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def uid(item):
    return item.m_Uuid.AsString()


def xy(point):
    return [point.x / 1e6, point.y / 1e6]


def load(path):
    board = pcbnew.LoadBoard(str(path))
    board.BuildConnectivity()
    return board


def signatures(report):
    return Counter((row["type"], row["severity"],
                    tuple(sorted((i["uuid"], i["pos"]["x"], i["pos"]["y"])
                                 for i in row["items"])))
                   for row in report["violations"])


def open_counts(report):
    return Counter(re.search(r"\[([^]]+)\]", row["items"][0]["description"])[1]
                   for row in report["unconnected_items"])


def planes(board):
    return {board.GetLayerName(layer): [
        hashlib.sha256(str(zone.GetFilledPolysList(layer).Format()).encode()).hexdigest()
        for zone in board.Zones() if zone.GetNetname() == "GND" and zone.IsOnLayer(layer)]
        for layer in (pcbnew.In1_Cu, pcbnew.In4_Cu)}


def pairs_on_parent(board, pairs):
    connected = {}
    for first, second in pairs:
        left, right = (board.FindFootprintByReference(ref).FindPadByNumber(number)
                       for ref, number in (first.split("."), second.split(".")))
        if first not in connected:
            connected[first] = {uid(item) for item in board.GetConnectivity().GetConnectedItems(left)}
        assert uid(right) in connected[first], (first, second)


def inventory(board, report):
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    assert refs <= footprints.keys(), refs - footprints.keys()
    pad_records = {}
    for ref, footprint in footprints.items():
        for pad in footprint.Pads():
            pad_records[uid(pad)] = (ref, pad)
    groups = defaultdict(list)
    local_group = {}
    seen = set()
    for key, (ref, pad) in sorted(pad_records.items()):
        net = pad.GetNetname()
        dedicated = net.startswith("WIFI_") or net == "+3V58_WIFI"
        if key in seen or not net or (ref not in refs and not dedicated):
            continue
        members = {uid(i) for i in board.GetConnectivity().GetConnectedItems(pad)} | {key}
        seen.update(members)
        group = []
        for member in sorted(members & pad_records.keys()):
            member_ref, p = pad_records[member]
            if dedicated or member_ref in refs:
                group.append({"pad": f"{member_ref}.{p.GetNumber()}", "uuid": member,
                              "xy_mm": xy(p.GetPosition()), "layer": board.GetLayerName(p.GetLayer())})
        groups[net].append(group)
        if not dedicated:
            anchor = min(p["uuid"] for p in group)
            local_group.update((member, anchor) for member in members)
    rows = defaultdict(list)
    for row in report["unconnected_items"]:
        net = re.search(r"\[([^]]+)\]", row["items"][0]["description"])[1]
        anchors = [local_group.get(item["uuid"]) for item in row["items"]]
        if net.startswith("WIFI_") or net == "+3V58_WIFI" or any(anchors):
            rows[net].append({"items": row["items"], "local_group_anchors": anchors})
    placements = {ref: {"uuid": uid(f), "xy_mm": xy(f.GetPosition()),
                        "layer": board.GetLayerName(f.GetLayer()),
                        "orientation_deg": f.GetOrientationDegrees()}
                  for ref, f in sorted(footprints.items()) if ref in refs}
    return {"placements": placements, "groups": groups, "open_edges": rows}


def prepare():
    for name in ("refill", "selector"):
        folder = root / name
        folder.mkdir(exist_ok=True)
        for file in ("phy-joint.kicad_pro", "phy-joint.kicad_dru", "fp-lib-table"):
            shutil.copyfile((selector if name == "selector" else root) / file, folder / file)
        if name == "refill":
            board = load(source)
            pcbnew.ZONE_FILLER(board).Fill(board.Zones())
            pcbnew.SaveBoard(str(folder / board_name), board)
        else:
            ancestor = layout / read(layout / "layout-pmic-image-c468.json")["board"]
            variant = read(selector / "verification.json")
            assert sha(ancestor) == variant["parent"]
            assert sha(selector / board_name) == variant["pcb_sha256"]
            write_combined_layout(ancestor, source, selector / board_name, folder / board_name)


def verify():
    fresh = read(root / "fresh.json")
    archived = read(root / "drc.json")
    reference = signatures(archived)
    counts = open_counts(archived)
    assert sum(reference.values()) == 121 and signatures(fresh) == reference
    assert sum(counts.values()) == 287 and len(counts) == 189 and open_counts(fresh) == counts
    original = load(source)
    result = inventory(original, fresh)
    result["archived_open_edges"] = inventory(original, archived)["open_edges"]
    pairs = manifest["verified_pairs"]
    assert len(pairs) == 921
    pairs_on_parent(original, pairs)
    result.update(parent_pcb_sha256=sha(source), manifest_sha256=sha(manifest_path),
                  kicad_version=fresh["kicad_version"], replay={})
    for name in ("refill", "selector"):
        folder = root / name
        path = folder / board_name
        board = load(path)
        report = read(folder / "drc.json")
        assert signatures(report) == reference and open_counts(report) == counts
        if name == "selector":
            check_connectivity(board, pairs)
        else:
            pairs_on_parent(board, pairs)
            assert records(path.read_text()) == records(source.read_text())
            assert planes(board) == planes(original)
        result["replay"][name] = {
            "pcb_sha256": sha(path), "unchanged_DRC_signatures": 121,
            "open_items": 287, "open_nets": 189, "layout_pairs": len(pairs),
            "USB_selector_pairs": 4 if name == "selector" else 0,
            "GND_planes_identical_to_parent": planes(board) == planes(original),
        }
    print(json.dumps(result, indent=2, sort_keys=True))


assert sha(manifest_path) == "808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277"
assert sha(source) == manifest["sha256"]
{"prepare": prepare, "verify": verify}[sys.argv[1]]()
