"""Reconcile KiCad's placement export with every footprint in the LCSC PCB."""
import argparse
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
LAYOUT = REVIEW.parents[1] / 'experiments/phy-power-parallel'
CLI = Path('/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli')
PROFILE_FLAGS = {
    'all': (),
    'smd': ('--smd-only',),
    'smd-front': ('--smd-only',),
    'smd-back': ('--smd-only',),
    'all-no-pth': ('--exclude-fp-th',),
    'smd-no-pth': ('--smd-only', '--exclude-fp-th'),
    'smd-no-dnp': ('--smd-only', '--exclude-dnp'),
    'smd-no-pth-no-dnp': ('--smd-only', '--exclude-fp-th', '--exclude-dnp'),
    'smd-bottom-negate-x': ('--smd-only', '--bottom-negate-x'),
    'smd-drill-origin': ('--smd-only', '--use-drill-file-origin'),
}
SIDE_FILTER = {'smd-front': 'front', 'smd-back': 'back'}
EXPORT_FIELDS = ['Ref', 'Val', 'Package', 'PosX', 'PosY', 'Rot', 'Side']
ATTRIBUTES = {
    'smd': pcb.FP_SMD,
    'through_hole': pcb.FP_THROUGH_HOLE,
    'exclude_from_pos': pcb.FP_EXCLUDE_FROM_POS_FILES,
    'exclude_from_bom': pcb.FP_EXCLUDE_FROM_BOM,
    'board_only': pcb.FP_BOARD_ONLY,
    'dnp': pcb.FP_DNP,
}
PAD_KINDS = {
    pcb.PAD_ATTRIB_SMD: 'smd',
    pcb.PAD_ATTRIB_PTH: 'pth',
    pcb.PAD_ATTRIB_NPTH: 'npth',
    pcb.PAD_ATTRIB_CONN: 'conn',
}
MICROMM = Decimal('0.000001')
ROUNDING_LIMIT = MICROMM / 2

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def mm(value):
    return Decimal(value) * MICROMM

def read_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as handle:
        reader = csv.DictReader(handle)
        assert reader.fieldnames == EXPORT_FIELDS, (path, reader.fieldnames)
        rows = list(reader)
    by_ref = {row['Ref']: row for row in rows}
    assert len(by_ref) == len(rows), f'Duplicate placement references in {path.name}'
    return by_ref

def footprint_data(footprint, outline):
    side = {pcb.F_Cu: 'top', pcb.B_Cu: 'bottom'}[footprint.GetLayer()]
    attrs = footprint.GetAttributes()
    flags = {name: bool(attrs & mask) for name, mask in ATTRIBUTES.items()}
    center = footprint.GetPosition()
    pad_counts = Counter(PAD_KINDS[pad.GetAttribute()] for pad in footprint.Pads())
    fields = {field.GetName(): field.GetText() for field in footprint.GetFields()}
    return {
        'uuid': footprint.m_Uuid.AsString(), 'side': side, 'layer': footprint.GetLayerName(),
        'anchor_x_mm': mm(center.x), 'anchor_y_mm': mm(center.y),
        'angle_deg': Decimal(str(footprint.GetOrientationDegrees())),
        'value': footprint.GetValue(), 'library_id': str(footprint.GetFPIDAsString()),
        'package': str(footprint.GetFPID().GetLibItemName()), 'lcsc_field': fields.get('LCSC Part', ''),
        'attr_mask': attrs, **flags,
        'pad_count_smd': pad_counts['smd'], 'pad_count_pth': pad_counts['pth'],
        'pad_count_npth': pad_counts['npth'], 'pad_count_conn': pad_counts['conn'],
        'anchor_inside_outline': outline.Collide(center, 0),
    }

def exclusion(profile, row):
    flags = PROFILE_FLAGS[profile]
    side = SIDE_FILTER.get(profile)
    if row['exclude_from_pos']:
        return 'exclude_from_pos'
    if '--smd-only' in flags and not row['smd']:
        return 'not_smd_attribute'
    if '--exclude-fp-th' in flags and row['pad_count_pth']:
        return 'pth_pads'
    if '--exclude-dnp' in flags and row['dnp']:
        return 'dnp'
    if side and row['side'] != {'front': 'top', 'back': 'bottom'}[side]:
        return 'other_side'
    return ''

def compare_rows(profile, board_rows, export_rows, aux):
    reasons = {ref: exclusion(profile, data) for ref, data in board_rows.items()}
    expected = {ref for ref, reason in reasons.items() if not reason}
    actual = set(export_rows)
    assert expected == actual, (profile, sorted(expected - actual), sorted(actual - expected))
    max_error = [Decimal(0), Decimal(0), Decimal(0)]
    for ref, row in export_rows.items():
        fp = board_rows[ref]
        assert [row['Val'], row['Package'], row['Side']] == [
            fp['value'], fp['package'], fp['side']
        ], (profile, ref, row)
        x, y = fp['anchor_x_mm'], -fp['anchor_y_mm']
        if '--use-drill-file-origin' in PROFILE_FLAGS[profile]:
            x -= aux[0]
            y += aux[1]
        if '--bottom-negate-x' in PROFILE_FLAGS[profile] and fp['side'] == 'bottom':
            x = -x
        expected = [x, y, fp['angle_deg']]
        for index, (field, value) in enumerate(zip(('PosX', 'PosY', 'Rot'), expected)):
            error = abs(Decimal(row[field]) - value)
            assert error <= ROUNDING_LIMIT, (profile, ref, field, row[field], value)
            max_error[index] = max(error, max_error[index])
    return {
        'exported': len(export_rows), 'sides': dict(sorted(Counter(
            row['Side'] for row in export_rows.values()).items()
        )), 'omitted_by_reason': dict(sorted(Counter(filter(None, reasons.values())).items())),
        'max_abs_delta_x_y_deg': [str(n) for n in max_error],
    }

def drill_pads(footprint):
    return sorted([
        {'number': pad.GetNumber(), 'net': pad.GetNetname(),
         'kind': PAD_KINDS[pad.GetAttribute()],
         'drill_xy_mm': [str(mm(v)) for v in pad.GetDrillSize()]}
        for pad in footprint.Pads() if pad.HasHole()
    ], key=lambda row: (row['kind'], row['number'], row['net'], row['drill_xy_mm']))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=lambda path: Path(path).resolve())
    parser.add_argument('--cli', default=CLI, type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    sha256 = digest(source)
    assert sha256 == checkpoint['sha256']
    version = subprocess.check_output([str(args.cli), 'version'], text=True).strip()
    assert version == pcb.Version(), (version, pcb.Version())

    source_dir = args.destination / 'source'
    source_dir.mkdir(exist_ok=True)
    copied = source_dir / source.name
    shutil.copyfile(source, copied)
    shutil.copyfile(source.with_suffix('.kicad_pro'), copied.with_suffix('.kicad_pro'))
    board = pcb.LoadBoard(str(copied))
    outline = pcb.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outline, False)
    native = {fp.GetReference(): fp for fp in board.GetFootprints()}
    assert len(native) == len(list(board.GetFootprints()))
    board_rows = {ref: footprint_data(fp, outline) for ref, fp in sorted(native.items())}
    origin = tuple(mm(value) for value in board.GetDesignSettings().GetAuxOrigin())

    exported, stats = {}, {}
    for profile, flags in PROFILE_FLAGS.items():
        path = args.destination / (profile + '.csv')
        side = SIDE_FILTER.get(profile, 'both')
        options = ['--format', 'csv', '--units', 'mm', '--side', side, *flags]
        subprocess.run([str(args.cli), 'pcb', 'export', 'pos', *options,
                        '--output', str(path), str(copied)], check=True)
        exported[profile] = read_csv(path)
        stats[profile] = {**compare_rows(profile, board_rows, exported[profile], origin),
                          'options': options, 'sha256': digest(path)}

    front, back = exported['smd-front'], exported['smd-back']
    assert not front.keys() & back.keys() and front | back == exported['smd']
    assert digest(source) == digest(copied) == sha256
    assert (args.destination / 'smd.csv').read_bytes() == (
        args.destination / 'smd-no-dnp.csv'
    ).read_bytes()

    pad_special = {}
    detail = args.destination / 'reconciliation.tsv'
    columns = ['ref', *next(iter(board_rows.values())), 'smd_exclusion', 'smd_no_pth_exclusion',
               'export_x_mm', 'export_y_mm', 'export_rot_deg', *PROFILE_FLAGS]
    with detail.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, columns, delimiter='\t', lineterminator='\n')
        writer.writeheader()
        for ref, data in board_rows.items():
            pos = exported['smd'].get(ref, {})
            writer.writerow({
                'ref': ref, **data, 'smd_exclusion': exclusion('smd', data),
                'smd_no_pth_exclusion': exclusion('smd-no-pth', data),
                'export_x_mm': pos.get('PosX', ''), 'export_y_mm': pos.get('PosY', ''),
                'export_rot_deg': pos.get('Rot', ''),
                **{profile: ref in rows for profile, rows in exported.items()},
            })
            if ref in exported['all'] and (data['pad_count_pth'] or data['pad_count_npth']):
                pad_special[ref] = drill_pads(native[ref])

    box = outline.BBox()
    report = {
        'pcb_sha256': sha256, 'kicad_version': version,
        'board_footprints': len(board_rows), 'board_sides': dict(sorted(Counter(
            row['side'] for row in board_rows.values()
        ).items())), 'footprint_flags': {name: sum(row[name] for row in board_rows.values())
                                        for name in ATTRIBUTES},
        'outline_bounds_xyxy_mm': [str(mm(n)) for n in (box.GetX(), box.GetY(), box.GetRight(), box.GetBottom())],
        'board_outline_count': outline.OutlineCount(),
        'anchors_outside_outline': [ref for ref, row in board_rows.items() if not row['anchor_inside_outline']],
        'drill_place_origin_xy_mm': [str(value) for value in origin],
        'excluded_by_pos_flag': [ref for ref, row in board_rows.items() if row['exclude_from_pos']],
        'all_minus_smd': sorted(exported['all'].keys() - exported['smd'].keys()),
        'smd_minus_smd_no_pth': sorted(exported['smd'].keys() - exported['smd-no-pth'].keys()),
        'exportable_footprint_drilled_pads': pad_special,
        'corrected_lcsc_fields': {ref: board_rows[ref]['lcsc_field'] for ref in ('U22', 'U23', 'U26')},
        'reconciliation_sha256': digest(detail), 'profiles': stats,
    }
    (args.destination / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')

if __name__ == '__main__':
    main()
