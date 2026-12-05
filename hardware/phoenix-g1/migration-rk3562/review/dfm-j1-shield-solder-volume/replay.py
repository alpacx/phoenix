"""Read-only, checkpoint-specific geometry and stencil volume calculation."""
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import sys
import tempfile

MIGRATION = Path(__file__).resolve().parents[2]
LAYOUT = MIGRATION / 'experiments/phy-power-parallel'
MANIFEST_SHA = 'f0d655603dd0af84291cf25dcc07998140461684946d1e71ff9e97dfc0e130fe'
BOARD_SHA = '8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255'
WINDOW = (0, 15, 9, 25)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def field(block, name):
    return re.search(r'\(' + name + r' ([^()\n]+)', block)[1].strip()


def numbers(block, name):
    return tuple(map(float, field(block, name).split()))


def box(x, y, width, height):
    return tuple(round(v, 7) for v in
                 (x - width / 2, y - height / 2, x + width / 2, y + height / 2))


def clip(a, b):
    return max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])


def area(rect):
    x0, y0, x1, y1 = rect
    return max(0, x1 - x0) * max(0, y1 - y0)


def gap(a, b):
    return math.hypot(max(a[0] - b[2], b[0] - a[2], 0),
                      max(a[1] - b[3], b[1] - a[3], 0))


def union_area(rects):
    xs = sorted({x for a in rects for x in (a[0], a[2])})
    ys = sorted({y for a in rects for y in (a[1], a[3])})
    return sum((x1-x0)*(y1-y0)
               for x0, x1 in zip(xs, xs[1:]) for y0, y1 in zip(ys, ys[1:])
               if any(a <= x0 < x1 <= c and b <= y0 < y1 <= d for a, b, c, d in rects))


def read_geometry(board):
    assert '(pad_to_mask_clearance 0)' in board
    assert not re.search(r'\(solder_(?:paste|mask)_margin', board)
    edges = re.findall(r'\(gr_line\s+\(start ([^()]+)\)\s+\(end ([^()]+)\)'
                       r'\s+\(stroke.*?\(layer "Edge.Cuts"\)', board, re.S)
    assert len(edges) == 4 and {p for e in edges for p in e} == {'0 0', '90 0', '90 40', '0 40'}
    paste, shield = [], []
    footprints = re.findall(r'^\t\(footprint .*?^\t\)', board, re.M | re.S)
    assert len(footprints) == 378
    for fp in footprints:
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)[1]
        fx, fy, *fa = numbers(fp, 'at')
        mount = math.radians(fa[0] if fa else 0)
        cos, sin = math.cos(mount), math.sin(mount)
        for pad in re.findall(r'^\t\t\(pad .*?^\t\t\)', fp, re.M | re.S):
            layers = re.findall(r'"([^"]+)"', field(pad, 'layers'))
            if ref != 'J1' and 'F.Paste' not in layers:
                continue
            px, py, *pa = numbers(pad, 'at')
            x, y = round(fx + px*cos + py*sin, 7), round(fy - px*sin + py*cos, 7)
            w, h = numbers(pad, 'size')
            angle = math.radians(pa[0] if pa else 0)
            c, s = abs(math.cos(angle)), abs(math.sin(angle))
            outline = box(x, y, w*c+h*s, w*s+h*c)
            name, kind, shape = re.search(r'\(pad "([^"]*)" (\S+) (\S+)', pad).groups()
            if 'F.Paste' in layers and area(clip(outline, WINDOW)):
                if ref == 'J1':
                    assert kind == 'smd' and shape == 'rect' and abs(c) < 1e-8
                    assert set(layers) == {'F.Cu', 'F.Mask', 'F.Paste'}
                paste.append({'ref': ref, 'pad': name, 'bbox_xyxy_mm': outline})
            if ref == 'J1' and kind == 'thru_hole':
                assert name == 'SH' and shape == 'oval' and abs(c) < 1e-8
                assert set(layers) == {'*.Cu', '*.Mask'}
                short, long = map(float, re.search(r'\(drill oval ([\d.]+) ([\d.]+)', pad).groups())
                offset = re.search(r'\(offset ([^()]+)\)', pad)
                dx, dy = map(float, offset[1].split()) if offset else (0, 0)
                land_x = x + dx * math.cos(angle) + dy * math.sin(angle)
                land_y = y - dx * math.sin(angle) + dy * math.cos(angle)
                outline = box(land_x, land_y, h, w)
                shield.append({'uuid': field(pad, 'uuid').strip('"'),
                               'net': field(pad, 'net').strip('"'), 'xy_mm': (x, y),
                               'land_center_xy_mm': (round(land_x, 7), round(land_y, 7)),
                               'slot_xy_mm': (long, short), 'land_xy_mm': (h, w),
                               'land_bbox_xyxy_mm': outline, 'layers': layers})
    assert sum(p['ref'] == 'J1' for p in paste) == 24 and len(shield) == 4
    return paste, sorted(shield, key=lambda a: a['xy_mm'])


def oval(long, short):
    return short * (long - short) + math.pi * (short/2)**2


def calculate(board):
    paste, shield = read_geometry(board)
    thickness = numbers(board, 'thickness')[0]
    assert thickness == 1.6
    keepouts = [p['bbox_xyxy_mm'] for p in paste]
    reserved = union_area([clip(p['bbox_xyxy_mm'], WINDOW) for p in paste if p['ref'] == 'J1'])
    free = area(WINDOW) - reserved
    scenarios = {
        'conservative': (.10, .65, .48),
        'sensitivity': (.12, .75, .50),
    }
    for pad in shield:
        x, y = pad['xy_mm']
        long, short = pad['slot_xy_mm']
        drill = box(x, y, long, short)
        tab_length = 1.40 if long == 2.10 else 1.00
        assert area(clip(drill, WINDOW)) == area(drill)
        # A local stencil rectangle no wider than the land's bounding box.
        aperture = clip(pad['land_bbox_xyxy_mm'], WINDOW)
        paste_gap = min(gap(aperture, obstacle) for obstacle in keepouts)
        assert paste_gap >= .25
        assert area(clip(aperture, drill)) == area(drill)
        hole = oval(long, short) * thickness
        tab = tab_length * .20 * thickness
        local_area = area(aperture)
        needed = .75 * (hole - tab)
        pad.update({
            'tab_section_xy_mm': (tab_length, .20),
            'hole_mm3': hole, 'tab_in_hole_mm3': tab,
            'required_mm3': needed,
            'required_thin_tab_mm3': .75 * (hole - tab_length * .15 * thickness),
            'required_large_tab_mm3': .75 * (hole - (tab_length + .25) * .30 * thickness),
            'existing': {'area_mm2': 0, 'metal_mm3': 0, 'margin_mm3': -needed},
            'local_aperture_xyxy_mm': aperture, 'local_area_mm2': local_area,
            'local_paste_gap_mm': paste_gap,
            'processes': {},
        })
        for label, assumptions in scenarios.items():
            factor = math.prod(assumptions)
            metal = local_area * factor
            pad['processes'][label] = {
                'metal_mm3': metal, 'required_area_mm2': needed / factor,
                'margin_mm3': metal - needed,
                'additional_transferred_paste_mm3': (needed - metal) / assumptions[2],
            }

    for i, pad in enumerate(shield):
        assert not any(area(clip(pad['local_aperture_xyxy_mm'], other['local_aperture_xyxy_mm']))
                       for other in shield[i+1:])
    totals = {}
    for label, assumptions in scenarios.items():
        factor = math.prod(assumptions)
        capacity = free * factor
        required = sum(p['required_mm3'] for p in shield)
        totals[label] = {
            'ideal_shared_ceiling_mm3': capacity, 'required_mm3': required,
            'ideal_shared_margin_mm3': capacity - required,
            'ideal_shared_margin_large_tab_mm3': capacity - sum(p['required_large_tab_mm3'] for p in shield),
            'required_area_mm2': required / factor,
        }
    return {
        'manifest_sha256': MANIFEST_SHA, 'board_sha256': BOARD_SHA,
        'window_xyxy_mm': WINDOW, 'pcb_thickness_mm': thickness,
        'scenarios_stencil_mm_transfer_metal_fraction': scenarios,
        'front_paste_pad_boxes': paste, 'shield': shield,
        'J1_smd_reserved_mm2': reserved, 'ideal_shared_free_mm2': free,
        'totals': totals, 'electrical_closures': 0,
    }


def main():
    manifest = LAYOUT / 'layout-eth-cfg-ext-lcsc.json'
    assert sha(manifest) == MANIFEST_SHA
    checkpoint = json.loads(manifest.read_text())
    source = LAYOUT / checkpoint['board']
    assert sha(source) == checkpoint['sha256'] == BOARD_SHA
    with tempfile.TemporaryDirectory(prefix='phoenix-j1-') as scratch:
        copy = Path(scratch) / source.name
        shutil.copyfile(source, copy)
        assert sha(copy) == BOARD_SHA
        result = calculate(copy.read_text())
        assert sha(copy) == sha(source) == BOARD_SHA
    Path(sys.argv[1]).write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()
