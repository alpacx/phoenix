"""Confronta le primitive Gerber e le isole raggiungibili nel perimetro del lotto."""
from collections import Counter
import json
from pathlib import Path
import sys
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tx1-ritorno-comune'))
import copper_plot as plot

root=Path(sys.argv[1])
layers=('F','In1','In2','In3','In4','B')
rail='VBUS_PROTECTED'
rx='USB_RX2_N'
source=(12.05,-25.6)
site=(11.9,-24.2)
axis=[(12.5,-11),(12.5,-22.6),(13.1,-23.2),(13.1,-24.95),(12.5,-25.95),(12.5,-36)]


def stroke(net,a,b,radius):
    return net,'track',tuple(sorted([a,b])),radius,False


def explicit(stage,layer):
    path=root/stage/'gerber'/f'phy-joint-{layer}_Cu.gbr'
    return Counter((p.net,p.kind,tuple(sorted(p.vertices)) if p.kind=='track' else tuple(p.vertices),p.radius,p.closed)
                   for p in plot.parse(path))


def bounds(a,b,r):
    return [min(a[0],b[0])-r,min(-a[1],-b[1])-r,max(a[0],b[0])+r,max(-a[1],-b[1])+r]


old=stroke(rail,axis[0],axis[-1],.75)
new=[stroke(rail,a,b,.75) for a,b in zip(axis,axis[1:])]
launch=stroke(rx,source,site,.1)
flash=(rx,'ViaPad',(site,),.225,False)
changes={}
for layer in layers:
    a=explicit('input',layer)
    middle=explicit('rail',layer)
    b=explicit('combined',layer)
    assert a-middle==Counter([old] if layer=='In2' else [])
    assert middle-a==Counter(new if layer=='In2' else [])
    assert not middle-b
    assert b-middle==Counter([flash,launch] if layer=='B' else [flash])
    changes[layer]=dict(added=sum((b-a).values()),removed=sum((a-b).values()))
# Remove the identical end sweeps before bounding the symmetric difference.
boxes=[bounds(axis[1],axis[-2],.75),bounds(source,site,.1),bounds(site,site,.225)]
boxes.extend(bounds(a,b,.75) for a,b in zip(axis[1:4],axis[2:5]))
envelope=[round(op(row[i] for row in boxes),6) for i,op in enumerate((min,min,max,max))]
assert envelope==[11.675,21.85,13.85,26.7]
inside=.75-plot.point_segment(site,axis[0],axis[-1])
assert abs(inside-.150)<1e-10
with zipfile.ZipFile(root/'evidence.zip') as archive:
    stages={stage:json.loads(archive.read(stage+'/usb.json')) for stage in ('input','combined')}
    cut=json.loads(archive.read('cut/before.json'))
    initial=cut['objects']['75a08457-89f4-4cdd-a8c4-22182f6abb37']
    assert initial['net']==rx and initial['copper_layers']==['B.Cu']
checks={}
for net,rows in stages['combined'].items():
    checks[net]=[dict(pads=[p['pin'] for p in r['pads']],objects_in_window=r['window_objects']) for r in rows]
    assert sum(bool(row['window_objects']) for row in rows)<=1
assert set(checks)==set(stages['input']) and len(checks)==23
report=dict(gerber_explicit_delta=changes,conservative_envelope_mm=envelope,
            authorized_box_mm=cut['window_mm'],input_hole_center_inside_VBUS_um=round(1000*inside,6),
            input_hole_edge_still_inside_VBUS_um=round(1000*(inside-.1),6),
            residual_pad_groups=checks)
(root/'perimetro.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
