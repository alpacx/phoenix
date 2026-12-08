"""Model measured connector envelopes, not manufacturer part geometry."""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

source, output = map(Path, sys.argv[sys.argv.index('--') + 1:])
data = json.loads(source.read_text())
output.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 0.001

def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = .54
    return mat

colors = {
    'board': material('Base PCB | 1.60 mm nominal', (.045, .21, .19)),
    'J1': material('J1 | USB-C | azzurro', (.12, .43, .76)),
    'J2': material('J2 | RJ45 | arancio', (.92, .37, .13)),
    'J3': material('J3 | DF40 | verde', (.27, .73, .45)),
    'datum': material('Piano figlia nominale | solo datum', (.62, .70, .83)),
    'anchor': material('Origini footprint | giallo', (.99, .75, .22)),
    'text': material('Etichette', (.92, .95, .97)),
}
artifacts = []

def world(xy, z):
    return (xy[0], -xy[1], z)

def name_mesh(name, vertices, faces, mat=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj

def prism(rings, low, high, name, mat=None):
    vertices, faces = [], []
    for polygon in rings:
        loop = list(polygon)
        # World-space Y is inverted relative to the KiCad drawing.
        polygon_xy = [world(q, 0)[:2] for q in loop]
        signed = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(polygon_xy, polygon_xy[1:]+polygon_xy[:1]))
        if signed < 0:
            loop.reverse()
        offset = len(vertices)
        n = len(loop)
        vertices.extend(world(coord, z) for z in (low, high) for coord in loop)
        faces.extend([tuple(offset+k for k in reversed(range(n))), tuple(offset+n+k for k in range(n))])
        faces.extend((offset+i, offset+(i+1)%n, offset+n+(i+1)%n, offset+n+i) for i in range(n))
    return name_mesh(name, vertices, faces, mat)

def drill_shape(drill):
    x, y = drill['center_xy_mm']
    sx, sy = drill['size_xy_mm']
    angle = -math.radians(drill['angle_kicad_deg'])
    local = []
    if sx == sy:
        for i in range(32):
            a = 2*math.pi*i/32
            local.append((sx/2*math.cos(a), sy/2*math.sin(a)))
    else:
        radius, half_run = min(sx, sy)/2, abs(sx-sy)/2
        for sign in (-1, 1):
            start = math.pi/2 if sign == -1 else -math.pi/2
            for i in range(17):
                a = start + math.pi*i/16
                u, v = sign*half_run + radius*math.cos(a), radius*math.sin(a)
                local.append((u, v) if sx >= sy else (v, u))
    return [(x+u*math.cos(angle)-v*math.sin(angle), y+u*math.sin(angle)+v*math.cos(angle))
            for u, v in local]

def box(name, bounds, mat):
    (x, y, z), (x2, y2, z2) = bounds
    obj = prism([[(x,y), (x2,y), (x2,y2), (x,y2)]], z, z2, name, mat)
    artifacts.append(obj)
    return obj

def rod(name, first, second, width, mat, export=True):
    a, b = Vector(first), Vector(second)
    axis = b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=width/2, depth=axis.length, location=(a+b)/2)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = axis.to_track_quat('Z','Y').to_euler()
    obj.data.materials.append(mat)
    if export:
        artifacts.append(obj)
    return obj

def join_objects(objects, name):
    bpy.ops.object.select_all(action='DESELECT')
    for item in objects:
        item.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    objects[0].name = name
    for item in objects[1:]:
        artifacts.remove(item)
    return objects[0]

def wire_box(name, bounds, mat, diameter=.08):
    (x0,y0,z0), (x1,y1,z1) = bounds
    coords = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    edges = [(0,1),(1,3),(3,2),(2,0),(4,5),(5,7),(7,6),(6,4),(0,4),(1,5),(2,6),(3,7)]
    group = [rod(name, world(coords[a][:2], coords[a][2]), world(coords[b][:2], coords[b][2]), diameter, mat)
             for a, b in edges]
    return join_objects(group, name)

low, high = data['pcb_z_bottom_top_mm']
board = prism([data['pcb_outline_xy_mm']], low, high, 'PCB LCSC | 90 x 40 | top Z=0', colors['board'])
cutters = prism([drill_shape(row) for row in data['footprint_drills']], low-.25, high+.25, 'Fori pad PCB')
bpy.context.view_layer.objects.active = board
cut = board.modifiers.new('Fori footprint PTH, NPTH e asole', 'BOOLEAN')
cut.operation = 'DIFFERENCE'
cut.object = cutters
cut.solver = 'EXACT'
bpy.ops.object.modifier_apply(modifier=cut.name)
bpy.data.objects.remove(cutters, do_unlink=True)
board['pcb_sha256'] = data['pcb_sha256']
board['nominal_thickness_mm'] = 1.6
board['hole_scope'] = 'Board outline and footprint drills from KiCad; small routing vias omitted'
artifacts.append(board)
tree = BVHTree.FromObject(board, bpy.context.evaluated_depsgraph_get())
for hole in data['footprint_drills']:
    start = Vector(world(hole['center_xy_mm'], 2))
    assert tree.ray_cast(start, Vector((0,0,-1)), 4)[0] is None, hole
assert abs(tree.ray_cast(Vector((45,-20,2)), Vector((0,0,-1)), 4)[0].z) < 1e-6

for ref, dimensions in data['envelopes'].items():
    bounds = dimensions['body_nominal_xyzxyzz_mm']
    obj = box(f'{ref} | {dimensions["mpn"]} | ingombro nominale', bounds, colors[ref])
    obj['anchor_kicad_xy_mm'] = data['anchors'][ref]['xy_mm']
    obj['angle_kicad_deg'] = data['anchors'][ref]['angle_kicad_deg']
    obj['nominal_size_xyz_mm'] = dimensions['nominal_size_xyz_mm']
    obj['model_scope'] = 'Box envelope, no fit/clearance approval'
    max_box = wire_box(f'{ref} | quote superiori a datum fisso',
                       dimensions['dimensional_high_at_fixed_datum_mm'], colors[ref])
    max_box['registration_tolerance'] = 'Not included; only drawing dimensional tolerances at fixed datum'
    x, y = data['anchors'][ref]['xy_mm']
    anchor = rod(f'{ref} | ancoraggio footprint', world((x, y), .02),
                 world((x, y), bounds[1][2]+.35), .24, colors['anchor'])
    anchor['kicad_xy_mm'] = [x, y]

for ref in ('H8101', 'H8102'):
    x, y = data['anchors'][ref]['xy_mm']
    o = rod(f'{ref} | asse foro figlia', world((x,y), 0), world((x,y), 3.5),
            .16, colors['anchor'])
    o['kicad_xy_mm'] = [x,y]

tab_axes = []
for hole in data['footprint_drills']:
    if hole['ref'] == 'J1':
        xy = hole['center_xy_mm']
        tab_axes.append(rod('J1 | asse aletta 2,30 nominale', world(xy, -1.60), world(xy, -2.30),
                            .25, colors['J1']))
join_objects(tab_axes, 'J1 | assi alette 2,30 mm nominali')
for record in data['anchors']['J2']['selected_pads']:
    if record['pad'] in {'P9', 'P10'}:
        xy = record['xy_mm']
        tail = rod(f'J2 | {record["pad"]} | testimone minimo D = 3,05',
                   world(xy, -1.60), world(xy, -3.05), .20, colors['J2'])
        tail['max_depth_mm'] = 'Not specified on Hanrun drawing'

plane_z = data['daughterboard_reference']['daughter_underside_nominal_z_mm']
plane_wires = []
for y in (0, 10, 20, 30, 40):
    for x in range(0, 90, 8):
        plane_wires.append(rod('Datum figlia', world((x,y),plane_z), world((min(x+4,90),y),plane_z),
                               .045, colors['datum']))
for x in (0, 30, 60, 90):
    for y in range(0, 40, 8):
        plane_wires.append(rod('Datum figlia', world((x,y),plane_z), world((x,min(y+4,40)),plane_z),
                               .045, colors['datum']))
datum = join_objects(plane_wires, 'Piano inferiore nominale figlia | Z=3,50 | sagoma assente')
datum['outline'] = 'None; grid projected over base board only'

bpy.ops.object.select_all(action='DESELECT')
for obj in artifacts:
    obj.select_set(True)
# glTF units are metres. Preserve native millimetres for the viewport/render.
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,0))
root = bpy.context.object
root.name = 'Phoenix LCSC | Quote nominali e datum'
root['KiCad coordinate conversion'] = 'X=KiCad X; Y=-KiCad Y before glTF Y-up; Z=up. Export units metres.'
for obj in artifacts:
    obj.parent = root
root.scale = (.001,)*3
bpy.ops.object.select_all(action='DESELECT')
for obj in [root,*artifacts]:
    obj.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(output/'envelopes.glb'), export_format='GLB', use_selection=True,
                          export_extras=True, export_animations=False)
root.scale = (1,)*3

def render_label(body, pos, size, camera):
    bpy.ops.object.text_add(location=pos)
    obj = bpy.context.object
    obj.name = body
    obj.data.body = body
    obj.data.align_x = 'CENTER'
    obj.data.size = size
    obj.data.materials.append(colors['text'])
    obj.rotation_euler = camera.rotation_euler.copy()

bpy.ops.object.camera_add(location=(79, 64, 84))
camera = bpy.context.object
camera.rotation_euler = (Vector((45,-18,3))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 114
scene.camera = camera
render_label('J1  USB-C   +3,71 mm', (8,-19,8.5), 2.0, camera)
render_label('J2  RJ45   +13,50 mm', (80,-18,19.5), 2.0, camera)
render_label('J3  DF40   +1,14 mm', (66,-2.5,8), 1.85, camera)
render_label('Z +3,50 mm  |  piano figlia nominale', (41,-6,9), 1.7, camera)
render_label('Base LCSC    90 × 40 mm    |    Z = 0 sul fronte PCB', (45,-38,3), 1.7, camera)

scene.render.engine = 'BLENDER_WORKBENCH'
display = scene.display.shading
display.light = 'STUDIO'
display.studiolight_rotate_z = .2
display.color_type = 'MATERIAL'
display.show_shadows = True
display.show_cavity = True
display.cavity_type = 'BOTH'
display.background_type = 'WORLD'
scene.world.color = (.025,.04,.055)
scene.render.resolution_x = 1700
scene.render.resolution_y = 1110
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(output/'preview.png')
bpy.ops.render.render(write_still=True)
print('Verified', len(data['footprint_drills']), 'footprint drill centers and exported', len(artifacts), 'objects')
