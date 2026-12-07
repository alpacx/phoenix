"""Generate and validate private ETH_MDC launch coupons with KiCad Python."""
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import NAMESPACE_URL, uuid5

import pcbnew as pcb

BASE_HASH = "8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255"
RESET = ("08d07ba9-5b43-4aff-8e6d-6ffa95e5f7de",)
TXD3 = (
    "08921fa5-08c4-4fe3-8426-e1a09acf09a8",
    "7a92b59d-6180-46f7-9581-ac24077d6fb9",
    "1198342f-87a4-45f1-be52-dcad93779fff",
    "82c83394-6f8d-4b67-b8bc-491075447fff",
    "dfc20673-2ee0-4aea-9e35-6a548a9acd2c",
    "99a83ef0-a2ea-4810-8e83-ac1711812a1a",
)
WALL = "d07609f3-aed3-43c6-b085-263dfb28f009"


def point(xy):
    return pcb.VECTOR2I(*(pcb.FromMM(value) for value in xy))


def xy(position):
    return tuple(pcb.ToMM(value) for value in (position.x, position.y))


def uid(item):
    return item.m_Uuid.AsString()


def assign_uuid(item, name):
    item.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL, "phoenix/eth-mdc-ac1-u513-server/" + name))))


def tracks(board, net, layer, points, name):
    for index, (start, end) in enumerate(zip(points, points[1:])):
        item = pcb.PCB_TRACK(board)
        assign_uuid(item, f"{name}/track/{index}")
        item.SetStart(point(start))
        item.SetEnd(point(end))
        item.SetLayer(layer)
        item.SetWidth(pcb.FromMM(.20))
        item.SetNetCode(board.FindNet(net).GetNetCode())
        board.Add(item)


def replace(board, by_uuid, uuids, points, name, window):
    old = [by_uuid[key] for key in uuids]
    net = old[0].GetNetname()
    layer = old[0].GetLayer()
    assert points[0] == xy(old[0].GetStart()) and points[-1] == xy(old[-1].GetEnd())
    xmin, ymin, xmax, ymax = window
    # The outer junctions of the replaced chain are held fixed.
    for x, y in [*points, *(xy(pos) for t in old for pos in (t.GetStart(), t.GetEnd()))]:
        assert xmin <= x <= xmax and ymin <= y <= ymax
    for item in old:
        assert item.GetNetname() == net and item.GetLayer() == layer
        assert item.GetWidth() == pcb.FromMM(.20)
        board.Remove(item)
    tracks(board, net, layer, points, name)


def drc(cli, path):
    output = path.with_suffix(".native.json")
    subprocess.run([cli, "pcb", "drc", "--format", "json", "-o", str(output), str(path)],
                   check=True)
    return json.loads(output.read_text())


def signatures(rows):
    return {(
        row["type"], row["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in row["items"]
        ))
    ) for row in rows}


def net_counts(report):
    counts = Counter()
    for opening in report["unconnected_items"]:
        nets = {
            match for item in opening["items"]
            for match in re.findall(r"\[([^\[\]]+)\]", item["description"])
        }
        assert len(nets) == 1, opening
        counts[nets.pop()] += 1
    return counts


def reference_records(path):
    zones = re.findall(r"^\t\(zone\b.*?^\t\)\n", path.read_text(), re.M | re.S)
    references = {
        layer: sorted(zone for zone in zones if '(net "GND")' in zone and
                      f'(filled_polygon\n\t\t\t(layer "{layer}")' in zone)
        for layer in ("In1.Cu", "In4.Cu")
    }
    assert all(references.values())
    return references


def pad(board, key):
    ref, number = key.split(".")
    return board.FindFootprintByReference(ref).FindPadByNumber(number)


def continuity(board, pairs):
    board.BuildConnectivity()
    connected = board.GetConnectivity()
    fails = []
    cached = {}
    for first, second in pairs:
        if first not in cached:
            cached[first] = {uid(item) for item in connected.GetConnectedItems(pad(board, first))}
        if uid(pad(board, second)) not in cached[first]:
            fails.append([first, second])
    return fails


def certificate(board):
    """Fixed copper encloses a rectangle around PHY pin 13 on the front."""
    fixed = {key: pad(board, key) for key in ("U5.12", "U5.13", "U5.14", "U5.41")}
    shapes = {key: (xy(item.GetPosition()), xy(item.GetSize())) for key, item in fixed.items()}
    assert shapes == {
        "U5.12": ((65.4, 32.4), (.6, .2)),
        "U5.13": ((65.4, 32.0), (.6, .2)),
        "U5.14": ((65.4, 31.6), (.6, .2)),
        "U5.41": ((63.0, 31.0), (3.6, 3.6)),
    }
    assert all(item.GetShape() == pcb.PAD_SHAPE_RECT for item in fixed.values())
    wall = next(item for item in board.GetTracks() if uid(item) == WALL)
    assert xy(wall.GetStart()) == (66.05, 32.375) and xy(wall.GetEnd()) == (66.05, 31.625)
    assert wall.GetLayer() == pcb.F_Cu and wall.GetWidth() == pcb.FromMM(.2)
    assert wall.GetNetname() == "PHY_RESET_N"
    return {
        "enclosed_rectangle_mm": [65.0, 31.8, 65.75, 32.2],
        "pad_uuids": {key: uid(item) for key, item in fixed.items()},
        "fixed_reset_uuid": WALL,
        "max_distance_to_foreign_copper_on_rectangle_sides_mm": {
            "left_U5.41": .2,
            "right_reset": .2,
            "lower_U5.14": round((.1**2 + .1**2)**.5, 6),
            "upper_U5.12": round((.1**2 + .1**2)**.5, 6),
        },
        "required_distance_track_centre_mm": .3,
        "max_distance_to_nearest_foreign_pad_inside_mm": round((.1**2 + .3**2)**.5, 6),
        "required_distance_via_centre_mm": .425,
    }


TRIALS = ("txd3_retreat", "reset_retreat", "front_coupled", "pth_coupled")


def make_coupon(parent, name):
    board = pcb.LoadBoard(str(parent))
    by_uuid = {uid(item): item for item in board.GetTracks()}
    if name != "reset_retreat":
        replace(board, by_uuid, TXD3, [(36.3, 24.05), (36.1, 24.25), (36.1, 24.85), (36.05, 24.9),
                             (36.05, 24.95)], name + "/txd3", (36, 24, 39, 27))
    if name != "txd3_retreat":
        replace(board, by_uuid, RESET, [(65.4, 32.4), (65.85, 32.4), (65.875, 32.425),
                               (65.9, 32.4), (66.0, 32.4)],
                name + "/reset", (64, 30, 66, 33))
    if name in ("front_coupled", "pth_coupled"):
        end = (65.9, 32.0) if name == "front_coupled" else (65.775, 32.0)
        tracks(board, "ETH_MDC", pcb.F_Cu, [(65.4, 32.0), end], name)
        if name == "pth_coupled":
            via = pcb.PCB_VIA(board)
            assign_uuid(via, name + "/via")
            via.SetPosition(point(end))
            via.SetWidth(pcb.FromMM(.45))
            via.SetDrill(pcb.FromMM(.20))
            via.SetViaType(pcb.VIATYPE_THROUGH)
            via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
            via.SetNetCode(board.FindNet("ETH_MDC").GetNetCode())
            board.Add(via)
    path = parent.with_name(name + ".kicad_pcb")
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(parent.with_suffix(suffix), path.with_suffix(suffix))
    if name == "pth_coupled":
        pcb.ZONE_FILLER(board).Fill(board.Zones())
    pcb.SaveBoard(str(path), board)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path, help="parent in a private project copy with libraries")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cli", default="kicad-cli")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    assert hashlib.sha256(args.board.read_bytes()).hexdigest() == manifest["sha256"] == BASE_HASH
    pairs = manifest["verified_pairs"]
    assert ["C515.1", "R514.2"] in pairs or ["R514.2", "C515.1"] in pairs
    baseline = drc(args.cli, args.board)
    assert len(baseline["unconnected_items"]) == manifest["remaining_minimum_joins"]
    assert dict(Counter(row["type"] for row in baseline["violations"])) == manifest["drc_counts"]
    base_signatures = signatures(baseline["violations"])
    base_open_nets = net_counts(baseline)
    assert len(base_open_nets) == manifest["open_nets"] and base_open_nets["ETH_MDC"] == 1
    base_references = reference_records(args.board)
    archived = json.loads(args.board.with_name("drc.json").read_text())
    assert signatures(archived["violations"]) == base_signatures
    assert net_counts(archived) == base_open_nets
    result = {"sha256": BASE_HASH, "kicad": pcb.Version(), "before": {
        "apertures": sum(base_open_nets.values()), "open_nets": len(base_open_nets),
        "drc": manifest["drc_counts"], "pairs": len(pairs),
        "archived_drc_signatures_match": True
    }, "phy_geometry": certificate(pcb.LoadBoard(str(args.board))), "trials": {}}

    for name in TRIALS:
        path = args.board.with_name(name + ".kicad_pcb")
        subprocess.run([sys.executable, __file__, "--make", str(args.board), name], check=True)
        checks = json.loads(subprocess.check_output(
            [sys.executable, __file__, "--check", str(path), str(args.manifest)], text=True
        ))
        observed = drc(args.cli, path)
        violations = signatures(observed["violations"])
        opened_nets = net_counts(observed)
        candidate_references = reference_records(path)
        result["trials"][name] = {
            "introduced_drc": sorted(violations - base_signatures),
            "removed_drc": sorted(base_signatures - violations),
            "apertures": len(observed["unconnected_items"]),
            "open_nets": len(opened_nets),
            "openings_changed_by_net": {
                net: opened_nets[net] - base_open_nets[net]
                for net in sorted(opened_nets.keys() | base_open_nets.keys())
                if opened_nets[net] != base_open_nets[net]
            },
            "reference_zones_byte_identical": {
                layer: candidate_references[layer] == base_references[layer]
                for layer in base_references
            },
            **checks,
        }
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--make"]:
        make_coupon(Path(sys.argv[2]), sys.argv[3])
    elif sys.argv[1:2] == ["--check"]:
        board = pcb.LoadBoard(sys.argv[2])
        pairs = json.loads(Path(sys.argv[3]).read_text())["verified_pairs"]
        print(json.dumps({
            "prior_pair_failures": continuity(board, pairs),
            "mdc_connected": not continuity(board, [("U1.AC1", "U5.13")]),
        }))
    else:
        main()
