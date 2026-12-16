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
for label,net,side,rad,strokes in (
 ('A0 north','LPDDR4_A0_B','B.Cu',37,['984a7fce','6205cf3a','46219b39','f95110c7','a8288454']),
 ('EXP east','EXP_GPIO2','In3.Cu',99,['3811e9ae','78f18f1b','e9d799f5','57f33cbd','765043ec']),
 ('3V3 rear','EMMC_3V3','B.Cu',249,['e98bda20']),
 ('3V3 feed','EMMC_3V3','In3.Cu',249,['60157777']),
 ('1V8 IO','EMMC_IO_1V8','B.Cu',99,['fddb42f9','97e828b3']),
 ('1V8 SYS','+1V8_SYS','B.Cu',249,['1a2053dd','57b601e2','981cb2fd','a04ed4bb','829475fa','71312e92','a6e03f8f','b73d1c5f']),
 ('1V1 F','+1V1_LPDDR4','F.Cu',299,['39e286d6']),
 ('1V1 In3','+1V1_LPDDR4','In3.Cu',299,['7331b460']),
 ('1V1 In2','+1V1_LPDDR4','In2.Cu',249,['700ed0c3','3f38b298','46147d04']),
 ('A1 west','LPDDR4_A1_B','B.Cu',37,['fce44a26','8d2bac2d','8b53a9ff',*split[find('8b53a9ff')],'ab202f4c','081ca338','4734a554','3182fba8','4dac61c5']),
 ('A0 west','LPDDR4_A0_B','F.Cu',37,['d8fe3835','f252bb7e','eb82bae9','b350a455']),
 ('DQ7 outer','LPDDR4_DQ7_B','F.Cu',37,['62bc33d2','ce6298ce','c9f92eb0','f0068471','a6061094','67b8c576',*split[find('67b8c576')]]),
 ('DQ5 cross','LPDDR4_DQ5_A','In2.Cu',37,['b29d2e88','a623dc28',*split[find('a623dc28')],'217cc98d']),
 ('DQ2 inner','LPDDR4_DQ2_B','In2.Cu',37,['8b38ce42','b1d3998a','ec7bcf36','cb0444fe','1093d86a']),
 ('DQ1 inner','LPDDR4_DQ1_B','In3.Cu',37,['fb2a64ff','f20ff7e9']),
 ('PMIC SW2','PMIC_SW2','F.Cu',99,['e6adbd21','e06b6a11','214b9b63']),
 ('GPU west','VDD_GPU','F.Cu',199,['e68ec91d','11de4a84']),
 ('IO east','EMMC_IO_1V8','B.Cu',174,['905f00b5','12e7d723']),
 ('ZQ reference','LPDDR4_ZQ_240R','F.Cu',99,['e31bd9a5']),
 ('SYS 1V8 east','+1V8_SYS','B.Cu',299,['225ff1ab','09c58496']),
 ('SYS 1V8 drop','+1V8_SYS','In3.Cu',299,['c092d2f4','1197584b']),
 ('A1 north','LPDDR4_A1_B','In2.Cu',37,['f1f09b4f','a686d4b5','892a148f','5df1a555','3ed02125']),
 ('1V1 first','+1V1_LPDDR4','In2.Cu',249,['1af35fe5','1291d7f4']),
 ('1V1 second','+1V1_LPDDR4','In2.Cu',249,['e84b7e0e','97dd546a']),
 ('DQ1 east','LPDDR4_DQ1_B','In3.Cu',37,['bcc1be1b','ca1aa763','badbada9','184b7f93','b044b213','5113f47c','5f16a204','90ce9b98','c9aae684','2b63b11f']),
 ('DQ2 east','LPDDR4_DQ2_B','In3.Cu',37,['5ff1bdbf','c7801367','20c730b3','b01b8fd1','f059c283','2ad39272','97b6aaa9','d0f9df92'])):
    series(label,net,side,rad,strokes)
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
