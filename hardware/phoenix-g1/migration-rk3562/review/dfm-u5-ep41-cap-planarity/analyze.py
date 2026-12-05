"""Reproduce the EP41 CAM measurements and signed cap-height sweep."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from math import hypot, pi
from pathlib import Path
import re


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def flashes(path, x, y):
    apertures = {}
    selected = None
    target = f"X{round(x * 1e6)}Y{-round(y * 1e6)}D03*"
    found = []
    for line in path.read_text().splitlines():
        if match := re.fullmatch(r"%ADD(\d+)(.*?)\*%", line):
            apertures[match[1]] = match[2]
        elif match := re.fullmatch(r"D(\d+)\*", line):
            selected = match[1]
        elif line == target:
            found.append(apertures[selected])
    return found


def signatures(report, key):
    return Counter(
        (finding["type"], finding["severity"],
         tuple(sorted((item["uuid"], round(item["pos"]["x"], 6),
                       round(item["pos"]["y"], 6)) for item in finding["items"])))
        for finding in report[key]
    )


def opens_by_net(report):
    counts = Counter()
    for finding in report["unconnected_items"]:
        nets = {re.search(r"\[([^\]]+)\]", item["description"])[1]
                for item in finding["items"]}
        assert len(nets) == 1
        counts[nets.pop()] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cam", type=Path)
    parser.add_argument("drc", type=Path)
    parser.add_argument("usb", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
    manifest = root / "layout-eth-cfg-ext-lcsc.json"
    checkpoint = load(manifest)
    board = root / checkpoint["board"]
    parent = load(root / checkpoint["parent_checkpoint"])
    assert digest(board) == checkpoint["sha256"]
    assert digest(root / parent["board"]) == checkpoint["parent_sha256"] == parent["sha256"]

    pad, via = (63.0, 31.0), (63.7, 31.0)
    square = ["R,3.600000X3.600000"]
    circle = ["C,0.550000"]
    front_copper = args.cam / "phy-joint-F_Cu.gtl"
    assert flashes(front_copper, *pad) == square
    assert flashes(front_copper, *via) == circle
    assert flashes(args.cam / "phy-joint-B_Cu.gbl", *via) == circle
    for name in ("phy-joint-F_Mask.gts", "phy-joint-F_Paste.gtp"):
        assert flashes(args.cam / name, *pad) == square
        assert flashes(args.cam / name, *via) == []
    drill = (args.cam / "phy-joint.drl").read_text()
    assert re.search(r"; #@! TA.AperFunction,Plated,PTH,ViaDrill\nT3C0\.300\n", drill)
    assert re.search(r"^X63\.7Y-31\.0$", re.search(r"^T3\n(.*?)(?=^T\d+\s*$|\Z)",
                                                     drill, re.M | re.S)[1], re.M)

    baseline = load(root / checkpoint["drc"])
    drc = load(args.drc)
    assert signatures(drc, "violations") == signatures(baseline, "violations")
    assert opens_by_net(drc) == opens_by_net(baseline)
    alternate_edges = signatures(drc, "unconnected_items") - signatures(baseline, "unconnected_items")
    usb = load(args.usb)
    assert usb == load(root / checkpoint["usb"])
    assert usb["layout_sha256"] == checkpoint["sha256"]

    area = 3.6 ** 2
    cap_area = pi * (0.55 / 2) ** 2
    hole_area = pi * (0.30 / 2) ** 2
    support = 100 * (area - cap_area) / area
    thicknesses = (80, 100, 120, 150)
    heights = (-30, -20, -15, -12, -10, -8, -5, 0, 5, 8, 10, 12, 15, 20, 30)
    assert support >= 98 and 10 * min(thicknesses) / 100 == 8

    with (args.output / "sweep.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("stencil_um", "cap_height_um", "nominal_volume_mm3",
                         "recess_retained_mm3", "protrusion_displaced_mm3",
                         "loss_percent_whole_aperture", "loss_percent_local",
                         "remaining_nominal_plane_area_percent"))
        for thickness in thicknesses:
            for height in heights:
                nominal = area * thickness / 1000
                affected = cap_area * abs(height) / 1000
                writer.writerow((thickness, height, f"{nominal:.9f}",
                                 f"{(affected if height < 0 else 0):.9f}",
                                 f"{(affected if height > 0 else 0):.9f}",
                                 f"{100 * affected / nominal:.6f}",
                                 f"{100 * abs(height) / thickness:.6f}",
                                 f"{(support if height else 100):.6f}"))

    summary = {
        "manifest_sha256": digest(manifest),
        "board_sha256": digest(board),
        "predecessor_sha256": parent["sha256"],
        "window_xy_mm": [60, 28, 66, 34],
        "pad": {"ref": "U5.41", "net": "GND", "center_mm": pad,
                "size_mm": [3.6, 3.6], "layers": ["F.Cu", "F.Mask", "F.Paste"],
                "aperture_area_mm2": area},
        "via": {"center_mm": via, "offset_from_pad_center_mm": hypot(via[0]-pad[0], via[1]-pad[1]),
                "outer_diameter_mm": 0.55, "pth_mm": 0.30, "radial_annulus_mm": 0.125,
                "cap_envelope_area_mm2": cap_area, "drill_area_mm2": hole_area,
                "min_land_edge_margin_mm": 0.825},
        "remaining_nominal_plane_percent": support,
        "max_local_volume_deviation_percent_assumed": 10,
        "cap_height_envelope_um": [-8, 8],
        "max_volume_loss_mm3_in_envelope": cap_area * 8 / 1000,
        "max_volume_loss_whole_aperture_percent_in_envelope": 100 * cap_area * 8 / (area * 80),
        "verification": {"kicad_version": drc["kicad_version"],
                         "drc_signatures_unchanged": len(drc["violations"]),
                         "open_joins": len(drc["unconnected_items"]), "open_nets": len(opens_by_net(drc)),
                         "alternate_ratsnest_edges": sum(alternate_edges.values()),
                         "layout_pairs": usb["validated_layout_pairs"],
                         "usb_pairs": usb["validated_selector_pairs"], "closed_joins": 0},
    }
    (args.output / "geometry.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
