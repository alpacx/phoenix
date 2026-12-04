"""Audit actual KiCad STEP occurrences and locally matched footprint models."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parents[1]
HARDWARE = MIGRATION.parent
ROOT = HARDWARE.parents[1]
LAYOUT = MIGRATION / 'experiments/phy-power-parallel'
CLI = Path('/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli')
KICAD10_MODEL = '${KICAD10_3DMODEL_DIR}'
PROFILES = {'assembly': (), 'substitution': ('--subst-models',), 'body': ('--board-only',)}
CRITICAL = {
    'case': ('J1', 'J2', 'J2001', 'U25', 'H8103', 'H8104', 'H8105'),
    'daughterboard': ('J3', 'H8101', 'H8102', 'U4', 'U26', 'C434', 'C445'),
    'heat_spreader': ('U1', 'U2', 'U5', 'U4', 'U8001', 'L501', 'C511', 'C515',
                      'C2301', 'C2302', 'C2303', 'C2304', 'C2305', 'C2306', 'C2307', 'C2308'),
}
FOOTPRINT_WITNESSES = {
    'J3': ('Connector_Hirose_DF40', 'Hirose_DF40C-40DP-0.4V_2x20-1MP_P0.4mm'),
    'J2001': ('Connector_Coaxial', 'U.FL_Hirose_U.FL-R-SMT-1_Vertical'),
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def mm(value):
    return pcb.ToMM(value)

def bbox(box):
    return [mm(n) for n in (box.GetX(), box.GetY(), box.GetRight(), box.GetBottom())]

def resolve_model(raw, project, model_root):
    for root in (project, ROOT):
        path = Path(raw.replace(KICAD10_MODEL, str(model_root)).replace('${KIPRJMOD}', str(root)))
        if not path.is_absolute():
            path = root / path
        if path.is_file():
            return path
    return None

def step_info(path, footprints):
    text = path.read_text()
    entities = {int(key): record for key, record in re.findall(r'^#(\d+) = (.*?);\s*$', text, re.M | re.S)}
    products = {key: match[1] for key, record in entities.items()
                if (match := re.match(r"PRODUCT\('([^']*)',", record))}
    formations = {key: int(match[1]) for key, record in entities.items()
                  if (match := re.match(r"PRODUCT_DEFINITION_FORMATION(?:_WITH_SPECIFIED_SOURCE)?\('[^']*','[^']*',#(\d+)", record))}
    definitions = {key: formations[int(match[1])] for key, record in entities.items()
                   if (match := re.match(r"PRODUCT_DEFINITION\('[^']*','[^']*',#(\d+)", record))}
    links = [(label, int(parent), int(child)) for label, parent, child in
             re.findall(r"NEXT_ASSEMBLY_USAGE_OCCURRENCE\('[^']*','([^']*)','[^']*',\s*#(\d+),\s*#(\d+),", text)]
    instances = dict((label, products[definitions[child]]) for label, _, child in links if label in footprints)
    bodies = [(label, parent, child) for label, parent, child in links
              if products[definitions[child]].endswith('_PCB')]
    assert len(instances) == sum(label in footprints for label, _, _ in links)
    assert len(bodies) == 1
    assert all(parent == bodies[0][1] for label, parent, _ in links if label in footprints)
    coords = {key: tuple(map(float, match[1].split(','))) for key, record in entities.items()
              if (match := re.match(r"CARTESIAN_POINT\('',\((.*?)\)\)", record, re.S))
              and len(match[1].split(',')) == 3}
    vertex_points = [coords[int(match[1])] for record in entities.values()
                     if (match := re.match(r"VERTEX_POINT\('',#(\d+)\)", record))]
    geometry = []
    for key, record in entities.items():
        if record.startswith('MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION'):
            break
        geometry.append([key, record])
    return {
        'geometry_and_assembly_sha256': hashlib.sha256(json.dumps(geometry).encode()).hexdigest(),
        'pcb_body_occurrences': len(bodies), 'component_models_by_ref': dict(sorted(instances.items())),
        'solid_brep_definitions': sum(record.startswith('MANIFOLD_SOLID_BREP(') for record in entities.values()),
        'vertex_entries_extrema_xyz_mm_in_native_representation_frames': [[round(f(values), 9) for values in zip(*vertex_points)]
                                     for f in (min, max)],
    }

def normalize(footprint, pool):
    copy = pcb.FOOTPRINT(footprint)
    pool.Add(copy)
    if copy.IsFlipped():
        copy.Flip(copy.GetPosition(), pcb.FLIP_DIRECTION_TOP_BOTTOM)
    copy.SetOrientationDegrees(0)
    copy.SetPosition(pcb.VECTOR2I(0, 0))
    return copy

def pad_signature(footprint, include_number=True, centers_only=False):
    signature = []
    for pad in footprint.Pads():
        key = (pad.GetNumber() if include_number else '', tuple(pad.GetPosition()), tuple(pad.GetSize()))
        if not centers_only:
            key += (pad.GetAttribute(), pad.GetShape(), tuple(pad.GetDrillSize()),
                    round(pad.GetOrientationDegrees() % 180, 6), tuple(pad.GetLayerSet().Seq()),
                    round(pad.GetRoundRectRadiusRatio(), 6), tuple(pad.GetOffset()))
        signature.append(key)
    return sorted(signature)

def fab_signature(footprint):
    return sorted((item.GetLayer(), item.GetShape(), tuple(item.GetStart()), tuple(item.GetEnd()),
                   item.GetWidth())
                  for item in footprint.GraphicalItems()
                  if isinstance(item, pcb.PCB_SHAPE) and item.GetLayer() in (pcb.F_Fab, pcb.F_CrtYd))

def select_local_models(board_footprints, project_dir, library_root, model_root):
    index = defaultdict(list)
    wanted = {str(fp.GetFPID().GetLibItemName()) for fp in board_footprints.values() if not fp.Models()}
    for root in (HARDWARE, library_root):
        for path in sorted(root.rglob('*.kicad_mod')):
            if path.stem in wanted and '(model ' in path.read_text():
                index[path.stem].append(path)
    pool = pcb.BOARD()
    cache = {}
    alternatives = {}
    for ref, footprint in board_footprints.items():
        name = str(footprint.GetFPID().GetLibItemName())
        if footprint.Models() or not index[name] or footprint.GetAttributes() & pcb.FP_BOARD_ONLY:
            continue
        normalized = normalize(footprint, pool)
        main = pad_signature(normalized)
        if any(pad.GetShape() == pcb.PAD_SHAPE_CUSTOM for pad in normalized.Pads()):
            continue
        expected_fab = fab_signature(normalized)
        options = {}
        for file in index[name]:
            if file not in cache:
                probe = pcb.FootprintLoad(str(file.parent), file.stem)
                assert probe
                cache[file] = (pad_signature(probe), fab_signature(probe),
                               [m.m_Filename for m in probe.Models()])
            pads, fab, models = cache[file]
            if pads != main or fab != expected_fab or not expected_fab:
                continue
            for raw in models:
                resolved = resolve_model(raw, project_dir, model_root)
                if resolved and resolved.suffix.lower() not in ('.step', '.stp', '.igs', '.iges'):
                    resolved = next((p for ext in ('.step', '.stp', '.igs', '.iges')
                                     if (p := resolved.with_suffix(ext)).is_file()), None)
                if resolved:
                    provenance = str(resolved)
                    if resolved.is_relative_to(model_root):
                        provenance = KICAD10_MODEL + '/' + str(resolved.relative_to(model_root))
                    elif resolved.is_relative_to(ROOT):
                        provenance = str(resolved.relative_to(ROOT))
                    options[str(raw)] = {'resolved_solid': provenance, 'sha256': sha(resolved)}
        if options:
            alternatives[ref] = dict(sorted(options.items()))
    return alternatives

def witnesses(footprints, library_root, model_root, source_dir):
    output = {}
    for ref, (lib, name) in FOOTPRINT_WITNESSES.items():
        official = pcb.FootprintLoad(str(library_root / (lib + '.pretty')), name)
        relevant = footprints[ref]
        candidates = [m.m_Filename for m in official.Models()]
        library_file = library_root / (lib + '.pretty') / (name + '.kicad_mod')
        output[ref] = {
            'installed_library_footprint': f'{lib}:{name}',
            'footprint_sha256': sha(library_file),
            'same_pad_xy_size_ignoring_non_electrical_numbering': (
                pad_signature(relevant, False, True) == pad_signature(official, False, True)),
            'same_local_pad_centers_ignoring_numbering': (
                sorted(tuple(p.GetPosition()) for p in relevant.Pads())
                == sorted(tuple(p.GetPosition()) for p in official.Pads())
            ),
            'candidate_models': {entry: sha(resolved) if
                                 (resolved := resolve_model(entry, source_dir, model_root)) else None
                                 for entry in candidates},
            'native_pin1_local_xy_mm': [mm(v) for v in relevant.FindPadByNumber('1').GetFPRelativePosition()],
            'library_pin1_local_xy_mm': [mm(v) for v in official.FindPadByNumber('1').GetFPRelativePosition()],
        }
    return output

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=lambda path: Path(path).resolve())
    parser.add_argument('--cli', default=CLI, type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    kit = args.cli.parents[1] / 'SharedSupport'
    library_root, model_root = kit / 'footprints', kit / '3dmodels'
    assert library_root.is_dir() and model_root.is_dir()
    version = subprocess.check_output([str(args.cli), 'version'], text=True).strip()
    assert version == pcb.Version()
    checkpoint = json.loads((LAYOUT / 'layout-eth-cfg-ext-lcsc.json').read_text())
    source = LAYOUT / checkpoint['board']
    assert sha(source) == checkpoint['sha256']
    copied = args.destination / source.name
    shutil.copyfile(source, copied)
    shutil.copyfile(source.with_suffix('.kicad_pro'), copied.with_suffix('.kicad_pro'))
    board = pcb.LoadBoard(str(copied))
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    assert len(fps) == len(list(board.GetFootprints()))
    profiles = {}
    for profile, flags in PROFILES.items():
        dest = args.destination / (profile + '.step')
        command = [str(args.cli), 'pcb', 'export', 'step', '--force',
                   '-D', f'KICAD10_3DMODEL_DIR={model_root}', *flags, '-o', str(dest), str(copied)]
        with (args.destination / (profile + '.log')).open('wb') as log:
            subprocess.run(command, cwd=args.destination, check=True, stdout=log, stderr=subprocess.STDOUT)
        profiles[profile] = step_info(dest, fps)
    included = profiles['assembly']['component_models_by_ref']
    assert included == profiles['substitution']['component_models_by_ref']
    assert not profiles['body']['component_models_by_ref']
    assert profiles['body']['solid_brep_definitions'] == 1
    assert set(included) <= {ref for ref, fp in fps.items() if fp.Models()}

    direct_local = select_local_models(fps, source.parent, library_root, model_root)
    data = {}
    unresolved = []
    for ref, fp in sorted(fps.items()):
        declarations = [model.m_Filename for model in fp.Models()]
        resolved = {filename: sha(model) if (model := resolve_model(filename, source.parent, model_root))
                    else None for filename in declarations}
        unresolved.extend((ref, name) for name, value in resolved.items() if value is None)
        data[ref] = {
            'uuid': fp.m_Uuid.AsString(), 'footprint': fp.GetFPIDAsString(), 'value': fp.GetValue(),
            'side': fp.GetLayerName(), 'xy_mm': [mm(n) for n in fp.GetPosition()],
            'declared_models': resolved, 'step_product': included.get(ref),
            'exact_footprint_template_models_available': direct_local.get(ref, {}),
        }
    edges = pcb.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(edges, False)
    fields = ['ref', 'uuid', 'footprint', 'value', 'side', 'x_mm', 'y_mm', 'declared',
              'resolved_sources', 'step_product', 'exact_footprint_template_models_available']
    inventory = args.destination / 'model-coverage.tsv'
    with inventory.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle, delimiter='\t', lineterminator='\n')
        writer.writerow(fields)
        for ref, entry in data.items():
            writer.writerow([ref, entry['uuid'], entry['footprint'], entry['value'], entry['side'],
                             *entry['xy_mm'], len(entry['declared_models']),
                             '|'.join(entry['declared_models']), entry['step_product'] or '',
                             '|'.join(model['resolved_solid'] for model in entry['exact_footprint_template_models_available'].values())])
    assert sha(copied) == sha(source) == checkpoint['sha256']
    report = {
        'pcb_sha256': checkpoint['sha256'], 'kicad_version': version,
        'pcb_outline_xyxy_mm': bbox(edges.BBox()),
        'pcb_nominal_thickness_mm': mm(board.GetDesignSettings().GetBoardThickness()),
        'board_footprint_counts_by_side': dict(sorted(Counter(row['side'] for row in data.values()).items())),
        'declared_model_count': sum(len(row['declared_models']) for row in data.values()),
        'footprints_with_declarations': sum(bool(row['declared_models']) for row in data.values()),
        'footprints_without_declarations': sum(not row['declared_models'] for row in data.values()),
        'declared_model_files_not_resolved': unresolved,
        'declared_footprints_missing_from_export': [ref for ref, row in data.items()
                                                    if row['declared_models'] and ref not in included],
        'included_footprint_counts_by_side': dict(sorted(Counter(data[ref]['side'] for ref in included).items())),
        'step_profiles': profiles,
        'critical_groups': {name: {'refs': refs, 'included': [ref for ref in refs if ref in included]}
                            for name, refs in CRITICAL.items()},
        'critical_footprints': {ref: data[ref] for ref in sorted({item for refs in CRITICAL.values() for item in refs})},
        'critical_local_witnesses': witnesses(fps, library_root, model_root, source.parent),
        'references_with_local_exact_footprint_template_models': direct_local,
        'coverage_inventory_sha256': sha(inventory),
    }
    (args.destination / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')

if __name__ == '__main__':
    main()
