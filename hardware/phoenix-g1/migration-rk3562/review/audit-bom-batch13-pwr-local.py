#!/usr/bin/env python3
"""Emit a read-only BOM reconciliation for the checkpoint. Requires KiCad Python."""
import collections
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew


REVIEW = Path(__file__).resolve().parent
EXPERIMENTS = REVIEW.parent / "experiments"
LAYOUT = EXPERIMENTS / "phy-power-parallel"
NETLIST = LAYOUT / "runs/schematic-mdio/netlist.xml"


def read_json(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_checkpoint(name):
    checkpoint = read_json(LAYOUT / (name + ".json"))
    path = LAYOUT / checkpoint["board"]
    assert digest(path) == checkpoint["sha256"]
    return pcbnew.LoadBoard(str(path)), checkpoint["sha256"]


def index_footprints(board):
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    assert len(footprints) == len(list(board.GetFootprints()))
    return footprints


def field(fp, name):
    try:
        return fp.GetFieldText(name)
    except KeyError:
        return ""


def identity(fp):
    return fp.GetValue(), fp.GetFPIDAsString(), fp.GetAttributes(), field(fp, "LCSC Part")


def pads(fp):
    return sorted(
        (pad.GetNumber(), tuple(pad.GetFPRelativePosition()), tuple(pad.GetSize()),
         pad.GetShape(), pad.GetAttribute(), tuple(pad.GetLayerSet().Seq()))
        for pad in fp.Pads()
    )


def named_net(net):
    return "" if net.startswith("unconnected-") else net


def main():
    board, board_sha = load_checkpoint("layout-batch13-pwr-local")
    parent, parent_sha = load_checkpoint("layout-batch13")
    current = index_footprints(board)
    previous = index_footprints(parent)
    assert current.keys() == previous.keys()
    assert all(identity(fp) == identity(previous[ref]) for ref, fp in current.items())
    assert all(pads(fp) == pads(previous[ref]) for ref, fp in current.items())
    moved = sorted(ref for ref, fp in current.items() if fp.GetPosition() != previous[ref].GetPosition())

    doc = ET.parse(NETLIST)
    parts = {c.get("ref"): c for c in doc.findall("./components/comp")}
    assert len(parts) == len(doc.findall("./components/comp"))
    nets = {(node.get("ref"), node.get("pin")): net.get("name")
            for net in doc.findall("./nets/net") for node in net.findall("node")}
    board_only = sorted(current.keys() - parts.keys())
    schema_only = sorted(parts.keys() - current.keys())
    assert board_only == ["H8101", "H8102", "H8103", "H8104", "H8105"]
    assert schema_only == ["DS1"]

    groups = collections.defaultdict(list)
    no_mpn = []
    bare_pads = []
    pad_keys = set()
    physical_pad_count = 0
    differences = {}
    confirmed_aliases = {}
    library_root = EXPERIMENTS / "emmc-system/system/kicad"
    for ref, component in sorted(parts.items()):
        fp = current.get(ref)
        schematic_id = component.findtext("footprint") or ""
        fields = {f.get("name"): f.text for f in component.findall("./fields/field")}
        properties = {p.get("name") for p in component.findall("property")}
        imported = re.fullmatch(r"Import_(C[0-9]+):.+", schematic_id)
        part = fields.get("JLCPCB") or fields.get("LCSC Part") or (imported[1] if imported else None)
        if fp:
            physical_pad_count += len(list(fp.Pads()))
            for pad in fp.Pads():
                key = ref, pad.GetNumber()
                if pad.GetNumber():
                    pad_keys.add(key)
                assert named_net(pad.GetNetname()) == named_net(nets.get(key, "")), key
            pcb_id = fp.GetFPIDAsString()
            mismatch = {}
            for name, schematic, fitted in (
                ("value", component.findtext("value"), fp.GetValue()),
                ("footprint", schematic_id, pcb_id),
            ):
                if schematic != fitted:
                    mismatch[name] = [schematic, fitted]
            embedded_code = field(fp, "LCSC Part")
            if embedded_code and embedded_code != part:
                mismatch["LCSC Part"] = [part, embedded_code]
            if mismatch:
                differences[ref] = mismatch
            if pcb_id != schematic_id and ":" not in pcb_id and schematic_id.endswith(":" + pcb_id):
                lib, item = schematic_id.split(":")
                sample = pcbnew.FootprintLoad(str(library_root / (lib + ".pretty")), item)
                assert sample, ref
                scratch = pcbnew.BOARD()
                scratch.Add(sample)
                if fp.IsFlipped():
                    sample.Flip(sample.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
                assert pads(fp) == pads(sample), ref
                confirmed_aliases[ref] = len(list(fp.Pads()))
        assert "dnp" not in properties
        if "exclude_from_bom" in properties:
            assert fp and fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM
            bare_pads.append(ref)
        elif part and fields.get("MPN") not in ("UNQUALIFIED", None):
            groups[(part, fields["MPN"])].append(ref)
        else:
            no_mpn.append(ref)
    missing_pins = sorted((ref, pin, nets[ref, pin]) for ref, pin in nets.keys() - pad_keys)
    assert len(missing_pins) == 13 and {ref for ref, _, _ in missing_pins} == {"DS1"}
    assert len({code for code, _ in groups}) == len(groups)
    count_with_code = sum(len(refs) for refs in groups.values())
    assert count_with_code + len(no_mpn) + len(bare_pads) == len(parts)

    selector_path = EXPERIMENTS / "usb-current-selector/phy-joint.kicad_pcb"
    selector = pcbnew.LoadBoard(str(selector_path))
    option = index_footprints(selector)
    assert current.keys() <= option.keys()
    links = {ref: {"value": option[ref].GetValue(), "dnp": bool(option[ref].GetAttributes() & pcbnew.FP_DNP)}
             for ref in sorted(option.keys() - current.keys())}
    assert links == {"R1104": {"value": "0R", "dnp": False},
                     "R1105": {"value": "0R", "dnp": True}}

    print(json.dumps({
        "board_sha256": board_sha, "parent_sha256": parent_sha, "netlist_sha256": digest(NETLIST),
        "board_footprints": len(current), "schematic_components": len(parts), "moved": moved,
        "matching_numbered_pad_ids": len(pad_keys), "common_pad_instances": physical_pad_count,
        "board_only": board_only, "schematic_only": schema_only, "schema_pins_without_pad": missing_pins,
        "excluded_from_bom": bare_pads, "missing_mpn": no_mpn, "field_differences": differences,
        "library_aliases_verified_pads": confirmed_aliases, "selector_links": links,
        "coded_references_including_display": count_with_code,
        "groups": [{"code": code, "mpn": mpn, "qty": len(refs), "references": refs}
                   for (code, mpn), refs in sorted(groups.items())],
    }, indent=2))


if __name__ == "__main__":
    main()
