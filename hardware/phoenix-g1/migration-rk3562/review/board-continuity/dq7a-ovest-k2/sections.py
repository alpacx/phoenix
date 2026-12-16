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
assert all(i not in held for i in m['components'])
actions=read(W/'actions.json')
layers=[pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu,pcb.B_Cu]
functional={uid(exact(key)):ls for act,key,_,ls in (z for z in actions if z[0] in ('functional','external'))}
for i,ls in functional.items():
    assert ls==[j for j,l in enumerate(layers) if new[i].FlashLayer(l)]
for obj in new.values():
    if not via(obj) or uid(obj) not in tracks0:continue
    prev=tracks0[uid(obj)]
    assert obj.GetDrillValue()==prev.GetDrillValue()
    for l in [pcb.F_Cu,pcb.B_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu]:
        if prev.FlashLayer(l) and not obj.FlashLayer(l):
            assert uid(obj) in functional
            assert not any(isinstance(t,pcb.PCB_TRACK) and not via(t) and t.GetLayer()==l
                           and t.HitTest(prev.GetPosition()) for t in tracks0.values() if t.GetNetname()==prev.GetNetname())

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
def path(net,side,start,stop,branch=None,through=None):
    """Walk every segment by its actual endpoints; the MDI0 tap has one side arm."""
    left=strips(new,net,side)
    taps=[]
    if branch:
        taps=[t for t in left if branch in [tuple(xy(t.GetStart())),tuple(xy(t.GetEnd()))]]
        assert len(taps)==1
        left.remove(taps[0])
        through,=[tuple(xy(p)) for p in (taps[0].GetStart(),taps[0].GetEnd()) if tuple(xy(p))!=branch]
    x=start
    total=0.
    centre=None
    along=[]
    while left and x!=stop:
        picked=[]
        for t in left:
            a,z=tuple(xy(t.GetStart())),tuple(xy(t.GetEnd()))
            if x in (a,z):
                picked.append((t,z if a==x else a))
        assert len(picked)==1,(x,picked)
        t,x=picked[0]
        along.append(uid(t))
        left.remove(t)
        total+=span(t)
        if x==through:
            assert centre is None
            centre=total
    assert x==stop and (not left or net in ['EXP_UART_TX','EXP_SPI_CS1_N','EXP_SPI_MISO','EXP_GPIO3','EXP_GPIO2','ETH_RESET_GPIO_N']),(stop,x)
    if through is None:
        return total,along
    assert 0<centre<total
    if not taps:
        return centre,total-centre,along
    return centre,total-centre,span(taps[0]),through,along+[uid(taps[0])]

r['sections']=[]
def add_section(label,n,l,radius,ids,places):
    r['sections'].append(dict(net=n,label=label,layer=b.GetLayerName(l),radius_um=radius,ends=places,only=ids))
lengths={}
def tag(j,k):
    return str(uuid5(NAMESPACE_URL,'phoenix/rk3562/'+r['stage']+'/'+str(j)+'/'+str(k)))
ramps=[]
for j,row in enumerate(read(W/'actions.json')):
    if row[0]!='track':continue
    _,net,l,w,pp=row
    side=[F,pcb.In1_Cu,I2,I3,pcb.In4_Cu,B][l]
    ids=[tag(j,k) for k in range(len(pp)-1)]
    for k,i in enumerate(ids):
        t=new[i]
        assert t.GetWidth()==round(1000*w) and t.GetLayer()==side
        assert all(tuple(x)==tuple(round(v*1000) for v in p) for x,p in [(t.GetStart(),pp[k]),(t.GetEnd(),pp[k+1])])
    if w>=550:
        ramps.append(dict(action=j,net=net,width_um=w,length_mm=sum(span(new[i]) for i in ids)))
    if net.startswith(('ETH_MDI0','ETH_MDI1','ETH_MDI2','ETH_MDI3')):continue
    points=[dict(point=[v/1000 for v in p]) for p in (pp[0],pp[-1])]
    add_section(str(j)+' '+net,net,side,int(w/2)-1,ids,points)
# Recompute the pre-existing series from each old endpoint and its new
# physical location. Pad names and the radii of the erosion tests are fixed.
previous=read(ROOT/r['source']/'sections.json')
assert sha(ROOT/r['source']/NAME)==r['sha256']
feeds=read(ROOT/'cmd-portico'/'vincoli.json')['power_vias']
assert feeds==previous['power_vias']
# Enforce the full width and shape of each edited primitive by itself.
for op in actions:
    if op[0]!='ends':continue
    _,key,net,x,y=op
    t=exact(key)
    base=tracks0[uid(t)]
    assert base.GetNetname()==t.GetNetname()==net and base.GetLayer()==t.GetLayer()
    assert base.GetWidth()==t.GetWidth()
    points=[dict(point=[v/1000 for v in p]) for p in (x,y)]
    for v,p in zip([t.GetStart(),t.GetEnd()],(x,y)):
        assert tuple(v)==tuple(round(c*1000) for c in p)
    add_section('segment '+key,net,t.GetLayer(),t.GetWidth()//2000-1,[uid(t)],points)
series=read(W/'series.json')
assert len(previous['sections'])==read(W/'route.json')['sections']
assert set(series)==tracks0.keys()-new.keys()
extra={}
transition={}
def position_key(net,pt):
    return net,tuple(round(v*1000000) for v in pt)
def replacement(i):
    extra_ids=r['extensions'].get(i,[])
    return extra_ids+[i] if i in r['prefixes'] else [i]+extra_ids
def remember(net,p0,p1):
    anchor=position_key(net,xy(p0))
    point=xy(p1)
    if anchor not in transition:transition[anchor]=point
    assert point==transition[anchor],(anchor,point,transition[anchor])
for i,t in tracks0.items():
    if i not in changed:continue
    ids=replacement(i)
    row=[new[v] for v in ids]
    assert all(o.GetNetname()==t.GetNetname() and via(o)==via(t) for o in row)
    n=t.GetNetname()
    if via(t):
        remember(n,t.GetPosition(),row[0].GetPosition())
        continue
    assert all(o.GetWidth()>=t.GetWidth() and o.GetLayer()==t.GetLayer() for o in row)
    assert all(x.GetEnd()==y.GetStart() for x,y in zip(row,row[1:]))
    if i in series:
        # The four source segments form a single unbranched In3 chain.
        # No inherited section uses one of their intermediate vertices.
        assert n=='EMMC_3V3' and not any(i in v['only'] for v in previous['sections'])
        continue
    remember(n,t.GetStart(),row[0].GetStart())
    remember(n,t.GetEnd(),row[-1].GetEnd())
for i,row in enumerate(previous['sections']):
    ids=[item for key in row['only'] for item in replacement(key)]
    assert row['only'] and all(k in tracks0 for k in row['only'])
    assert len(set(ids))==len(ids)
    assert row['verified_radius_um']==row['radius_um']
    def shifted(x):
        if isinstance(x,str):return x
        pt=x['point'] if isinstance(x,dict) else x
        alt=transition.get(position_key(row['net'],pt),pt)
        return dict(point=alt) if isinstance(x,dict) else alt
    ends=list(map(shifted,row['ends']))
    add_section(row['label'],row['net'],b.GetLayerID(row['layer']),row['radius_um'],ids,ends)
    if set(row['uuids']).intersection(set(changed)|m['contacts'].keys()) or ends!=row['ends']:
        extra[i]=dict(source=row['only'],source_ends=row['ends'],entry=len(r['sections'])-1)
# Test all six NPU spans at their inherited widths, including the translated C1623 pad.
assert sum(row['label'].startswith('NPU through ') for row in previous['sections'])==6
npu_path={k for row in previous['sections'] if row['label'].startswith('NPU through ') for k in row['only']}
assert len(npu_path)==35
assert {i for i,t in new.items() if t.GetNetname()=='VDD_NPU' and i in changed}<=npu_path|{uid(exact(k)) for k in ['01d5f130','487d86a6','41af15b8','47ba8720','ab43fc55','3c3e9f42','1353e987']}
assert not (npu_path-new.keys())
assert sum(row['label'].startswith('RX through ') for row in previous['sections'])==6
assert all(t.GetNetname()!='EXP_UART_RX' or uid(t) not in changed for t in tracks0.values())
link=exact('21c5ea38')
assert tuple(link.GetEnd())==(34056000,9600000)
assert tuple(exact('f7b8a71e').GetPosition())==(34100000,9600000)
assert uid(exact('f7b8a71e')) not in changed
assert uid(exact('b9a55964')) not in changed
assert any(row['label']=='U2 retained 450 um annulus' and row['only']==[uid(link)]
           and row['ends'][1]==[34.1,9.6] and row['radius_um']==249 for row in previous['sections'])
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

def at(k):return list(node(exact(k)))
def sample(n,l,w,kk,endpoints,legend):
    ids=[uid(exact(k)) for k in kk]
    assert all(new[i].GetWidth()>=2000*w and new[i].GetLayer()==l and new[i].GetNetname()==n for i in ids)
    add_section(legend,n,l,w,ids,endpoints)
def line(legend,keys):
    ids=[j for k in keys.split() for j in replacement(uid(exact(k)))]
    legs=[new[i] for i in ids]
    assert all(t.GetEnd()==u.GetStart() for t,u in zip(legs,legs[1:])),legend
    n=legs[0].GetNetname()
    layer=legs[0].GetLayer()
    ends=[dict(point=xy(x)) for x in [legs[0].GetStart(),legs[-1].GetEnd()]]
    sample(n,layer,min(t.GetWidth() for t in legs)//2000-1,ids,ends,legend)
n='LPDDR4_DQ7_A'
left,right=r['routes'][n]['barrels']
west,east=r['routes'][n]['bridges']
assert [uid(exact(k)) for k in ['468f9b90','1a0b7632']]==[left,right]
assert r['routes'][n]['sides']==[2,3,2]
legs=[t for t, in r['cuts']]
assert len(legs)==54
for i,j,l,start,end in [(0,27,I2,left,west),(27,43,I3,west,east),(43,54,I2,east,right)]:
    sample(n,l,37,legs[i:j],[at(start),at(end)],'DQ7_A '+str(i))
sample(n,F,49,['47800494'],['U2.B4',at(left)],'DQ7_A U2.B4 to start')
sample(n,F,37,['ed075966'],['U1.C6',at(right)],'DQ7_A U1.C6 to end')
cke='LPDDR4_CKE0_A'
line('CKE0_A west','0f6b7b2f 9600fae1 713d0207')
line('CKE0_A east','b0bb8e0d c34e69d3 3b1991f7')
sample(cke,I3,37,sorted(i for i,t in new.items() if not via(t) and t.GetNetname()==cke and t.GetLayer()==I3),
      [at('5f3bf7fa'),at('d3e9d497')],'CKE0_A middle')
line('VDD_CPU east','bd8c9d9a')
line('VDD_GPU elbow','5870fa9c 9f76b53f c0ff4c26 46eae0ae')
line('VDD_NPU In2 tap','47ba8720 ab43fc55 3c3e9f42 1353e987')
sample('VDD_CPU',B,199,['556fea14'],['C1604.1',at('a6169965')],'CPU C1604 to drill')
sample('VDD_CPU',B,249,['7704712b','a0916774','3d4e4bff'],['C1603.1','C1604.1'],'CPU C1603 to C1604')
sample('VDD_CPU',B,149,['325f27ba','306f46f3'],['C1603.1',dict(point=xy(exact('306f46f3').GetEnd()))],'CPU C1603 to south')
sample('GND',B,229,['e95f10f0','cfd1a510'],['C1603.2',at('cb90a86b')],'C1603 ground drill')
line('PWM bend','c96dfaca 007bb113 a0e58541 5ed938c5 fd3f929b 4742112d')
line('LCD_RESET_N launch','49cec851 9369725d 7e385cb8 3e327684 ec7bd47b c8d13e8f 58eaabf2 0bbacb37')
line('LCD_RESET_N In3','24b40814 f50d053d 55f32d10 260cb735 daddd9c9 94ae317e d8c89cf1 cc7d366f e1413c29 67c314dd')
line('LCD_DC launch','5b157c5f b3239eae 33075be7 9ada8dac b8ad87c9 7351fb80 e1da6664')
sample('LCD_DC',F,82,[uid(exact('5b157c5f'))]+r['extensions'][uid(exact('5b157c5f'))],
       ['U1.N1',dict(point=xy(exact('b3239eae').GetStart()))],'LCD_DC U1.N1')
line('GPIO1 launch','d8a24f10 8024dc1b a2bf1e6e 4e78d4a1')
line('GPIO1 north','e02a691b a3fbaf92')
line('GPIO1 south','bed44c57 5f41d518 4375e095 4d87a10f')
line('GPIO3','cddff97b 35ad37b1 82a5f1d5')
line('RESET_N In3','0d487a4c 511dd541 e0d5114c 41435b2a 930cc71f')
line('RESET_N rear','43f97655')
line('RESET_N front','7128a5ff')
line('LPDDR4 feed between U1 and U2','7dba2aed ad908735 b4541b45 2d06ad3a')
rail='+1V1_LPDDR4'
sample(rail,F,99,['f37d5f58','0f3bef74','371c87ef','9805bf6a','523ae184']+r['extensions'][uid(exact('0f3bef74'))],
      ['U2.K3','U2.N3'],'U2 K3 to N3')
sample(rail,F,149,['e94d6ad0','2e21455e'],[dict(point=xy(exact('2e21455e').GetStart())),at('82312c2d')],'K1 supply tee')
line('LPDDR4 feed In2 K1','a6784e23')
line('LPDDR4 feed In3 K1','aa21fb13')
line('Ground K2 approach','e0ad17e5 baf4822a')
line('Ground N2 approach','97ae74ec e4721390')
sample('GND',F,143,['baf4822a','e4721390','e0ad17e5','97ae74ec'],['U2.K2',at('090d6f11'),'U2.N2'],'K2 to N2 ground')
line('Ground near reset','09e86389')
sample(rail,I3,249,['4dfab911','7dba2aed','ad908735','b4541b45','2d06ad3a','f51b6f4c','8a6b992f','a335b234'],
      [dict(point=xy(exact('4dfab911').GetStart())),dict(point=xy(exact('4dfab911').GetEnd())),dict(point=xy(exact('a335b234').GetEnd()))],
      'LPDDR4 500 um supply branch and tee')
entry=exact('7dba2aed').GetStart()
assert tuple(entry)==(30200000,15582000)
assert film.point_segment(xy(entry),xy(exact('4dfab911').GetStart()),xy(exact('4dfab911').GetEnd()))<1e-8
r0=read(W/'route.json')
witness=[]
def compare(net,l,keys,viaid,lands):
 bounds=[]
 for stage in [r0['source'],r0['stage']]:
    br=load(ROOT/stage/NAME)
    def comp(key):
        ref,num=key.split('.')
        return br.FindFootprintByReference(ref).FindPadByNumber(num)
    def pick(key):return next(t for t in br.GetTracks()if uid(t).startswith(key))
    pts=[comp(k).GetPosition()for k in lands]+[pick(viaid).GetPosition()]
    shape=pcb.SHAPE_POLY_SET()
    for o in [comp(k) for k in lands]+[pick(i) for i in keys.split()]:
        assert o.GetNetname()==net
        part=pcb.SHAPE_POLY_SET()
        o.TransformShapeToPolygon(part,l,0,25,pcb.ERROR_INSIDE)
        shape.BooleanAdd(part)
    def holds(rad):
        reduced=pcb.SHAPE_POLY_SET(shape)
        reduced.Deflate(round(rad*1000),pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        return any(all(reduced.COutline(i).PointInside(x) and reduced.Contains(x) for x in pts) for i in range(reduced.OutlineCount()))
    a,h=0,300
    for _ in range(19):
        k=(a+h)*.5
        if holds(k):a=k
        else:h=k
    bounds.append([a,h])
 assert bounds[1][0]>=bounds[0][1],(lands,bounds)
 witness.append(dict(lands=lands,hole=viaid,bounds_um=bounds))
for pins in [['U2.K2'],['U2.N2'],['U2.K2','U2.N2']]:compare('GND',pcb.F_Cu,'baf4822a e4721390 e0ad17e5 97ae74ec','090d6f11',pins)
compare('GND',pcb.B_Cu,'e95f10f0 cfd1a510','cb90a86b',['C1603.2'])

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
save(s/'sections.json',dict(ground_comparison=witness,sections=erosion,minimum=minimum,reserved=reserved,future=future,translated=extra,power_vias=feeds,sha256=sha(s/NAME)))
