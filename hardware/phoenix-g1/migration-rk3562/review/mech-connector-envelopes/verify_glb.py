"""Verify the world scale and exact envelope bounds of the separate GLB."""
import hashlib
import json
from pathlib import Path
import struct
import sys

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def position_accessor(model, node):
    primitives = model['meshes'][node['mesh']]['primitives']
    assert len(primitives) == 1
    return model['accessors'][primitives[0]['attributes']['POSITION']]

def check_bounds(model, root, node, pcb_mm):
    assert not any(key in node for key in ('matrix', 'rotation', 'translation', 'scale'))
    box = position_accessor(model, node)
    # glTF uses X right, Y up. Native board Y becomes glTF Z.
    raw = [box['min'], box['max']]
    world = [[round(coord * root["scale"][axis] * 1000, 4)
              for axis, coord in enumerate(side)] for side in raw]
    expected = [[round(x, 4), round(z, 4), round(y, 4)] for x, y, z in pcb_mm]
    assert world == expected, (node['name'], world, expected)
    return [[x, z, y] for x, y, z in world]

def main(directory):
    data = json.loads((directory / 'envelopes.json').read_text())
    path = directory / 'envelopes.glb'
    raw = path.read_bytes()
    magic, version, byte_count = struct.unpack_from('<4sII', raw)
    assert (magic, version, byte_count) == (b'glTF', 2, len(raw))
    size, kind = struct.unpack_from('<I4s', raw, 12)
    assert kind == b'JSON'
    model = json.loads(raw[20:20+size])
    root_index, = model['scenes'][model['scene']]['nodes']
    root = model['nodes'][root_index]
    assert all(abs(n-.001) < 1e-8 for n in root['scale'])
    children = [model['nodes'][n] for n in root['children']]
    def matched(prefix):
        node, = [node for node in children if node['name'].startswith(prefix)]
        return node
    board = check_bounds(model, root, matched('PCB LCSC'), [[0,0,-1.60], [90,40,0]])
    dimensions = {}
    for ref, item in data['envelopes'].items():
        body = matched(f'{ref} | {item["mpn"]} | ingombro nominale')
        assert body['extras']['anchor_kicad_xy_mm'] == data['anchors'][ref]['xy_mm']
        dimensions[ref] = check_bounds(model, root, body, item['body_nominal_xyzxyzz_mm'])
    plane = matched('Piano inferiore nominale figlia')
    assert abs(plane['translation'][1] - data['daughterboard_reference']['daughter_underside_nominal_z_mm']) < 1e-8
    for name in ('H8101', 'H8102'):
        anchor = matched(name)
        assert anchor['extras']['kicad_xy_mm'] == data['anchors'][name]['xy_mm']
    png = directory / 'preview.png'
    header = png.read_bytes()[:24]
    assert header[:8] == b'\x89PNG\r\n\x1a\n'
    result = {
        'glb_sha256': sha(path), 'png_sha256': sha(png), 'model_objects': len(children),
        'preview_pixels': struct.unpack_from('>II', header, 16),
        'pcb_bounds_xyz_mm': board, 'envelope_nominal_bounds_xyz_mm': dimensions,
        'footprint_drill_centers_checked_in_blender': len(data['footprint_drills']),
        'daughter_plane_nominal_z_mm': plane['translation'][1],
    }
    (directory / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')

if __name__ == '__main__':
    main(Path(sys.argv[1]))
