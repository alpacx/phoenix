"""Audit the immutable parent, private refill and USB-selector replay."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

import pcbnew

root = Path(sys.argv[1])
layout = root / "hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel"
sys.path.insert(0, str(layout.parent / "usb-current-selector"))
from verify_layout_delta import check_connectivity, records, write_combined_layout


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signatures(rows):
    return Counter(
        (row["type"], row["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"]) for item in row["items"]
        ))) for row in rows
    )


def network(row):
    return re.search(r"\[([^]]+)\]", row["items"][0]["description"])[1]


def group(net):
    if net.startswith("ETH_MDI") and net != "ETH_MDIO":
        return net[:-2]
    if net == "CHASSIS":
        return "CHASSIS J2"
    if net in ("ETH_MDC", "ETH_MDIO"):
        return "MDC/MDIO"
    if net in ("PHY_RXD0", "PHY_RXDV_CRS"):
        return "RGMII RX e strap"
    if net.startswith(("ETH_RX", "PHY_RX")):
        return "RGMII RX"
    if net.startswith(("ETH_TX", "PHY_TX")):
        return "RGMII TX"
    if net == "ETH_RESET_GPIO_N":
        return "Reset"
    if net == "PHY_RSET":
        return "Polarizzazione RSET"
    raise ValueError(net)


def load(path):
    board = pcbnew.LoadBoard(str(path))
    board.BuildConnectivity()
    return board


def verify(board, pairs):
    cache = {}
    for first, second in pairs:
        first_ref, first_number = first.split(".")
        second_ref, second_number = second.split(".")
        if first not in cache:
            source = board.FindFootprintByReference(first_ref).FindPadByNumber(first_number)
            cache[first] = {obj.m_Uuid.AsString()
                            for obj in board.GetConnectivity().GetConnectedItems(source)}
        target = board.FindFootprintByReference(second_ref).FindPadByNumber(second_number)
        assert target.m_Uuid.AsString() in cache[first], (first, second)


def zones(text):
    return sorted(re.findall(r"^\t\(zone\b.*?^\t\)\n", text, re.M | re.S))


manifest = read(layout / "layout-c1612-r1503.json")
source = layout / manifest["board"]
parent_path = root / "phy-joint.kicad_pcb"
refill_path = root / "refill/phy-joint.kicad_pcb"
usb_path = root / "usb/phy-joint.kicad_pcb"
assert digest(source) == digest(parent_path) == manifest["sha256"]
if "--prepare-usb" in sys.argv:
    original = read(layout / "layout-pmic-image-c468.json")
    selector = layout.parent / "usb-current-selector"
    selector_board = selector / "phy-joint.kicad_pcb"
    assert digest(layout / original["board"]) == original["sha256"]
    assert digest(selector_board) == read(selector / "verification.json")["pcb_sha256"]
    write_combined_layout(layout / original["board"], parent_path, selector_board, usb_path)
    sys.exit()

published = read(layout / manifest["drc"])
fresh = read(root / "baseline-fresh.json")
refill = read(root / "refill/drc.json")
usb = read(root / "usb/drc.json")
drc = signatures(published["violations"])
assert sum(drc.values()) == 121
opens = Counter(map(network, fresh["unconnected_items"]))
assert sum(opens.values()) == 287 and len(opens) == 189
for report in (fresh, refill, usb):
    assert signatures(report["violations"]) == drc
    assert Counter(map(network, report["unconnected_items"])) == opens
assert Counter(map(network, published["unconnected_items"])) == opens
parent_text = parent_path.read_text()
refill_text = refill_path.read_text()
assert records(parent_text) == records(refill_text)
assert zones(parent_text) and zones(parent_text) == zones(refill_text)

added = read(layout / manifest["verification"])["new_pad_pair_checks"]
pairs = [pair for pair in manifest["verified_pairs"] if pair not in added]
assert len(pairs) == 917 and len(added) == 4
local_checks = [
    ("U5.36", "Y501.1"), ("U5.36", "C520.1"),
    ("U5.37", "Y501.3"), ("U5.37", "C521.1"),
    ("U5.12", "R515.2"), ("U5.41", "C520.2"), ("U5.41", "C521.2"),
    ("U5.30", "L501.1"), ("L501.2", "U5.38"), ("L501.2", "U5.3"),
    ("R530.2", "U5.11"), ("R514.2", "C515.1"), ("R530.2", "U5.40"),
    ("U5.32", "R527.1"), ("U5.33", "R528.1"), ("U5.34", "R529.1"),
    ("J2.P1", "C531.1"),
]
parent = load(parent_path)
verify(parent, pairs + added + local_checks)
verify(load(refill_path), pairs + added + local_checks)
combined = load(usb_path)
check_connectivity(combined, pairs)
verify(combined, added + local_checks)

groups = {}
for row in fresh["unconnected_items"]:
    net = network(row)
    if net.startswith(("ETH_", "PHY_")) or net == "CHASSIS":
        groups.setdefault(group(net), []).append({"net": net, "objects": row["items"]})

# Pads associated with local PHY circuitry and the jack, including shared nets.
local = {"U5", "J2", "U22", "U23", "Y501"}
for fp in parent.GetFootprints():
    ref = fp.GetReference()
    if re.fullmatch(r"[CRL]5\d{2}", ref):
        local.add(ref)
refs = local | {"U1"}
pads = {}
for fp in parent.GetFootprints():
    ref = fp.GetReference()
    if ref not in refs:
        continue
    for pad in fp.Pads():
        net = pad.GetNetname()
        if ref not in local and not net.startswith(("ETH_", "PHY_")):
            continue
        uuid = pad.m_Uuid.AsString()
        pads[uuid] = {"pad": f"{ref}.{pad.GetNumber()}", "net": net,
                      "xy_mm": [pcbnew.ToMM(value) for value in pad.GetPosition()],
                      "layers": list(pad.GetLayerSet().Seq())}

print(json.dumps({
    "parent_sha256": digest(parent_path),
    "private_refill_sha256": digest(refill_path),
    "usb_selector_replay_sha256": digest(usb_path),
    "drc_signatures_by_uuid_xy": sum(drc.values()),
    "changed_open_signatures_vs_archived": sum((
        signatures(fresh["unconnected_items"]) - signatures(published["unconnected_items"])
    ).values()),
    "open_joins": sum(opens.values()),
    "open_nets": len(opens),
    "historical_pad_pairs": len(pairs),
    "c1612_r1503_pad_pairs": len(added),
    "usb_selector_checks": 4,
    "local_pad_pair_checks": local_checks,
    "private_refill_unchanged_zone_records": len(zones(parent_text)),
    "open_groups": dict(sorted(groups.items())),
    "local_pads_by_uuid": dict(sorted(pads.items())),
}, indent=2))
