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
    if prefix in new:return prefix
    k,=[i for i in new if i.startswith(prefix)]
    return k
# Track the terminals of each inherited section on the indicated copper layer.
split=r['splits']
assert all(i in old and all(k not in old for k in keys)for i,keys in split.items())
shift={}
for i,t in old.items():
    if via(t) or i not in m['edits']:continue
    chain=[new[k] for k in [i]+split.get(i,[])]
    assert all(x.GetEnd()==y.GetStart() for x,y in zip(chain,chain[1:]))
    for x,y in [(t.GetStart(),chain[0].GetStart()),(t.GetEnd(),chain[-1].GetEnd())]:
        shift[i,key(t.GetNetname(),xy(x))]=xy(y)
r['sections']=[]
for row in previous['sections']:
    n=row['net']
    def translated(x):
        if isinstance(x,str):return x
        if isinstance(x,list):
            i,=[k for k,t in old.items() if via(t) and t.GetNetname()==n and t.GetPosition()==vec(x)]
            assert new[i].GetNetname()==n and new[i].FlashLayer(b.GetLayerID(row['layer']))
            return xy(new[i].GetPosition())
        pt=x['point']
        choices={shift[i,key(n,pt)] for k in row['only'] for i in [find(k)] if (i,key(n,pt)) in shift}
        assert len(choices)<=1
        z=next(iter(choices)) if choices else pt
        return dict(point=z) if isinstance(x,dict) else z
    ids=[k for i in row['only'] for k in [i]+split.get(i,[])]
    r['sections'].append(dict(label=row['label'],net=n,layer=row['layer'],radius_um=row['radius_um'],only=ids,ends=list(map(translated,row['ends']))))
for i,t in new.items():
    if i not in m['edits'] or via(t):continue
    r['sections'].append(dict(label='segment '+i[:8],net=t.GetNetname(),layer=b.GetLayerName(t.GetLayer()),radius_um=int(t.GetWidth()/2000)-1,only=[i],ends=[dict(point=xy(x)) for x in (t.GetStart(),t.GetEnd())]))
def series(label,net,side,rad,strokes):
    ids=[find(i)for i in strokes]
    x=new[ids[0]].GetStart()
    z=new[ids[-1]].GetEnd()
    r['sections'].append(dict(label=label,net=net,layer=side,radius_um=rad,only=ids,
                              ends=[dict(point=xy(x)),dict(point=xy(z))]))
# Require continuous width on each new trunk, including the elbows.
for number,row in enumerate(read(W/'actions.json')):
    if row[0]!='track':continue
    from uuid import uuid5,NAMESPACE_URL
    strokes=[str(uuid5(NAMESPACE_URL,'phoenix/rk3562/'+r['stage']+'/'+str(number)+'/'+str(j))) for j in range(len(row[-1])-1)]
    series(r['stage']+' trunk '+str(number),row[1],b.GetLayerName(new[strokes[0]].GetLayer()),int(row[3]/2)-1,strokes)
# Independently follow the real terminal order through variable-width sections.
def measured(name,ids):
    keys=[find(k) for k in ids.split()]
    items=[new[i]for i in keys]
    start,=[x for x in (items[0].GetStart(),items[0].GetEnd()) if x not in (items[1].GetStart(),items[1].GetEnd())]
    here=start
    for t in items:
        assert t.GetNetname()==items[0].GetNetname() and t.GetLayer()==items[0].GetLayer()
        assert here in (t.GetStart(),t.GetEnd())
        here=t.GetEnd() if here==t.GetStart() else t.GetStart()
    r['sections'].append(dict(label='south '+name,net=items[0].GetNetname(),layer=b.GetLayerName(items[0].GetLayer()),
         radius_um=min(t.GetWidth()//2000-1 for t in items),only=keys,ends=[dict(point=xy(x)) for x in (start,here)]))
def conduct(label,net,side,rad,strokes,ends):
    ids=[find(k) for i in strokes.split() for k in [i]+split.get(find(i),[])]
    r['sections'].append(dict(label=label,net=net,layer=side,radius_um=rad,only=ids,ends=ends))
def at(short):
    return xy(new[find(short)].GetPosition())
def start(short):
    return dict(point=xy(new[find(short)].GetStart()))
def finish(short):
    return dict(point=xy(new[find(short)].GetEnd()))
# Recheck each parent object across every added bend of its split.
for first,more in sorted(split.items()):
    x=new[first]
    series(r['stage']+' series '+first[:8],x.GetNetname(),b.GetLayerName(x.GetLayer()),x.GetWidth()//2000-1,[first]+more)
# Follow the two wide paths through their intersections and the last
# 600 um terminal. On In2 the original axes stop 70 um apart.
main="23652552 d8241de8 23c91187 50fa6963 0a3f311a a76ffeab f2de2961 e36592a7"
tip="b153eb05 e3d715e6 9f60b0aa"
face="8f9e84ab bb4cc550 54c85ced c2da5915 00aaa7d5 98af6d5e 159c41d7 a51cfb63 8104c2ca 6a56772f"
for code in ('e36592a7','b153eb05'):
    k=find(code)
    assert new[k].GetEnd()==old[k].GetEnd()
assert math.dist(tuple(new[find('e36592a7')].GetEnd()),tuple(new[find('b153eb05')].GetEnd()))==70000
for label,layer,radius,ids,a0,z0 in [
    ('F north','F.Cu',524,face,finish('8f9e84ab'),finish('6a56772f')),
    ('F terminal','F.Cu',299,'21c50e4e '+face,finish('21c50e4e'),finish('6a56772f')),
    ('In2 north','In2.Cu',524,main,start('23652552'),finish('e36592a7')),
    ('In2 east','In2.Cu',524,tip,finish('b153eb05'),finish('9f60b0aa')),
    ('In2 bridge','In2.Cu',523,main+' '+tip,start('23652552'),finish('9f60b0aa')),
    ('In2 terminal','In2.Cu',299,main+' '+tip+' d931d9f4',start('23652552'),finish('d931d9f4'))]:
    conduct('PHY feed '+label,'+3V3_PHY',layer,radius,ids,[a0,z0])
for row in r['legs']:
    net,side,rad,strokes,ends=row
    conduct(r['stage']+' '+side+' '+strokes[0][:8],net,side,rad,' '.join(strokes),[at(x) if not '.' in x else x for x in ends])
for label,net,side,rad,strokes,ends in r.get('rails',[]):
    conduct(label,net,side,rad,strokes,[{'start':start,'end':finish,'via':at}[e[0]](e[1]) if type(e)==list else e for e in ends])
assert len(r['sections'])>len(previous['sections'])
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
        objs=[new[find(k)] for k in row['only']]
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
