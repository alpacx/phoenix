"""Measure both plated holes on the exported drill and six copper artwork layers."""
import json
import math
from pathlib import Path
import re
import sys

import export_geometry as gerber

ORIGINAL_FLASH = gerber.flashes
POINTS = {'MUX_TX1_P': (18.45,-18.1), 'MUX_TX1_N': (19.475,-18.6)}

def vertices_distance(vertices):
    return gerber.filled_distance([vertices+[vertices[0]]])

def transform(vertices, xy, degrees):
    angle = math.radians(degrees)
    return [(xy[0]+x*math.cos(angle)-y*math.sin(angle), xy[1]+x*math.sin(angle)+y*math.cos(angle)) for x,y in vertices]

def measure_layer(path):
    macros = {}
    for name, coords in re.findall(r'%AM(FreePoly\d+)\*\n4,1,\d+,(.*?),\$1\*%',path.read_text()):
        values=list(map(float,coords.split(',')))
        macros[name]=list(zip(values[::2],values[1::2]))
    def flash(shape, args, at):
        if shape=='RoundRect':
            vertices = list(zip(args[1:9:2],args[2:9:2]))
            return vertices_distance(transform(vertices,at,args[9]))-args[0]
        if shape=='RotRect':
            w,h=args[0]/2,args[1]/2
            return vertices_distance(transform([(-w,-h),(w,-h),(w,h),(-w,h)],at,args[2]))
        if shape in macros:
            return vertices_distance(transform(macros[shape],at,args[0]))
        return ORIGINAL_FLASH(shape,args,at)
    gerber.flashes = flash
    return gerber.scan(path,.450,.100)

def main(root,stage):
    artwork = root/stage
    baseline = (root/'selector' if stage.startswith('combined') else root)/'baseline-drill'
    drill = gerber.commands(artwork/'drill','PTH')
    assert gerber.commands(artwork/'drill','NPTH')==gerber.commands(baseline,'NPTH')
    measured = {}
    for net, xy in POINTS.items():
        if stage.endswith('p-only') and net.endswith('_N'):
            continue
        gerber.POINT, gerber.RAIL = xy,net
        hit = 'X'+str(xy[0])+'Y'+str(xy[1])
        assert drill.count(hit)==1
        tool = next(s for s in reversed(drill[:drill.index(hit)]) if re.fullmatch(r'T\d+',s))
        assert 'METRIC' in drill and tool+'C0.200' in drill
        drill.remove(hit)
        layers={layer:measure_layer(artwork/'gerber'/f'phy-joint-{layer}_Cu.gbr') for layer in gerber.LAYERS}
        gaps = [l['foreign_min']['land_to_copper_um'] for l in layers.values()]
        lands = [l['by_feature'][k]['hole_to_copper_um'] for l in layers.values()
                 for k in ('component_pad','via_land') if k in l['by_feature']]
        measured[net]=dict(hit=hit, drill_diameter_mm=.200, layers=layers,
            minimum_foreign_copper_um=min(gaps),minimum_hole_to_foreign_land_um=min(lands),
            passes_nominal=min(gaps)>=200 and min(lands)>=250)
    assert drill==gerber.commands(baseline,'PTH')
    print(json.dumps(measured,sort_keys=True,indent=2))

if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
