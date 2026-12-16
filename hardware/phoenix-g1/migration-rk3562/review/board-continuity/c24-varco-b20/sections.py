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
        pt=x['point'] if isinstance(x,dict) else x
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
launch=r['signal_vias'][0]
conduct('C24 to C25','GND','F.Cu',99,r['cuts'][0][0],['U1.C24','U1.C25'])
conduct('DQ0_B to the west','LPDDR4_DQ0_B','F.Cu',37,' '.join(r['launch']),['U1.B22',at(launch)])
conduct('DQ0_B to the pending via','LPDDR4_DQ0_B','In3.Cu',37,' '.join(r['inner']),[at(launch),at('dcc7a183')])
conduct('DQ1_B around A20','LPDDR4_DQ1_B','F.Cu',37,'013ae08a',['U1.B20',at('4e096641')])
conduct('DQ2_B approach','LPDDR4_DQ2_B','In3.Cu',37,'d0f9df92',[start('d0f9df92'),at('0712077c')])
conduct('CLK front sweep','EMMC_CLK','F.Cu',99,'8af68251 06ddf810 a0ef2451 ceb962d8',[start('8af68251'),at('27b0e44d')])
conduct('D0 to resistor','EMMC_D0','B.Cu',99,'c5e62fcb',[at('8574f52a'),'R8001.2'])
conduct('D0 branch','EMMC_D0','In2.Cu',99,'8a1344cb',[start('8a1344cb'),at('8574f52a')])
conduct('R8001 to C8002','EMMC_IO_1V8','B.Cu',249,'a44f79f7 c9b5f395',['R8001.1','C8002.1'])
conduct('C8002 feed','EMMC_IO_1V8','B.Cu',249,'4b179d1f aa6dd48b',[start('4b179d1f'),finish('aa6dd48b')])
for part,strokes,k in [('C8002','11e03bbc ce7883cd','826f86d8'),('C8004','aad8e39e','e8f79e6b'),('C8006','85fbfcc7','89e1d089')]:
    conduct(part+' return','GND','B.Cu',99,strokes,[part+'.2',at(k)])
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
