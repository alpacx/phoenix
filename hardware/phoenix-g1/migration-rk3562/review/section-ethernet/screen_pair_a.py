"""Read-only preflight for the complete MDC/MDIO hypothesis on the pinned parent."""
import json
from pathlib import Path
import sys

from historical import digest, entries, field, inventory, number, read_board
from screen_resume import PARENT, screen, xy_records

ETHERNET = (35, 23.8, 68, 40)
UART_U1 = (47.8, 22.2, 51, 25.2)
UART_J3 = (67.7, 0.5, 70.5, 5.4)
LIMITERS = (
    "d07609f3-aed3-43c6-b085-263dfb28f009",
    "bd629004-f2e3-4a6a-abe2-7a2f0c389f47",
)
ENDPOINTS = {
    "U1.AC1": (36, 24, 39, 27),
    "U1.AC2": (36, 24, 39, 27),
    "U5.13": (64, 30, 66.3, 33),
    "U5.14": (64, 30, 66.3, 33),
}
PHY_CHECKS = {"U5.22", "U5.25", "U5.26", "U5.39"}
INTERFACES = {
    "U5.39", "R513.1", "R513.2", "U5.12", "R515.1", "R515.2",
    "R514.1", "R514.2", "C515.1", "U1.Y25", "U1.Y26", "U1.T2",
}


def main(path):
    assert digest(path) == PARENT
    board = read_board(path)
    records = xy_records(board)
    _, copper, holes, _ = inventory(board)
    pads = {record["pad"]: dict(record, uuid=uuid) for uuid, record in records.items()
            if record["kind"] == "pad"}
    widths = {field(item, "uuid")[0]: number(item, "width")[0]
              for item in entries(board, "segment")}
    reports = {}
    windows = dict(ENDPOINTS)
    for name in sorted(PHY_CHECKS):
        x, y = pads[name]["xy_mm"]
        windows[name] = (x - 1, y - 0.75, x + 1, y + 0.75)
    for name, window in windows.items():
        pad = pads[name]
        result = screen(dict(pad, xy=pad["xy_mm"]), copper, holes, window, 0.01, widths)
        reports[name] = dict(
            window_mm=window, reachable_front_samples=result["reachable"],
            boundary_front_samples=result["boundary_samples"],
            frontier_objects={uuid: records[uuid] for uuid in result["frontier_uuids"]},
        )

    reset_outside = {}
    for uuid, record in records.items():
        if record["net"] == "PHY_RESET_N" and uuid in widths:
            right_edge = max(x for x, _ in record["xy_mm"]) + widths[uuid] / 2
            if right_edge > ETHERNET[2]:
                reset_outside[uuid] = dict(record, width_mm=widths[uuid],
                                           right_edge_mm=round(right_edge, 6))

    overlap = (max(ETHERNET[0], UART_U1[0]), max(ETHERNET[1], UART_U1[1]),
               min(ETHERNET[2], UART_U1[2]), min(ETHERNET[3], UART_U1[3]))
    print(json.dumps({
        "parent_sha256": PARENT,
        "ethernet_proposal_mm": ETHERNET,
        "published_uart_u1_mm": UART_U1,
        "published_uart_j3_mm": UART_J3,
        "u1_overlap_mm": overlap,
        "u1_overlap_area_mm2": round((overlap[2] - overlap[0]) * (overlap[3] - overlap[1]), 6),
        "nominal_pth_diameter_mm": 0.45,
        "nominal_pth_drill_mm": 0.20,
        "copper_projection_radius_mm_excluding_antipad": 0.225,
        "pads": {name: pads[name] for name in sorted(INTERFACES | windows.keys())},
        "terminal_tracks": {uuid: dict(records[uuid], width_mm=widths[uuid]) for uuid in LIMITERS},
        "reset_tracks_exceeding_east_boundary": reset_outside,
        "fixed_front_screen_10um": reports,
    }, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
