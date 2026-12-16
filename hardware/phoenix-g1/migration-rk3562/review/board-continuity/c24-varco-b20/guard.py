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
def low(rows):
    return min(rows,default=None)
def check_margins():
    out={}
    for section in ('tracks','contacts'):
        row=m[section].values()
        out[section+'_copper']=low(x['copper']['residual_um'] for x in row)
        out[section+'_drill']=low(x['hole_residual_gap_required'][0] for x in row)
    vias=m['vias'].values()
    for key in ('rings','hole_to_copper'):
        out[key]=low(y['residual_um'] for x in vias for y in x[key].values())
    for key in ('land_residual_gap_required','drill_residual_gap_required'):
        out[key]=low(x[key][0] for x in vias)
    out['annulus_beyond_100']=low(x['radial_annulus_um']-100 for x in vias)
    real=[v['excellon'] for v in vias]
    out['plotted_drill_copper']=low(y['residual_um'] for x in real for y in x['hole_to_copper'].values())
    for key in ('land_residual_gap_required','drill_residual_gap_required'):
        out['plotted_'+key]=low(x[key][0] for x in real)
    out['plotted_annulus_beyond_100']=low(x['minimum_annulus_um']-100 for x in real)
    out['courtyard']=low(round(x[0]*1000,6) for x in m['courtyards'].values())
    assert all(v is None or v>=0 for v in out.values()),out
    return out

minimum=check_margins()
changed=m['edits']
tracked={i for i in changed if i in new}
assert tracked==set(m['vias'])|set(m['tracks'])
assert m['returns']['common_ground']>=m['returns']['previous_common_ground']
for i in m['vias']:
    if new[i].GetNetname()=='GND':
        assert all(new[i].FlashLayer(l) and reference(b,l).Contains(new[i].GetPosition()) for l in (pcb.In1_Cu,pcb.In4_Cu))
        assert uid(land('U4.69')) in {uid(o) for o in b.GetConnectivity().GetConnectedItems(new[i])}
# Cross-check identifiers in reservations against both deletions and edits.
rows=[row for row in (ROOT.parent.parent/'BACKLOG.md').read_text().splitlines() if row.startswith('| ') and
      ('| In lavorazione |' in row or '| Pronto per integrazione |' in row)]
held=set(re.findall(r'[0-9a-f]{8}-[0-9a-f-]{27}', '\n'.join(rows)))
assert not held.intersection(changed)
def extent(row):
    if 'at' in row:
        x,y=row['at']
        # Include the antipad of the via on both reference layers.
        rad=max(row['diameter']/2+.201,row['drill']/2+.251)/math.cos(math.pi/24)
        return x-rad,y-rad,x+rad,y+rad
    x,y=row['start'];u,v=row['end'];rad=row['width']/2
    return min(x,u)-rad,min(y,v)-rad,max(x,u)+rad,max(y,v)+rad
def extents():
    for ch in changed.values():
        for row in ch.values():
            if row:yield extent(row)
    for f in m['components'].values():
        for row in f.values():
            for n,net,(x,y) in row['pads'].values():
                yield x-1,y-1,x+1,y+1
bounds=list(extents())
def separation(box,window):
    x,y,u,v=box
    a,c,g,h=window
    return math.hypot(max(0,x-g,a-u),max(0,y-h,c-v))
reserved={}
# The axis bounding box of the old 45 degree line crosses G9. Check
# the whole swept capsule against each window, even on removed strokes.
def true_separation(window):
    x,y,u,v=window
    corners=[(x,y),(x,v),(u,v),(u,y)]
    edges=list(zip(corners,corners[1:]+corners[:1]))
    for ch in changed.values():
        for row in ch.values():
            if not row:continue
            if 'at' in row:
                yield separation(extent(row),window)
                continue
            a,z=row['start'],row['end']
            if any(x<=h<=u and y<=k<=v for h,k in (a,z)):
                yield -row['width']/2
            else:
                yield min(film.segment_distance(a,z,f,g) for f,g in edges)-row['width']/2
    for ch in m['components'].values():
        for row in ch.values():
            for n,net,(xx,yy) in row['pads'].values():
                if row['ref']=='U8001':
                    ball=land('U8001.'+n)
                    assert ball.GetShape()==pcb.PAD_SHAPE_CIRCLE and ball.GetSize().x==ball.GetSize().y==250000
                    yield separation((xx,yy,xx,yy),window)-.125
                else:
                    yield separation((xx-1,yy-1,xx+1,yy+1),window)
for key,box in [('AON_West',(9.55,21.35,10.15,22.25)),('U2_G9',(31.75,4.90,34.60,7.10)),('U2_T9',(29.10,9.90,32.75,12.65))]:
    reserved[key]=min(true_separation(box))
    assert reserved[key]>0,(key,reserved[key])
for short,width in [('b6b16073',.35),('f74f0b8a',.25),('3025db81',.40),('4751da88',.35)]:
    obj,=[t for i,t in new.items() if i.startswith(short)]
    assert uid(obj) not in changed
    axis=xy(obj.GetStart()),xy(obj.GetEnd())
    reserved['AON_'+short]=min((film.segment_distance(*axis,xy(t.GetStart()),xy(t.GetEnd()))-width/2-
               (t.GetWidth(pcb.In3_Cu)/2e6+.20 if via(t) else t.GetWidth()/2e6+.20)
               for t in (new[i] for i in tracked) if via(t) or t.GetLayer()==pcb.In3_Cu),default=None)
    assert reserved['AON_'+short] is None or reserved['AON_'+short]>=0
def keepout(t):
    radius=t.GetWidth(pcb.F_Cu)/2e6 if via(t) else t.GetWidth()/2e6
    return film.point_segment((70.2,34),xy(t.GetStart()),xy(t.GetEnd()))-radius-2.711
reserved['H8105']=min(keepout(new[i]) for i in tracked)
assert reserved['H8105']>=0
# Include the F10 escape and identities of the mechanically/thermally reserved via.
old=load(ROOT/r['source']/NAME)
tracks0={uid(t):t for t in old.GetTracks()}
def exact(key,source=new):
    t,=[o for i,o in source.items() if i.startswith(key)]
    return t
ep=exact('daaf8f3c')
assert uid(ep) not in changed and xy(ep.GetPosition())==(63.7,31.0) and ep.GetDrillValue()==300000
assert uid(exact('6736d79c')) not in changed
F,B,I2,I3=pcb.F_Cu,pcb.B_Cu,pcb.In2_Cu,pcb.In3_Cu
def strips(table,net,side):
    return [t for t in table.values() if not via(t) and t.GetLayer()==side and t.GetNetname()==net]
def span(t):
    return math.dist(xy(t.GetStart()),xy(t.GetEnd()))
def totals(table,net):
    return {b.GetLayerName(side):sum(span(t) for t in strips(table,net,side)) for side in (F,I2,I3,B)}
retained={}
def node(t):
    return tuple(xy(t.GetPosition()))
previous=read(ROOT/r['source']/'guard.json')
assert previous['sha256']==r['sha256']
assert sha(ROOT/r['source']/NAME)==r['sha256']
feeds=read(ROOT/'cmd-portico'/'vincoli.json')['power_vias']
assert feeds==previous['power_vias']
for k in ('8253a795','97c86a3e','a2c3f105','a72bb677'):
    assert uid(exact(k)) not in changed
for v in feeds:
    assert v['uuid'] not in changed and v['uuid'] in new
# Check the upper mounting hole in addition to H8105.
def north(t):
    radius=t.GetWidth(pcb.F_Cu)/2e6 if via(t) else t.GetWidth()/2e6
    return film.point_segment((53,4),xy(t.GetStart()),xy(t.GetEnd()))-radius-2.711
reserved['north_53_4']=min(north(new[i]) for i in tracked)
assert reserved['north_53_4']>=0
# Keep the In3 power reservations and drill clearance even at the pre-reviewed widths.
def reserve_rail(key,net,diameter,axis=None,base=1000000):
    item=exact(key)
    assert item.GetNetname()==net and item.GetLayer()==I3 and item.GetWidth()==base
    assert uid(item) not in changed and uid(item) in held
    ends=(xy(item.GetStart()),xy(item.GetEnd()))
    if axis is None:axis=ends
    assert all(film.point_segment(point,*ends)<1e-7 for point in axis)
    values=[]
    for i in sorted(tracked):
        t=new[i]
        if via(t):
            d=film.point_segment(node(t),*axis)-diameter/2
            values.append((d-t.GetDrillValue()/2e6-.25,i,'drill'))
            x,y=m['vias'][i]['excellon']['centre']
            values.append((film.point_segment((x,-y),*axis)-diameter/2-t.GetDrillValue()/2e6-.25,i,'plotted'))
            if t.FlashLayer(I3):values.append((d-t.GetWidth(I3)/2e6-.2,i,'ring'))
        elif t.GetLayer()==I3:
            start,end=xy(t.GetStart()),xy(t.GetEnd())
            d=film.segment_distance(*axis,start,end)-diameter/2
            values.append((d-t.GetWidth()/2e6-.2,i,'track'))
    prior,=[v for v in previous['future'] if v['uuid']==uid(item)]
    assert prior['net']==net and prior['width_mm']==diameter and list(map(tuple,prior['axis']))==list(axis)
    if not values:
        # Only external copper changed. All holes, rings, and In3 conductors
        # are byte-for-byte identical in the geometric comparison.
        assert all(not via(t) and t.GetLayer()!=I3 for t in (new[i] for i in tracked))
        assert not (tracks0.keys()-new.keys())
        assert not any(v['before'] for v in changed.values())
        distance,key0,kind=prior['limiting']
        assert key0 in new and key0 not in changed
        if kind=='track':
            ref=new[key0]
            assert ref.GetLayer()==I3
            measured=film.segment_distance(*axis,xy(ref.GetStart()),xy(ref.GetEnd()))-diameter/2-ref.GetWidth()/2e6-.2
            assert abs(measured-distance)<1e-8
        values.append((distance,key0,kind))
    assert min(values)[0]>=0,min(values)
    reserved[net+'_'+key]=min(values)[0]
    return dict(uuid=uid(item),net=net,width_mm=diameter,axis=axis,limiting=min(values))
# Use the full indicated centreline intervals, including rounded ends. Even the
# 1.25 mm width is checked at the GND via specified as a 1.20 mm section.
future=[reserve_rail('911b0f10','+5V_MAIN',2.,((22.,35.30),(43.,35.30)),1500000),
        reserve_rail('aac87709','+5V_MAIN',.60,base=300000),
        reserve_rail('a683aaed','+5V_MAIN',1.25),
        reserve_rail('5fbf4cea','+5V_MAIN',1.05),
        reserve_rail('27167b37','+5V_MAIN',1.08),
        reserve_rail('83fba8e7','+5V_MAIN',1.10),
        reserve_rail('e9ab9573','+5V_ADDON',1.20),
        reserve_rail('0fc2156a','+5V_MAIN',1.40,((65.5,13.8),(61.8,17.5)))]
assert all((v['after'] or v['before'])['net'] not in ('WIFI_RF','WIFI_ANT','+5V_ADDON') for v in changed.values())
assert not any(t.GetNetname() in ('+5V_MAIN','+5V_ADDON') and uid(t) in changed for t in tracks0.values())
assert not any(t.GetNetname() in ('+5V_MAIN','+5V_ADDON') and uid(t) in changed for t in new.values())
assert not m['returns']['worse']
assert {row['after']['ref'] for row in m['components'].values()}=={'C8002','R8001'}
assert {v['pad'] for v in m['contacts'].values()}=={'C8002.1','C8002.2','R8001.1','R8001.2'}
assert not held.intersection(m['components'].keys()|m['contacts'].keys())
for key,entry in m['components'].items():
    x,y=entry['before'],entry['after']
    assert all(x[k]==y[k] for k in ('ref','value','layer','degrees'))
    assert x['layer']=='B.Cu' and x['degrees']==180
    assert y['site']=={'C8002':[45.54,10.9],'R8001':[45.282,11.84]}[y['ref']]
    assert x['pads'].keys()==y['pads'].keys()
    for i,land0 in x['pads'].items():
        land1=y['pads'][i]
        assert land0[:2]==land1[:2]
        assert all(abs(q-z-u+v)<1e-8 for q,z,u,v in zip(land1[2],land0[2],y['site'],x['site']))
assert minimum['courtyard']>=9.99
lost={k:v for h in m['planes'].values() for k,v in h['hits'].items() if v['current']['outside_local_antipads_um2']>0}
exposed={k:v for k,v in m['coverage'].items() if v['outside_local_antipads_um2']>0}
assert not exposed and not lost
for i,t in tracks0.items():
    u=new[i]
    if not via(t):
        assert u.GetWidth()==t.GetWidth() and t.GetLayer()==u.GetLayer()
        continue
    assert u.GetDrillValue()==t.GetDrillValue()
    assert (u.GetPosition()!=t.GetPosition())==(i[:8] in r['moves'])
    assert u.GetViaType()==t.GetViaType() and (u.TopLayer(),u.BottomLayer())==(t.TopLayer(),t.BottomLayer())
    contact=set()
    for layer in (F,B,pcb.In1_Cu,I2,I3,pcb.In4_Cu):
        assert t.GetWidth(layer)==u.GetWidth(layer)
        was=old.GetConnectivity().IsConnectedOnLayer(t,layer)
        live=b.GetConnectivity().IsConnectedOnLayer(u,layer)
        if i.startswith('dcc7a183'):
            assert was==(layer==F) and live==(layer==I3)
        else:
            assert was==live,(i,layer)
        if t.FlashLayer(layer)!=u.FlashLayer(layer):
            assert i[:8] in r['rings'] and t.FlashLayer(layer) and not u.FlashLayer(layer) and not was
        if i in m['vias']:
            if live:contact.add(layer)
            assert not live or u.FlashLayer(layer)
    if i in m['vias']:
        planes={pcb.In1_Cu,pcb.In4_Cu}
        expect={'16a61bc1':planes,'4e096641':{F,I3},'6154642e':{F,B},'826f86d8':planes|{B},
                '8574f52a':{I2,B},'89e1d089':planes|{B},'c3ff2ffb':{F,B},'e8f79e6b':planes|{B}}
        assert all(t.FlashLayer(l)==u.FlashLayer(l) for l in b.GetEnabledLayers().CuStack())
        assert contact==expect[i[:8]]
        assert t.GetNetname()==u.GetNetname()
assert {i[:8] for i in m['vias'] if i in tracks0}==set(r['moves']+r['rings'])
assert set(m['vias'])-set(tracks0)==set(r['signal_vias']+r['ground_vias'])
assert m['returns']['common_ground']==m['returns']['previous_common_ground']+len(r['ground_vias'])
for hole,center in [('H8103',(21.,3.)),('H8104',(20.25,9.))]:
    reserved[hole]=min(film.point_segment(center,xy(t.GetStart()),xy(t.GetEnd()))-2.711-
          (max(t.GetWidth(F)/2e6+.201,t.GetDrillValue()/2e6+.251)/math.cos(math.pi/24)
           if via(t) else t.GetWidth()/2e6) for t in (new[i]for i in tracked))
    assert reserved[hole]>0
# Edge.Cuts is the straight y=0 outline along the northern routing corridor.
settings=read((s/NAME).with_suffix('.kicad_pro'))['board']['design_settings']['rules']
gap=settings['min_copper_edge_clearance']
assert gap>=.25
reserved['north_edge']=min(min(xy(t.GetStart())[1],xy(t.GetEnd())[1])-gap-
      (t.GetWidth(F)/2e6 if via(t) else t.GetWidth()/2e6) for t in (new[i]for i in tracked))
assert reserved['north_edge']>0
save(s/'guard.json',dict(sha256=sha(s/NAME),reserved=reserved,minimum=minimum,lost=lost,exposed=exposed,future=future,power_vias=feeds))
