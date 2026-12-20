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
    return {b.GetLayerName(side):sum(span(t) for t in strips(table,net,side)) for side in (F,pcb.In1_Cu,I2,I3,pcb.In4_Cu,B)}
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
assert not held.intersection(m['components'].keys()|m['contacts'].keys())
lost={k:v for h in m['planes'].values() for k,v in h['hits'].items() if v['current']['outside_local_antipads_um2']>0}
exposed={k:v for k,v in m['coverage'].items() if v['outside_local_antipads_um2']>0}
moves={t[1]for t in read(W/'actions.json') if t[0]=='move'}
rings={t[1]for t in read(W/'actions.json') if t[0]=='functional'}
for i,t in tracks0.items():
    u=new[i]
    assert u.GetNetname()==t.GetNetname()
    if not via(t):
        assert u.GetWidth()==t.GetWidth() and t.GetLayer()==u.GetLayer()
        continue
    assert u.GetDrillValue()==t.GetDrillValue()
    assert (u.GetPosition()!=t.GetPosition())==(i in moves)
    assert u.GetViaType()==t.GetViaType() and (u.TopLayer(),u.BottomLayer())==(t.TopLayer(),t.BottomLayer())
    contact=set()
    for layer in (F,B,pcb.In1_Cu,I2,I3,pcb.In4_Cu):
        assert t.GetWidth(layer)==u.GetWidth(layer)
        was=old.GetConnectivity().IsConnectedOnLayer(t,layer)
        live=b.GetConnectivity().IsConnectedOnLayer(u,layer)
        if i in r['resolutions']:
            v=read(s/'verifica.json')['resolved_vias'][i]
            assert was==(b.GetLayerName(layer) in v['before']['connected_layers'])
            assert live==(b.GetLayerName(layer) in v['after']['connected_layers'])
            assert not was or live
            assert t.FlashLayer(layer)==u.FlashLayer(layer)
            assert t.GetPosition()==u.GetPosition() and i not in changed
        else:
            assert was==live,(i,layer)
        if t.FlashLayer(layer)!=u.FlashLayer(layer):
            assert i in rings and t.FlashLayer(layer) and not u.FlashLayer(layer) and not was
        if i in m['vias']:
            if live:contact.add(layer)
            assert not live or u.FlashLayer(layer)
    if i in m['vias']:
        assert len(contact)>=2
        if t.GetNetname()=='GND':
            assert {pcb.In1_Cu,pcb.In4_Cu}<=contact
        if i in rings:
            expected=contact
            if i==exact('e346a588').m_Uuid.AsString():
                # The +1V1 through via at D8 keeps both outer lands. Only its
                # F.Cu and In2.Cu layers carry current, exactly as on the parent.
                assert contact=={F,I2} and t.GetNetname()=='+1V1_LPDDR4'
                assert t.FlashLayer(B) and not old.GetConnectivity().IsConnectedOnLayer(t,B)
                assert u.Padstack().UnconnectedLayerMode()==pcb.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END
                expected=contact|{B}
            assert {l for l in b.GetEnabledLayers().CuStack() if u.FlashLayer(l)}==expected
            assert any(t.FlashLayer(l)!=u.FlashLayer(l) for l in b.GetEnabledLayers().CuStack())
        else:
            assert all(t.FlashLayer(l)==u.FlashLayer(l) for l in b.GetEnabledLayers().CuStack())
        assert t.GetNetname()==u.GetNetname()
assert {i for i in m['vias'] if i in tracks0}==moves|rings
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
# Split and moved power branches keep the same copper and hole rules.
# Test the whole branch as well as the net growth budget.
assert len(m['courtyards'])==len(m['components']) and len(m['contacts'])==sum(len(v['after']['pads'])for v in m['components'].values())
assert not (held & set(changed))
info=read(ROOT/r['source']/'budget.json')
budgets={}
for n in sorted({(x['after']or x['before'])['net'] for x in changed.values()}):
    pre=totals(tracks0,n)
    post=totals(new,n)
    inc=round(1000*(sum(post.values())-sum(pre.values())),6)
    caps={s:info[s][n] for s in ('remaining_growth_um','incremental_spare_um') if n in info[s]}
    budgets[n]=dict(old_mm=pre,new_mm=post,delta_um=inc,spare_um={s:round(v-inc,6)for s,v in caps.items()})
joins={}
for i in r['signal_vias']+r['ground_vias']:
    t=new[i]
    contact=[b.GetLayerName(layer)for layer in b.GetEnabledLayers().CuStack() if b.GetConnectivity().IsConnectedOnLayer(t,layer)]
    assert len(contact)>=2
    pads={o.GetParentFootprint().GetReference()+'.'+o.GetNumber() for o in b.GetConnectivity().GetConnectedItems(t) if isinstance(o,pcb.PAD)}
    assert len(pads)>=2
    if i in r['signal_vias']:
        assert t.GetNetname()=='LPDDR4_DQ1_A' and pads=={'U1.B8','U2.C2'}
        assert set(contact)=={'In3.Cu', ('B.Cu','F.Cu')[r['signal_vias'].index(i)]}
    joins[i]=dict(net=t.GetNetname(),position=xy(t.GetPosition()),contact=contact,count=len(pads),
                  nearest_ground=m['vias'][i]['nearest_ground_mm'])
assert all(v is None or v>=0 for v in minimum.values()),minimum
cam=read(s/'cam.json')
assert cam['sha256']==sha(s/NAME)
assert all(row is None or row[0]>=0 for row in cam['minimum_residual_um'].values())
assert not m['returns']['worse']
assert all(not v['nearest_ground_mm'] or v['nearest_ground_mm'][0]<1.80 for v in m['vias'].values())
assert all(g>=0 for v in budgets.values() for g in v['spare_um'].values())
assert totals(new,'+5V_MAIN')==totals(tracks0,'+5V_MAIN')
assert all(x['after']['ref']==x['before']['ref'] and x['after']['layer']==x['before']['layer'] for x in m['components'].values())
# Distinguish an existing void from a new loss of reference. Intersect
# each affected item with its own filled plane on each of the two builds.
projections=read(s/'projection.json')
assert projections['sha256']==sha(s/NAME)
assert not projections['additional']
assert projections['native_projection']==projections['selector_projection']
delta=projections['object_delta']
assert set(lost)|set(exposed)<={k[:36]for k in delta}
for k,row in delta.items():
    assert row['additional_um2']==0,(k,row)
    if row['after_um2']>row['before_um2']:
        if 'retained_on_parent_um2' in row:
            assert k.startswith('d0850378') and row['net']=='LCD_SCLK'
            assert abs(row['old_edge']['distance_nm']-row['new_edge']['distance_nm'])<1
            assert sum(row['tangent_vertex_nm'][0])==sum(row['tangent_vertex_nm'][1])
        else:
            assert k[:36] not in changed and k[:36] not in m['contacts']
            assert max(d['max_nm'] for d in row['boundary'].values())<=1,(k,row)
    assert row['after_um2']==projections['native_projection'][k]['outside_local_antipads_um2']
assert projections['usb_tx1']['raw_new_um2']==0
save(s/'guard.json',dict(sha256=sha(s/NAME),reserved=reserved,minimum=minimum,lost=lost,exposed=exposed,
    future=future,power_vias=feeds,new_vias=joins,budgets=budgets,reference_delta=delta,release=True))
print('Margins and returns checked',len(tracked),len(joins),len(delta))
