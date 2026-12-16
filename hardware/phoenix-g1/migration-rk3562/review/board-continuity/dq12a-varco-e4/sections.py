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
for last,hole in [('28c904d2','f16f8003'),('1339fa7f','4a29ca3c')]:
    conduct('R8005 fork '+hole,'GND','F.Cu',199,'9a82f031 6264768f '+last,['R8005.2',at(hole)])
    conduct('A1 return 400 '+hole,'GND','F.Cu',199,'9a82f031 6264768f '+last,[start('9a82f031'),at(hole)])
for label,net,side,rate,ids,e in [
    ('STRB front','EMMC_STRB','F.Cu',99,'1b271a04',['R8005.1',at('44d19fce')]),
    ('STRB back','EMMC_STRB','B.Cu',99,'65f32984',['U8001.H5',at('44d19fce')]),
    ('Reset back','EMMC_RESET_N','B.Cu',99,'c844229c',['U8001.K5',at('afb4c3cc')]),
    ('Reset inner','EMMC_RESET_N','In3.Cu',99,'043167c5 c128cd82',[at('afb4c3cc'),finish('c128cd82')]),
    ('M4 to C6 350','EMMC_IO_1V8','In2.Cu',174,'6950f39e 16f4ec9a 94d31089 485c2179 a2d0cbfa',[at('eed9064d'),at('37e6fb0f')]),
    ('DM1 front','LPDDR4_DM1_A','F.Cu',37,'0a4065b7 f42b70e7',['U1.A2',at('f7422d4f')]),
    ('DM1 back','LPDDR4_DM1_A','B.Cu',37,'d960f6f1 75fae82f 4e1e269e',[start('d960f6f1'),at('f7422d4f')]),
    ('LPDDR feed 300','+1V1_LPDDR4','F.Cu',149,'06b02e63 a7d608c3 cfe9e16e 623b0ca1 642cec34',[start('642cec34'),at('798a295b')]),
    ('LPDDR feed 500','+1V1_LPDDR4','In2.Cu',249,'79eb04da aa42ce7e 7e5172d7 5d22a890',[start('5d22a890'),at('798a295b')]),
    ('LPDDR bridge','+1V1_LPDDR4','F.Cu',174,'2bf3597b 4dde7a43 5faa6f33',[start('2bf3597b'),finish('5faa6f33')]),
    ('J12 branch','GND','F.Cu',149,'704f28ab 389e8967 7f2c1063 21b2a0a0',[start('704f28ab'),at('95127306')]),
    ('C1 ground','GND','F.Cu',149,'e70944ed 53f75733',['U2.C1',at('eabe5728')]),
    ('G1 ground','GND','F.Cu',149,'b50bcd62 ec40c211',['U2.G1',at('a585dbcc')]),
    ('T12 V12','GND','F.Cu',124,'e3a042d0 48c80b17 4090f477',[start('e3a042d0'),finish('4090f477')]),
    ('T12 P12','GND','F.Cu',99,'e3a042d0 bf65e3de 1ea7e616',[start('e3a042d0'),start('bf65e3de')]),
    ('LCD supply gap','LCD_BL_PWM','F.Cu',99,'e50f5770 fdaf45ab',[start('fdaf45ab'),finish('e50f5770')]),
    ('1V8 bridge','+1V8_SYS','B.Cu',249,'73995e85 ebd95421 d1e57a1c 861074a5 afc66d51 ebe68038',[start('73995e85'),finish('ebe68038')]),
    ('A0 through E4','LPDDR4_A0_A','In3.Cu',37,'5f1f5aa6 86fc03fe',[start('5f1f5aa6'),finish('86fc03fe')]),
    ('A1 through E4','LPDDR4_A1_A','In3.Cu',99,'aac18868 437cf2a8 1e14e766',[start('aac18868'),finish('1e14e766')]),
    ('DQ9 through BGA','LPDDR4_DQ9_A','B.Cu',37,'d0d49deb 24675f78 feb65023 7aee0275 95c5be2a 574894cf 972ffbf8 0c5c43e9',[start('d0d49deb'),finish('0c5c43e9')])]:
    conduct(label,net,side,rate,ids,e)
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
