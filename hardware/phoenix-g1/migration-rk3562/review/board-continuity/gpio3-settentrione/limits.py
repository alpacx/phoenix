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
for key,box in [('AON_West',(9.55,21.35,10.15,22.25)),('U2_G9',(31.75,4.90,34.60,7.10)),('U2_T9',(29.10,9.90,32.75,12.65))]:
    reserved[key]=min(separation(bb,box) for bb in bounds)
    assert reserved[key]>0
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
functional={uid(exact(key)):ls for act,key,_,ls in (z for z in actions if z[0]=='functional')}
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
    assert x==stop and (not left or net in ['EXP_UART_TX','EXP_SPI_CS1_N','EXP_SPI_MISO','EXP_GPIO3']),(stop,x)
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
for pair,ports in enumerate([[(1,1,2),(2,2,3)],[(4,4,4),(5,5,7)],[(6,1,5),(7,2,6)],[(9,4,8),(10,5,9)]]):
    row=lengths[str(pair)]={}
    for sig,(phy_n,cl_n,jack_n) in zip('PN',ports):
        phy=f'U5.{phy_n}'
        clamp=f'U{22+pair//2}.{cl_n}'
        jack=f'J2.P{jack_n}'
        net=f'ETH_MDI{pair}_{sig}'
        u,v=totals(tracks0,net),totals(new,net)
        delta=sum(v.values())-sum(u.values())
        assert all(abs(u[k]-v[k])<.000001 for k in u),(net,u,v)
        assert not any(i in changed for i,t in new.items() if t.GetNetname()==net)
        retained[net]=dict(before=u,after=v,delta=delta)
        holes=[t for t in new.values() if t.GetNetname()==net and via(t)]
        assert len(holes)==(1 if pair==3 else 2)
        west,=[t for t in holes if t.FlashLayer(F)]
        east,=[t for t in holes if t.FlashLayer(B)]
        for t in holes:
            assert t.GetWidth(F)==450000 and t.GetDrillValue()==200000
            expected={F,B} if pair==3 else {F if uid(t)==uid(west) else B,I3 if pair==1 else I2}
            assert {l for l in (F,pcb.In1_Cu,I2,I3,pcb.In4_Cu,B) if t.FlashLayer(l)}==expected
        assert all(t.GetWidth()==200000 for t in new.values() if not via(t) and t.GetNetname()==net)
        f,fs=path(net,F,node(land(phy)),node(west))
        add_section(net+' U5',net,F,99,fs,[phy,list(node(west))])
        tap=node(east)
        entry=inner=0.
        ins=[]
        if pair in (0,2):
            inner,ins=path(net,I2,node(west),node(east))
            add_section(net+' In2',net,I2,99,ins,[list(node(west)),list(node(east))])
        if pair==0:
            entry,tail,stub,tap,bs=path(net,B,node(east),node(land(jack)),branch=node(land(clamp)))
            ends=[list(node(east)),dict(point=tap),clamp,jack]
        elif pair==1:
            inner,tail,ins=path(net,I3,node(west),node(land(jack)),through=tap)
            add_section(net+' In3',net,I3,99,ins,[list(node(west)),list(tap),jack])
            stub,bs=path(net,B,node(east),node(land(clamp)))
            ends=[list(tap),clamp]
        else:
            stub,tail,bs=path(net,B,node(land(clamp)),node(land(jack)),through=tap)
            ends=[clamp,list(tap),jack]
        add_section(net+' B',net,B,99,bs,ends)
        assert len(fs+ins+bs)+len(holes)==sum(t.GetNetname()==net for t in new.values())
        assert abs(f+inner+entry+stub+tail-sum(v.values()))<1e-8
        row[sig]=dict(front=f,inner_to_tap_or_via=inner,back_to_tap=entry,tap=tap,
            stub=stub,tap_to_J2=tail,phy_to_tap=f+inner+entry,phy_to_J2=f+inner+entry+tail,
            phy_to_clamp=f+inner+entry+stub,J2_to_clamp=tail+stub,ends=[phy,clamp,jack],
            minimum_H8105=min(keepout(new[i]) for i in fs+ins+bs),
            transitions=[dict(at=node(t),uuid=uid(t),common_ground=m['returns']['mdi_mm'][uid(t)])
                         for t in ([west] if pair==3 else [west,east])])
    for field in ('stub','tap_to_J2','phy_to_tap','phy_to_J2','phy_to_clamp','J2_to_clamp'):
        assert abs(row['P'][field]-row['N'][field])<.000005,(pair,field,row)
    assert max(x['stub'] for x in row.values())<=(.578,1.213,2.676,1.346)[pair]

# Check each individual edit on its own copper including the supply distributions.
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
        assert t.GetWidth()==1000*w and t.GetLayer()==side
        assert all(tuple(x)==tuple(round(v*1000) for v in p) for x,p in [(t.GetStart(),pp[k]),(t.GetEnd(),pp[k+1])])
    if w>=550:
        ramps.append(dict(action=j,net=net,width_um=w,length_mm=sum(span(new[i]) for i in ids)))
    if net.startswith(('ETH_MDI0','ETH_MDI1','ETH_MDI2','ETH_MDI3')):continue
    points=[dict(point=[v/1000 for v in p]) for p in (pp[0],pp[-1])]
    add_section(str(j)+' '+net,net,side,int(w/2)-1,ids,points)
def series(*keys):
    out=[]
    for j in keys:
        if isinstance(j,str):out.append(uid(exact(j)))
        else:
            assert actions[j][0]=='track'
            out.extend(tag(j,k) for k in range(len(actions[j][-1])-1))
    return out
def hole(key):return list(node(exact(key)))
def at(j,idx=0):return dict(point=[v/1000 for v in actions[j][-1][idx]])
# Re-apply all inherited tests. MDI, CS1 and MISO are reconstructed
# separately below from their pad and via endpoints.
previous=read(ROOT/r['source']/'vincoli.json')
assert previous['sha256']==sha(ROOT/r['source']/NAME)
feeds=previous['power_vias']
translated={}
assert len(previous['sections'])==250
for row in previous['sections']:
    assert not set(row['uuids']).intersection(changed)
    if row['net'].startswith('ETH_MDI') or row['label'].startswith(('EXP_SPI_CS1_N ','EXP_SPI_MISO ')):continue
    assert all(i in new and i in tracks0 for i in row['only'])
    add_section(row['label'],row['net'],b.GetLayerID(row['layer']),row['radius_um'],row['only'],row['ends'])
for v in feeds:
    assert v['uuid'] not in changed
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
assert all((v['after'] or v['before'])['net'] not in ('WIFI_RF','WIFI_ANT','+5V_MAIN','+5V_ADDON') for v in changed.values())
# The UART path must consume all the line and barrel identifiers, with no branches.
def fresh(j,stage='uart-tx-varco'):
    return exact(str(uuid5(NAMESPACE_URL,'phoenix/rk3562/'+stage+'/'+str(j))))
def uart_route():
    signal='EXP_UART_TX'
    start,stop='U1.Y26','J3.25'
    ports=[fresh(j) for j in (0,41,69,70,89,90)]
    sites=[node(land(start)),*[node(o) for o in ports],node(land(stop))]
    labels=[start,*[list(v) for v in sites[1:-1]],stop]
    sides=[F,I2,B,I2,F,I3,F]
    for j,t in enumerate(ports):
        assert via(t) and t.GetWidth(F)==450000 and t.GetDrillValue()==200000
        assert {l for l in layers if t.FlashLayer(l)}==set(sides[j:j+2])
    series=[]
    consumed=[uid(o) for o in ports]
    aggregate={}
    for j,side in enumerate(sides):
        length,ids=path(signal,side,sites[j],sites[j+1])
        consumed+=ids
        widths=[new[i].GetWidth()/1000 for i in ids]
        for i,width in zip(ids,widths):
            w=str(int(width))
            aggregate[w]=aggregate.get(w,0)+span(new[i])
        ends=labels[j:j+2]
        assert any(prev['only']==ids and prev['ends']==ends and prev['radius_um']==int(min(widths)/2)-1 for prev in r['sections'])
        series.append(dict(layer=b.GetLayerName(side),ends=ends,width_um=widths,length_mm=length))
    assert len(set(consumed))==len(consumed)
    assert set(consumed)=={i for i,t in new.items() if t.GetNetname()==signal}
    assert abs(sum(aggregate.values())-m['lengths'][signal][1])<.00005
    assert sum(aggregate.values())<45.71
    return dict(signal=signal,total_mm=sum(aggregate.values()),by_width_mm=aggregate,sections=series,
                ground_mm=[m['returns']['perimeter_mm'][uid(t)][1] for t in ports])
uart=uart_route()

assert uart['ground_mm']==previous['uart']['ground_mm']
assert uart['total_mm']<=previous['uart']['total_mm']<45.71
assert len(uart['sections'])==len(previous['uart']['sections'])==7
for j,(oldrow,row) in enumerate(zip(previous['uart']['sections'],uart['sections'])):
    if j!=5:assert row==oldrow
    else:
        assert all(row[k]==oldrow[k] for k in ('layer','ends'))
        assert min(row['width_um'])==min(oldrow['width_um'])==125 and row['length_mm']<=oldrow['length_mm']
def cs1_route():
    signal='EXP_SPI_CS1_N'
    ports=[fresh(j,'cs1-perimetro') for j in (29,31,38)]+[exact('3e61c56a'),exact('1d6974be')]
    faces=[F,I2,F,B,I2,F]
    for j,t in enumerate(ports):
        assert via(t) and t.GetNetname()==signal and t.GetWidth(F)==450000 and t.GetDrillValue()==200000
        assert {l for l in layers if t.FlashLayer(l)}==(set(faces[j:j+2]) if j<3 else set(layers))
    x=[(43.452,26.04),*[node(t) for t in ports],(70.5,.9)]
    labels=['U1.AF15',*[list(point) for point in x[1:-1]],'J3.35']
    for point,key in [(x[0],labels[0]),(x[-1],labels[-1]),((85.23,7.775),'R2104.1')]:
        assert land(key).HitTest(vec(point)) and land(key).GetNetname()==signal
    consumed=[uid(o) for o in ports]
    runs=[]
    aggregate={}
    for j,side in enumerate(faces+[F]):
        a,z=(x[j],x[j+1]) if j<6 else (x[4],(85.23,7.775))
        ends=labels[j:j+2] if j<6 else [labels[4],'R2104.1']
        length,ids=path(signal,side,a,z)
        consumed.extend(ids)
        widths=[new[i].GetWidth()/1000 for i in ids]
        for i,width in zip(ids,widths):
            w=str(int(width))
            aggregate[w]=aggregate.get(w,0)+span(new[i])
        assert all(w in (80,180,200) for w in widths)
        add_section(signal+' '+str(j),signal,side,int(min(widths)/2)-1,ids,ends)
        runs.append(dict(layer=b.GetLayerName(side),ends=ends,width_um=widths,length_mm=length))
    assert len(set(consumed))==len(consumed)
    assert set(consumed)=={i for i,t in new.items() if t.GetNetname()==signal}
    assert abs(sum(aggregate.values())-m['lengths'][signal][1])<.00005
    assert sum(aggregate.values())<95 and runs[-1]['length_mm']<.47
    returns=[m['returns']['perimeter_mm'][uid(t)] for t in ports]
    assert all(v[1][0]<1.57 for v in returns)
    assert previous['cs1']['ground_mm'][3][1][0]<.81 and returns[3][0][0]<.81 and returns[3][1][0]<.81
    return dict(signal=signal,total_mm=sum(aggregate.values()),by_width_mm=aggregate,sections=runs,
                main_mm=sum(t['length_mm'] for t in runs[:-1]),stub_mm=runs[-1]['length_mm'],
                ground_mm=returns)
cs1=cs1_route()
for k in ('signal','sections','by_width_mm','main_mm','stub_mm','total_mm'):assert previous['cs1'][k]==cs1[k]
assert all(pair[1][0]<=prev[1][0]+1e-8 for pair,prev in zip(cs1['ground_mm'],previous['cs1']['ground_mm']))
def miso_route():
    signal='EXP_SPI_MISO'
    ports=[fresh(j,'miso-argine') for j in (30,38,40,57)]
    faces=[F,I2,I3,I2,F]
    for j,t in enumerate(ports):
        assert via(t) and t.GetNetname()==signal and t.GetWidth(F)==450000 and t.GetDrillValue()==200000
        assert {l for l in layers if t.FlashLayer(l)}==set(faces[j:j+2])
    x=[(45.,25.5),*[node(t) for t in ports],(70.112,1.145)]
    labels=['U1.AE18',*[list(point) for point in x[1:-1]],'J3.33']
    for point,key in [(x[0],labels[0]),(x[-1],labels[-1])]:
        assert land(key).HitTest(vec(point)) and land(key).GetNetname()==signal
    consumed=[uid(o) for o in ports]
    runs=[]
    aggregate={}
    for j,side in enumerate(faces):
        ends=labels[j:j+2]
        length,ids=path(signal,side,x[j],x[j+1])
        consumed.extend(ids)
        widths=[new[i].GetWidth()/1000 for i in ids]
        for i,width in zip(ids,widths):
            w=str(int(width))
            aggregate[w]=aggregate.get(w,0)+span(new[i])
        assert all(w in (80,110,160,170,200) for w in widths)
        add_section(signal+' '+str(j),signal,side,int(min(widths)/2)-1,ids,ends)
        runs.append(dict(layer=b.GetLayerName(side),ends=ends,width_um=widths,length_mm=length))
    assert len(set(consumed))==len(consumed)
    assert set(consumed)=={i for i,t in new.items() if t.GetNetname()==signal}
    assert abs(sum(aggregate.values())-m['lengths'][signal][1])<.00005
    assert sum(aggregate.values())<97.05
    returns=[m['returns']['perimeter_mm'][uid(t)][1] for t in ports]
    assert all(v[0]<1.506 for v in returns)
    return dict(signal=signal,total_mm=sum(aggregate.values()),by_width_mm=aggregate,sections=runs,ground_mm=returns)
miso=miso_route()
assert miso==previous['miso']
assert uart==previous['uart']
def gpio3_route():
    signal='EXP_GPIO3'
    ports=[fresh(j,'gpio3-settentrione') for j in (2,25,27,29)]
    faces=[F,I3,F,I2,F]
    for j,t in enumerate(ports):
        assert via(t) and t.GetNetname()==signal and t.GetWidth(F)==450000 and t.GetDrillValue()==200000
        assert {l for l in layers if t.FlashLayer(l)}==set(faces[j:j+2])
    labels=['U1.L2',*[list(node(o)) for o in ports],'J3.30']
    x=[node(land(labels[0])),*[node(t) for t in ports],node(land(labels[-1]))]
    assert x[0]==(37.,18.5) and x[-1]==(69.3,3.855)
    consumed=[uid(o) for o in ports]
    runs=[]
    aggregate={}
    for j,side in enumerate(faces):
        ends=labels[j:j+2]
        length,ids=path(signal,side,x[j],x[j+1])
        consumed.extend(ids)
        widths=[new[i].GetWidth()/1000 for i in ids]
        for i,width in zip(ids,widths):
            w=str(int(width))
            aggregate[w]=aggregate.get(w,0)+span(new[i])
        assert all(w in (80,180,200) for w in widths)
        add_section(signal+' '+str(j),signal,side,int(min(widths)/2)-1,ids,ends)
        runs.append(dict(layer=b.GetLayerName(side),ends=ends,width_um=widths,length_mm=length))
    assert len(set(consumed))==len(consumed)
    assert set(consumed)=={i for i,t in new.items() if t.GetNetname()==signal}
    assert abs(sum(aggregate.values())-m['lengths'][signal][1])<.00005
    assert sum(aggregate.values())<46.81
    returns=[m['returns']['perimeter_mm'][uid(t)][1] for t in ports]
    assert all(v[0]<1.780 for v in returns)
    assert returns[0][1]==uid(fresh(23,'gpio3-settentrione'))
    return dict(signal=signal,total_mm=sum(aggregate.values()),by_width_mm=aggregate,sections=runs,ground_mm=returns)
gpio3=gpio3_route()
# Measure across the seams as well as on each individual edited series.
def tip(prefix,end='start'):
    t=exact(prefix)
    return dict(point=xy(t.GetStart() if end=='start' else t.GetEnd()))
add_section('GPIO0 K2','EXP_GPIO0',F,39,series(11,12),['U1.K2',hole('4ec7bfb5')])
add_section('GPIO0 In2','EXP_GPIO0',I2,61,series(15,16),[hole('4ec7bfb5'),at(16,-1)])
add_section('GPIO1 J3 approach','EXP_GPIO1',I2,39,series('18309563',31,32,33),[tip('18309563'),at(33,-1)])
add_section('PWM L1','LCD_BL_PWM',F,99,series(10,'7487bb6f'),['U1.L1',tip('7487bb6f','end')])
add_section('EMMC D0 bridge','EMMC_D0',I3,99,series(20,'0f090f2e'),[hole('d7baf347'),tip('0f090f2e')])
add_section('DDR reset','LPDDR4_RESETN',I3,99,series('2a50c4a1',22,'084f3dc5'),[tip('2a50c4a1','end'),tip('084f3dc5')])
add_section('C1604 CPU','VDD_CPU',B,199,series(7),['C1604.1',hole('a6169965')])
add_section('C1604 In3','VDD_CPU',I3,224,series(5,'d6b707f7'),[hole('a6169965'),tip('d6b707f7','end')])
add_section('C1623 In2','VDD_NPU',I2,249,series('47ba8720',37),[tip('47ba8720'),hole('487d86a6')])
for key,diam,drill,ls in [('a6169965',450,200,[F,I3,B]),('4ec7bfb5',600,300,[F,I2]),('487d86a6',600,300,layers)]:
    o=exact(key)
    assert (o.GetWidth(F),o.GetDrillValue())==(diam*1000,drill*1000)
    assert {l for l in layers if o.FlashLayer(l)}==set(ls)
assert all(uid(exact(k)) not in changed for k in ('8666cf98','2f49c619','43d0efcc','60e673d9'))
# The old end fell short of the NPU barrel centre. Compare its surviving
# cross section explicitly and exclude the original inherited gap from new work.
def npu(bd,table,ids):
    line=pcb.SHAPE_POLY_SET()
    for i in ids:
        t=table[i]
        assert t.GetNetname()=='VDD_NPU' and t.GetLayer()==I2 and t.GetWidth()==500000
        part=pcb.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(part,I2,0,25,pcb.ERROR_INSIDE)
        line.BooleanAdd(part)
    v=exact('487d86a6',table)
    assert v.FlashLayer(I2) and v.FlashLayer(pcb.In1_Cu)
    part=pcb.SHAPE_POLY_SET()
    v.TransformShapeToPolygon(part,I2,0,25,pcb.ERROR_INSIDE)
    line.BooleanAdd(part)
    def holds(rad):
        reduced=pcb.SHAPE_POLY_SET(line)
        reduced.Deflate(rad*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        return any(all(reduced.COutline(k).PointInside(x) and reduced.Contains(x) for x in
                       (vec((32.76,18.68)),v.GetPosition())) for k in range(reduced.OutlineCount()))
    lo,hi=0,251
    while hi-lo>1:
        mid=(lo+hi)//2
        if holds(mid):lo=mid
        else:hi=mid
    assert holds(lo) and not holds(hi)
    return lo
npu_radii=[npu(old,tracks0,[uid(exact('459b37fa',tracks0))]),npu(b,new,series(37))]
assert npu_radii[1]>=npu_radii[0] and npu_radii[1]>=249
# Check the actual pad intersections at the two ends of the broad WIFI feed.
def wifi_section(board,items):
    places=[board.FindFootprintByReference(key).FindPadByNumber(p) for key,p in [('L2201','2'),('C2204','1')]]
    s=pcb.SHAPE_POLY_SET()
    for o in sorted(items+places,key=uid):
        assert o.GetNetname()=='+3V58_WIFI' and o.IsOnLayer(F)
        part=pcb.SHAPE_POLY_SET()
        o.TransformShapeToPolygon(part,F,0,25,pcb.ERROR_INSIDE)
        s.BooleanAdd(part)
    def holds(rad):
        reduced=pcb.SHAPE_POLY_SET(s)
        reduced.Deflate(rad*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        return any(all(reduced.COutline(k).PointInside(x.GetPosition()) and reduced.Contains(x.GetPosition()) for x in places)
                   for k in range(reduced.OutlineCount()))
    lo,hi=0,501
    while hi-lo>1:
        mid=(lo+hi)//2
        if holds(mid):lo=mid
        else:hi=mid
    assert holds(lo) and not holds(hi)
    return lo
feed,=[v for v in previous['sections'] if v['label']=='WiFi feed']
wifi=[wifi_section(old,[tracks0[i] for i in feed['only']]),wifi_section(b,[new[i] for i in feed['only']])]
assert wifi==previous['wifi_contact_radii_um']==[499,499]
erosion=[]
for row in r['sections']:
    net,layer,um=row['net'],row['layer'],row['radius_um']
    l=b.GetLayerID(layer)
    def pt(x):
        if isinstance(x,str):return land(x).GetPosition()
        if isinstance(x,dict):return vec(x['point'])
        return vec(x)
    points=row['ends']
    objs=[o for o in new.values() if o.GetNetname()==net and not via(o) and o.GetLayer()==l]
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
    print(row['label'],ok)
    assert ok,(row['label'],net,layer,points,um)
    erosion.append(dict(**row,verified_radius_um=um,uuids=sorted(uid(o) for o in objs)))
# Recompute the same conservative top-side envelopes used in the registry's
# TIM study. The current adopted board also has a C432 overlap.
from tools.stage import tim_probe as th
def service(path):
    raw=th.parse(path)
    setup,=th.children(raw,'setup')
    front={}
    for fp in th.children(raw,'footprint'):
        if th.field(fp,'layer')!=['F.Cu']: continue
        key=next(p[2] for p in th.children(fp,'property') if p[1]=='Reference')
        x,y=th.xy(fp,'at')
        deg=float((th.field(fp,'at')[2:] or [0])[0])
        def transform(point):
            dx,dy=th.rotate(*point,deg)
            return x+dx,y+dy
        box=th.courtyard(fp,transform)
        if box:
            radius=max(math.dist((x,y),(xx,yy)) for xx in box[::2] for yy in box[1::2])
            adverse=th.expand(box,th.POSE_XY+2*radius*math.sin(math.radians(th.POSE_ANGLE)/2))
            front[key]=dict(box=box,worst=adverse)
        if key=='TP11':
            pad,=th.children(fp,'pad')
            assert pad[3]=='circle' and th.xy(pad,'size')==(1,1) and th.field(pad,'net')[-1]=='DEBUG_RX'
            assert 'F.Mask' in th.field(pad,'layers')
            assert all(float(th.field(s,k,'0')[0])==0 for s,k in ((setup,'pad_to_mask_clearance'),(fp,'solder_mask_margin'),(pad,'solder_mask_margin')))
            loc=transform(th.xy(pad,'at'))
    pt=(*loc,*loc)
    nearest=min((th.gap(pt,row['worst']),ref) for ref,row in front.items() if ref!='TP11')
    envelope={ref:row for ref,row in front.items() if not th.gap(row['worst'],th.PLATE)}
    assert set(envelope)=={'U1','C432'}
    return dict(xy=loc,plate=th.PLATE,offset=th.POSE_XY,angle=th.POSE_ANGLE,
                plate_overlap=envelope,nearest=nearest,tip_max=1-2*th.POSE_XY,
                plate_dia_max=2*(th.gap(pt,th.PLATE)-th.POSE_XY),
                local_dia_max=2*(nearest[0]-th.POSE_XY),
                pad_to_plate=th.gap(pt,th.PLATE)-.5,
                courtyard_to_plate=th.gap(front['TP11']['box'],th.PLATE))
service_check=[service(path) for path in (ROOT/r['source']/NAME,s/NAME,ROOT/'overlay'/NAME)]
before,now,other=service_check
assert now==other and now['xy']==(45.49,28.66) and before['xy']==(45.49,28.66)
assert all(before[k]==now[k] for k in before if k!='xy')
assert now['nearest'][1]=='L2201' and now['tip_max']==.8 and now['local_dia_max']>1.629 and now['plate_dia_max']>=2.72-1e-8

# Verify identity of every previous witness on the reloaded copper.
for f0 in previous['sections']:
    assert any(all(z[k]==f0[k] for k in ('label','net','layer','radius_um','only','uuids','verified_radius_um')) and
        json.loads(json.dumps(z['ends']))==f0['ends'] for z in erosion),f0['label']
print(minimum)
save(s/'vincoli.json',dict(sha256=sha(s/NAME),minimum_um=minimum,reserved_mm=reserved,sections=erosion,
    mdi_mm=lengths,retained_mdi_mm=retained,power_strokes=ramps,power_vias=feeds,future_rails=future,uart=uart,cs1=cs1,
    miso=miso,inherited_count=len(previous['sections']),replaced_sections=translated,tp11=service_check,wifi_contact_radii_um=wifi,gpio3=gpio3,npu_radii_um=npu_radii))
