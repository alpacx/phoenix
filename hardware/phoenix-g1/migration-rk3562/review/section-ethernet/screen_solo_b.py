"""Inventory SOLO-B and compare launch models without editing the board."""
import json
import math
from pathlib import Path
import sys

from historical import digest, entries, field, inventory, number, read_board
from screen_pair_a import ENDPOINTS, INTERFACES
from screen_resume import PARENT, inside, screen, xy_records

WINDOW = (35, 23.8, 74, 40)
NETS = {"PHY_RESET_N", "ETH_RESET_GPIO_N", "ETH_MDC", "ETH_MDIO", "+3V3_PHY"}
OTHER_LAUNCHES = ("U5.1", "U5.4", "U5.6", "U5.9", "U5.15", "U5.22", "U5.39")


def main(path):
    if digest(path) != PARENT:
        raise ValueError("Unexpected parent PCB")
    board = read_board(path)
    records = xy_records(board)
    _, copper, holes, _ = inventory(board)
    footprints = {}
    for footprint in entries(board, "footprint"):
        reference = next(item[2] for item in entries(footprint, "property")
                         if item[1] == "Reference")
        if reference in {"R514", "R515"}:
            footprints[reference] = {
                "uuid": field(footprint, "uuid")[0],
                "pose_mm_deg": number(footprint, "at"),
                "layer": field(footprint, "layer")[0],
            }
    pads = {record["pad"]: dict(record, uuid=uuid) for uuid, record in records.items()
            if record["kind"] == "pad"}
    tracks = {field(item, "uuid")[0]: number(item, "width")[0]
              for item in entries(board, "segment")}
    vias = {field(item, "uuid")[0]: (number(item, "size")[0], number(item, "drill")[0])
            for item in entries(board, "via")}
    omitted = {pads[f"{ref}.{pin}"]["uuid"] for ref in footprints for pin in (1, 2)}
    for _, _, _, _, _, uuid, distance in copper:
        record = records[uuid]
        if record["kind"] not in {"segment", "via"} or record["net"] not in NETS:
            continue
        if any(record["net"] == pads[name]["net"] and
               ("*.Cu" in record["layer"] or set(record["layer"]) & set(pads[name]["layer"]))
               and distance(pads[name]["xy_mm"]) <= 0
               for name in ("R514.1", "R514.2", "R515.1", "R515.2")):
            omitted.add(uuid)
    passive_geometry = {}
    for reference in footprints:
        for pin in (1, 2):
            name = f"{reference}.{pin}"
            pad = pads[name]
            outline = next(item[6] for item in copper if item[5] == pad["uuid"])
            distance, uuid = min((outline(xy) - radius, uuid) for xy, radius, uuid in holes)
            gap, ground = min((math.dist(pad["xy_mm"], xy), uuid)
                              for xy, _, uuid in holes if records[uuid]["net"] == "GND")
            passive_geometry[name] = {
                "closest_modeled_drill": dict(records[uuid], uuid=uuid,
                                              modeled_edge_gap_mm=distance),
                "closest_ground_via": dict(records[ground], uuid=ground,
                                           center_distance_mm=gap),
            }
    trials = {}
    for name in (*ENDPOINTS, *OTHER_LAUNCHES):
        pad = pads[name]
        x, y = pad["xy_mm"]
        window = ENDPOINTS.get(name, (x - 0.75, y - 0.65, x + 0.75, y + 0.65))
        trials[name] = {}
        for label, omissions in (("fixed", set()), ("passives_and_center_contacts_omitted", omitted)):
            result = screen(dict(pad, xy=pad["xy_mm"]),
                            [item for item in copper if item[5] not in omissions],
                            [item for item in holes if item[2] not in omissions],
                            window, 0.01, tracks)
            trials[name][label] = dict(result, window_mm=window)
    interface = {}
    for uuid, record in sorted(records.items()):
        if record["kind"] == "pad" or record["net"] not in NETS:
            continue
        if not any(inside(xy, WINDOW) for xy in record["xy_mm"]):
            continue
        shape = ({"width_mm": tracks[uuid]} if uuid in tracks else
                 dict(zip(("diameter_mm", "drill_mm"), vias[uuid])))
        interface[uuid] = dict(record, **shape)
    frontier = {uuid for pair in trials.values() for result in pair.values()
                for uuid in result["frontier_uuids"]}
    frontier.update(result["best_sampled_pth"]["limiting_uuid"]
                    for pair in trials.values() for result in pair.values()
                    if result["best_sampled_pth"])
    print(json.dumps(dict(parent_sha256=PARENT, study_window_mm=WINDOW,
                          footprints=footprints, passive_geometry=passive_geometry,
                          omitted_only_in_model={uuid: records[uuid] for uuid in sorted(omitted)},
                          pads={name: pads[name] for name in sorted(
                              set(ENDPOINTS) | INTERFACES | set(OTHER_LAUNCHES))},
                          interface=interface, limiting_objects={
                              uuid: records[uuid] for uuid in sorted(frontier)},
                          trials=trials), indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
