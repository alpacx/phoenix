"""Export KiCad netlist and ERC, and reconcile every physical pad on the LCSC PCB."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parents[1]
EXPERIMENTS = MIGRATION / 'experiments'
LAYOUT = EXPERIMENTS / 'phy-power-parallel'
SEED = EXPERIMENTS / 'emmc-system/system/kicad'
MDIO = LAYOUT / 'runs/schematic-mdio/integrated'
U22_PROBE = LAYOUT / 'runs/u22-320-two-jack-pairs-transfer'
CLI = Path('/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli')
TOP = 'phoenix-g1.kicad_sch'
PAD_KINDS = {
    pcb.PAD_ATTRIB_SMD: 'smd', pcb.PAD_ATTRIB_PTH: 'pth',
    pcb.PAD_ATTRIB_NPTH: 'npth', pcb.PAD_ATTRIB_CONN: 'conn',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def norm(net):
    return '' if net.startswith('unconnected-') else net

def read_netlist(path):
    document = ET.parse(path)
    entries = document.findall('./components/comp')
    parts = {comp.get('ref'): comp for comp in entries}
    assert len(parts) == len(entries)
    nodes = {}
    groups = set()
    for net in document.findall('./nets/net'):
        name = net.get('name')
        rows = net.findall('node')
        assert name not in groups
        groups.add(name)
        if name.startswith('unconnected-'):
            assert len(rows) == 1, (name, rows)
        for node in rows:
            key = (node.get('ref'), node.get('pin'))
            assert key not in nodes, key
            nodes[key] = name
    # The absolute scratch path and run time are volatile XML header fields.
    header = document.find('./design')
    header.find('source').text = TOP
    header.find('date').text = ''
    return parts, nodes, hashlib.sha256(ET.tostring(document.getroot())).hexdigest(), groups

def erc_signatures(data):
    return Counter((sheet['path'], violation['type'], violation['severity'], tuple(sorted(
        (item['pos']['x'], item['pos']['y']) for item in violation['items']
    ))) for sheet in data['sheets'] for violation in sheet['violations'])

def erc_compact(data, nodes):
    report = []
    for sheet in data['sheets']:
        for entry in sheet['violations']:
            items = []
            for item in entry['items']:
                desc = item['description']
                pin = re.search(r'\bSymbol (\S+) Pin (\S+) \[', desc)
                item_copy = {'description': desc, 'position_mm': item['pos']}
                if pin:
                    item_copy['ref'], item_copy['pin'] = pin.groups()
                    item_copy['net'] = nodes.get(pin.groups(), '')
                items.append(item_copy)
            report.append({
                'sheet': sheet['path'], 'severity': entry['severity'], 'type': entry['type'],
                'description': entry['description'], 'items': items,
            })
    return sorted(report, key=lambda row: (row['sheet'], row['type'], str(row['items'])))

def stage(source, profile, cli):
    shutil.copytree(SEED, source, dirs_exist_ok=True)
    target = source / 'integrated'
    if profile != 'seed':
        for sheet in sorted(MDIO.glob('*.kicad_sch')):
            shutil.copyfile(sheet, target / sheet.name)
    if profile == 'mdio-u22':
        shutil.copyfile(U22_PROBE / 'ethernet-esd.kicad_sch', target / 'ethernet-esd.kicad_sch')
        shutil.copyfile(U22_PROBE / 'Phoenix_Ethernet_ESD.kicad_sym', source / 'Phoenix_Ethernet_ESD.kicad_sym')
    if profile == 'mdio-resolved':
        table = target / 'fp-lib-table'
        contents = table.read_text().rstrip()
        assert contents.endswith(')')
        extra = {
            'Phoenix_Compact': EXPERIMENTS / 'phy-compact-inductor/Phoenix_Compact.pretty',
            'Capacitor_SMD': cli.parents[1] / 'SharedSupport/footprints/Capacitor_SMD.pretty',
        }
        for name, path in extra.items():
            assert path.is_dir() and f'(name "{name}")' not in contents
            contents = contents[:-1] + f'\n  (lib (name "{name}") (type "KiCad") (uri "{path}") (options "") (descr ""))\n)'
        table.write_text(contents + '\n')
    return target / TOP

def net_gap(board_rows, parts, nodes):
    pads = {(row['ref'], row['pad']) for row in board_rows if row['ref'] in parts}
    electrical = sorted({(row['ref'], row['pad'], norm(nodes.get((row['ref'], row['pad']), '')),
                          norm(row['pcb_net'])) for row in board_rows if row['ref'] in parts
                         and norm(row['pcb_net']) != norm(nodes.get((row['ref'], row['pad']), ''))})
    missing = [{'ref': ref, 'pin': pin, 'net': name, 'named': bool(norm(name))}
               for (ref, pin), name in sorted(nodes.items()) if (ref, pin) not in pads]
    return electrical, missing

def write_inventory(path, rows, parts, nodes):
    fields = ['ref', 'pad', 'uuid', 'kind', 'x_mm', 'y_mm', 'pcb_net', 'schematic_net', 'result']
    with path.open('w', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fields, delimiter='\t', lineterminator='\n')
        writer.writeheader()
        for row in rows:
            key = (row['ref'], row['pad'])
            net = nodes.get(key, '')
            if key[0] not in parts:
                status = 'pcb_only_footprint'
            elif norm(row['pcb_net']) != norm(net):
                status = 'net_mismatch'
            elif key not in nodes:
                status = 'pad_without_schematic_node'
            elif row['pcb_net'] != net:
                status = 'kicad_synthetic_unconnected'
            else:
                status = 'matched'
            writer.writerow({**row, 'schematic_net': net, 'result': status})

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=lambda path: Path(path).resolve())
    parser.add_argument('--cli', default=CLI, type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    version = subprocess.check_output([str(args.cli), 'version'], text=True).strip()
    assert version == pcb.Version()
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    source_sha = sha(source)
    assert source_sha == checkpoint['sha256']
    copied = args.destination / source.name
    shutil.copyfile(source, copied)
    board = pcb.LoadBoard(str(copied))
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    assert len(fps) == len(list(board.GetFootprints()))
    rows = sorted([
        {'ref': ref, 'pad': pad.GetNumber(), 'uuid': pad.m_Uuid.AsString(),
         'kind': PAD_KINDS[pad.GetAttribute()], 'x_mm': pcb.ToMM(pad.GetPosition().x),
         'y_mm': pcb.ToMM(pad.GetPosition().y), 'pcb_net': pad.GetNetname()}
        for ref, footprint in fps.items() for pad in footprint.Pads()
    ], key=lambda row: (row['ref'], row['pad'], row['uuid']))

    by_profile, summary = {}, {}
    archive = json.loads((SEED.parent / 'review/integrated-erc.json').read_text())
    for name in ('seed', 'mdio', 'mdio-u22', 'mdio-resolved'):
        top = stage(args.destination / name, name, args.cli)
        xml = args.destination / f'{name}.xml'
        erc = args.destination / f'{name}-erc.json'
        subprocess.run([str(args.cli), 'sch', 'export', 'netlist', '--format', 'kicadxml',
                        '-o', str(xml), str(top)], check=True)
        run = subprocess.run([str(args.cli), 'sch', 'erc', '--format', 'json', '--units',
                              'mm', '--severity-all', '--exit-code-violations', '-o', str(erc), str(top)])
        data = json.loads(erc.read_text())
        parts, nodes, canonical_sha, groups = read_netlist(xml)
        electrical, _ = net_gap(rows, parts, nodes)
        by_profile[name] = (parts, nodes, data, groups)
        signature = erc_signatures(data)
        summary[name] = {
            'canonical_xml_sha256': canonical_sha, 'schema_parts': len(parts),
            'schema_nodes': len(nodes), 'schema_net_names_including_generated': len(groups),
            'pcb_pad_net_mismatches': electrical,
            'erc_returncode': run.returncode, 'erc_counts_by_type': dict(sorted(Counter(
                entry['type'] for s in data['sheets'] for entry in s['violations']
            ).items())), 'erc_added_count_vs_archived': sum((signature - erc_signatures(archive)).values()),
            'erc_removed_count_vs_archived': sum((erc_signatures(archive) - signature).values()),
        }
    parts, nodes, erc, groups = by_profile['mdio-resolved']
    assert nodes == by_profile['seed'][1] == by_profile['mdio'][1]
    variant_nodes = by_profile['mdio-u22'][1]
    schema_variant_delta = [(key, nodes.get(key), variant_nodes.get(key)) for key in
                            sorted(nodes.keys() | variant_nodes.keys()) if nodes.get(key) != variant_nodes.get(key)]
    assert [row[0] for row in schema_variant_delta] == [('U22', '6')]
    assert erc_signatures(erc) == erc_signatures(archive)
    electrical, missing = net_gap(rows, parts, nodes)
    assert not electrical
    comparator = args.destination / 'pad-reconciliation.tsv'
    write_inventory(comparator, rows, parts, nodes)
    attributes = []
    for ref in sorted(fps.keys() & parts.keys()):
        part, fp = parts[ref], fps[ref]
        values = {'value': fp.GetValue(), 'footprint': fp.GetFPIDAsString()}
        differences = {name: [part.findtext(name) or '', value] for name, value in values.items()
                       if (part.findtext(name) or '') != value}
        if differences:
            attributes.append({'ref': ref, 'differences': differences})
    old_parity = json.loads((LAYOUT / 'routed-schematic-parity.json').read_text())
    assert attributes == old_parity['attributes']
    numbered = {(row['ref'], row['pad']) for row in rows if row['ref'] in parts and row['pad']}
    by_key = defaultdict(list)
    for row in rows:
        by_key[(row['ref'], row['pad'])].append(row)
    no_node = [{'ref': ref, 'pad': pad, 'instances': [row['uuid'] for row in values],
                'kinds': [row['kind'] for row in values]}
               for (ref, pad), values in sorted(by_key.items()) if ref in parts and (ref, pad) not in nodes]
    generated = {(row['ref'], row['pad']) for row in rows if not row['pcb_net']
                 and nodes.get((row['ref'], row['pad']), '').startswith('unconnected-')}
    schema_nets = {name for name in groups if norm(name)}
    pcb_pad_nets = {row['pcb_net'] for row in rows if norm(row['pcb_net'])}
    pcb_catalog = {info.GetNetname() for _, info in board.GetNetsByNetcode().items()
                   if norm(info.GetNetname())}
    assert schema_nets == pcb_pad_nets == pcb_catalog
    assert all(not obj.GetNetname() or norm(obj.GetNetname()) in pcb_catalog
               for obj in [*board.GetTracks(), *board.Zones()])
    assert source_sha == sha(copied) == sha(source)
    report = {
        'kicad_version': version, 'pcb_sha256': source_sha,
        'selected_schema': 'mdio-resolved',
        'source_sheet_count': len(list(MDIO.glob('*.kicad_sch'))),
        'source_sheet_sha256': {sheet.name: sha(sheet) for sheet in sorted(MDIO.glob('*.kicad_sch'))},
        'project_settings_sha256': sha(SEED / 'integrated/phoenix-g1.kicad_pro'),
        'profiles': summary, 'u22_probe_delta': schema_variant_delta,
        'pcb_footprints': len(fps), 'pcb_physical_pad_instances': len(rows),
        'physical_pad_instances_on_common_refs': sum(row['ref'] in parts for row in rows),
        'logical_pad_ids_on_common_refs_including_unnumbered': len({k for k in by_key if k[0] in parts}),
        'logical_numbered_pad_ids_on_common_refs': len(numbered),
        'pad_net_mismatches': electrical, 'named_nets_matched': len(schema_nets),
        'named_schematic_nets': sorted(schema_nets),
        'synthetic_unconnected_logical_ids_equal_to_blank_on_pcb': len(generated),
        'pcb_pads_without_schematic_nodes_on_common_refs': no_node,
        'schematic_nodes_without_pads': missing,
        'schematic_only_refs': sorted(parts.keys() - fps.keys()),
        'pcb_only_refs': sorted(fps.keys() - parts.keys()),
        'attribute_differences_equal_to_routed_schematic_parity': attributes,
        'historical_pcb_sha256': old_parity['board_sha256'],
        'pad_reconciliation_sha256': sha(comparator),
        'erc_ignored_checks': sorted(check['key'] for check in erc['ignored_checks']),
        'erc_violations': erc_compact(erc, nodes),
        'unresolved_library_warnings': [
            row for row in erc_compact(by_profile['mdio'][2], nodes)
            if row['type'] == 'footprint_link_issues'
        ],
    }
    (args.destination / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')

if __name__ == '__main__':
    main()
