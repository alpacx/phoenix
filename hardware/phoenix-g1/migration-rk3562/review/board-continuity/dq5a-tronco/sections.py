import json
"""Independent dimensional guard on Gerber/Excellon results and physical path witnesses."""
from check_c1643_banco import *
import re
r=read(W/'route.json')
s=ROOT/r['stage']
m=read(s/'margini.json')
assert sha(s/NAME)==m['sha256']
b=load(s/NAME)
new={uid(t):t for t in b.GetTracks()}
def via(o):return isinstance(o,pcb.PCB_VIA)
def land(key):
    ref,num=key.split('.')
    return b.FindFootprintByReference(ref).FindPadByNumber(num)
p=ROOT/r['source']
previous=read(p/'sections.json')
assert previous['sha256']==sha(p/NAME)
a=load(p/NAME)
old={uid(t):t for t in a.GetTracks()}
def key(n,v):return n,tuple(round(x*1e6) for x in v)
shift={}
def find(prefix):
    k,=[i for i in new if i.startswith(prefix)]
    return k
split={find(i):[find(k) for k in chain] for i,chain in {
 '9b6ca162':['930b8745-a894-46be-b06e-d179c17f32c0'],
 '3de93f15':['930b8745-a894-46be-b06e-d179c17f32af'],'a411afed':['930b8745-a894-46be-b06e-d179c17f32b0'],'cfd1a510':['930b8745-a894-46be-b06e-d179c17f32b1'],
 '96bd7550':['1a62b9d9'],'b19924cb':['ab2afa29'],'6b15f2ed':['930b8745-a894-46be-b06e-d179c17f32ac'],
 '398d9e3f':['930b8745-a894-46be-b06e-d179c17f32ab'],
 'a16b61a2':['930b8745-a894-46be-b06e-d179c17f32ad','930b8745-a894-46be-b06e-d179c17f32ae']}.items()}
for i,t in old.items():
    chain=[new[k] for k in [i]+split.get(i,[])]
    assert all(x.GetEnd()==y.GetStart() for x,y in zip(chain,chain[1:]))
    for x,y in [(t.GetStart(),chain[0].GetStart()),(t.GetEnd(),chain[-1].GetEnd())]:
        if t.GetNetname()=="+3V3_IO" and xy(x)==(61.8,9.65) and xy(y)==(65.7,9.65):
            assert any(o.GetNetname()==t.GetNetname() and o.GetLayer()==t.GetLayer() and o.GetWidth()==500000 and o.GetStart()==x and o.GetEnd()==y for o in new.values())
            continue
        assert shift.setdefault(key(t.GetNetname(),xy(x)),xy(y))==xy(y)
r['sections']=[]
for row in previous['sections']:
    n=row['net']
    def translated(x):
        if isinstance(x,str):return x
        pt=x['point'] if isinstance(x,dict) else x
        z=shift.get(key(n,pt),pt)
        return dict(point=z) if isinstance(x,dict) else z
    ids=[k for i in row['only'] for k in [i]+split.get(i,[])]
    r['sections'].append(dict(label=row['label'],net=n,layer=row['layer'],radius_um=row['radius_um'],only=ids,ends=list(map(translated,row['ends']))))
for i,t in new.items():
    if i not in m['edits'] or via(t):continue
    r['sections'].append(dict(label='segment '+i[:8],net=t.GetNetname(),layer=b.GetLayerName(t.GetLayer()),radius_um=int(t.GetWidth()/2000)-1,only=[i],ends=[dict(point=xy(x)) for x in (t.GetStart(),t.GetEnd())]))
erosion=[]
conductors_by_side={}
for item in new.values():
    if not via(item):conductors_by_side.setdefault((item.GetNetname(),item.GetLayer()),[]).append(item)
for row in r['sections']:
    net,layer,um=row['net'],row['layer'],row['radius_um']
    l=b.GetLayerID(layer)
    def pt(x):
        if isinstance(x,str):return land(x).GetPosition()
        if isinstance(x,dict):return vec(x['point'])
        return vec(x)
    points=row['ends']
    objs=conductors_by_side[net,l]
    if row['only']:
        objs=[o for o in objs if any(uid(o).startswith(key) for key in row['only'])]
        assert all(sum(uid(o).startswith(key) for o in objs)==1 for key in row['only'])
    for x in points:
        if isinstance(x,str):objs.append(land(x))
        elif isinstance(x,dict):
            assert any(o.HitTest(pt(x)) for o in objs)
        else:
            barrel,=[o for o in new.values() if via(o) and o.GetPosition()==pt(x) and o.GetNetname()==net]
            assert barrel.FlashLayer(l)
    shape=pcb.SHAPE_POLY_SET()
    for o in sorted(objs,key=uid):
        assert o.GetNetname()==net and o.IsOnLayer(l)
        part=pcb.SHAPE_POLY_SET()
        o.TransformShapeToPolygon(part,l,0,25,pcb.ERROR_INSIDE)
        shape.BooleanAdd(part)
    def holds(rad):
        reduced=pcb.SHAPE_POLY_SET(shape)
        reduced.Deflate(rad*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        return any(all(reduced.COutline(i).PointInside(pt(x)) and reduced.Contains(pt(x)) for x in points)
                   for i in range(reduced.OutlineCount()))
    ok=holds(um)

    assert ok,(row['label'],net,layer,points,um)
    erosion.append(dict(**row,verified_radius_um=um,uuids=sorted(uid(o) for o in objs)))
save(s/'sections.json',dict(sha256=sha(s/NAME),sections=erosion))
