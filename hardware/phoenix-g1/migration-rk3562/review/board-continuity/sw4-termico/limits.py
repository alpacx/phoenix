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
translated={}
assert len(previous['sections'])==568
def tip(prefix,end='start'):
    t=exact(prefix)
    return dict(point=xy(t.GetStart() if end=='start' else t.GetEnd()))
# No object in any inherited witness has been removed, changed or relocated.
# The lists below are measured on this saved board, then checked against the
# stored lists again after the erosion operation.
for row in previous['sections']:
    assert not set(row['uuids']).intersection(set(changed)|m['contacts'].keys()),row['label']
    assert all(i in new and i in tracks0 for i in row['only'])
    if row['net'].startswith('ETH_MDI') or row['label'].startswith(('EXP_SPI_CS1_N ','EXP_SPI_MISO ','EXP_GPIO3 ','EXP_GPIO2 ','ETH_RESET_GPIO_N ')):continue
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

assert uart['total_mm']<=previous['uart']['total_mm']<45.71
assert len(uart['sections'])==len(previous['uart']['sections'])==7
for j,(oldrow,row) in enumerate(zip(previous['uart']['sections'],uart['sections'])):
    assert uart['ground_mm'][j-1][0]<=previous['uart']['ground_mm'][j-1][0]+1e-8
    if j<4:assert row==oldrow
    else:
        assert row['layer']==oldrow['layer']
        assert min(row['width_um'])==min(oldrow['width_um'])==(200,125,180)[j-4]
        if j==5:assert row['length_mm']<=oldrow['length_mm']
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
assert cs1['signal']==previous['cs1']['signal']
assert cs1['total_mm']<=previous['cs1']['total_mm']
for j,(now,oldrow) in enumerate(zip(cs1['sections'],previous['cs1']['sections'])):
    assert min(now['width_um'])>=min(oldrow['width_um'])
    if j!=0:assert now==oldrow
for j,(pair,prev) in enumerate(zip(cs1['ground_mm'],previous['cs1']['ground_mm'])):
    assert pair[0]==prev[1]
    if j==1:
        assert pair[1][0]<1.069 and pair[1][1]==uid(exact('a6c339cd'))
    else:assert pair[1][0]<=prev[1][0]+1e-8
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
assert miso['total_mm']<97.05 and previous['miso']['total_mm']<97.05
assert miso['sections'][1:]==previous['miso']['sections'][1:]
for old_section,now in zip(previous['miso']['sections'],miso['sections']):
    assert min(now['width_um'])>=min(old_section['width_um'])
for old_ground,now in zip(previous['miso']['ground_mm'],miso['ground_mm']):
    assert now[0]<=old_ground[0]+1e-8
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
    assert abs(sum(aggregate.values())-sum(totals(new,signal).values()))<.00005
    assert sum(aggregate.values())<46.81
    returns=[m['returns']['perimeter_mm'][uid(t)][1] for t in ports]
    assert all(v[0]<1.780 for v in returns)
    assert returns[0][1]==uid(fresh(23,'gpio3-settentrione'))
    return dict(signal=signal,total_mm=sum(aggregate.values()),by_width_mm=aggregate,sections=runs,ground_mm=returns)
gpio3=gpio3_route()
assert gpio3==previous['gpio3']
def gpio2_route():
    signal='EXP_GPIO2'
    ports=[fresh(j,'gpio2-tangenza') for j in (3,38,86,53)]
    faces=[F,I2,I3,B,F]
    for j,t in enumerate(ports):
        assert via(t) and t.GetNetname()==signal and t.GetWidth(F)==450000 and t.GetDrillValue()==200000
        assert {l for l in layers if t.FlashLayer(l)}==set(faces[j:j+2])
    labels=['U1.K3',*[list(node(o)) for o in ports],'J3.29']
    x=[(37.455,18.045),*[node(t) for t in ports],(69.3,1.145)]
    for j in (0,-1):
        assert land(labels[j]).GetNetname()==signal and land(labels[j]).HitTest(vec(x[j]))
    consumed=[uid(o) for o in ports]
    runs=[]
    aggregate={}
    for j,side in enumerate(faces):
        ends=labels[j:j+2]
        length,ids=path(signal,side,x[j],x[j+1])
        consumed.extend(ids)
        widths=[new[i].GetWidth()/1000 for i in ids]
        for i,width in zip(ids,widths):
            key=str(width)
            aggregate[key]=aggregate.get(key,0)+span(new[i])
        assert all(w in (76.2,80,200) for w in widths)
        add_section(signal+' '+str(j),signal,side,int(min(widths)/2)-1,ids,ends)
        runs.append(dict(layer=b.GetLayerName(side),ends=ends,width_um=widths,length_mm=length))
    assert len(set(consumed))==len(consumed)
    assert set(consumed)=={i for i,t in new.items() if t.GetNetname()==signal}
    assert abs(sum(aggregate.values())-m['lengths'][signal][1])<.00005
    assert sum(aggregate.values())<52.73
    returns=[m['returns']['perimeter_mm'][uid(t)][1] for t in ports]
    assert all(v[0]<1.83 for v in returns)
    assert returns[-1][1]==uid(exact('526226bb'))
    for key in ('00edbe7f','40b10549','32de36ad'):
        assert m['returns']['perimeter_mm'][uid(exact(key))][1][1]==uid(fresh(58,'gpio2-tangenza'))
    return dict(signal=signal,total_mm=sum(aggregate.values()),by_width_mm=aggregate,sections=runs,ground_mm=returns)
gpio2=gpio2_route()
assert gpio2==previous['gpio2']
assert uart==previous['uart']
assert miso['ground_mm']==previous['miso']['ground_mm']
for key,diam,drill,ls in [('a6169965',450,200,[F,I3,B]),('4ec7bfb5',600,300,[F,I2]),('487d86a6',600,300,layers),
        ('792b476e',600,300,layers),('32de36ad',450,200,[F,I2]),('b2c28fe8',450,200,[F,I2])]:
    o=exact(key)
    assert (o.GetWidth(F),o.GetDrillValue())==(diam*1000,drill*1000)
    assert {l for l in layers if o.FlashLayer(l)}==set(ls)
assert all(uid(exact(k)) not in changed for k in ('8666cf98','2f49c619','43d0efcc','60e673d9'))
# The new CPU ground via also makes a second return through cfd1a510.
# Its annulus overlaps a continuous 500 um stroke, not an isolated pad.
assert uid(exact('792b476e')) not in changed
for idx,action in enumerate(actions):
    if action[0]!='via':continue
    via1=fresh(idx,r['stage'])
    assert {l for l in layers if via1.FlashLayer(l)}=={layers[j] for j in action[3]}
    assert node(via1)==tuple(round(v*1000)/1e6 for v in action[2])
    assert (via1.GetWidth(F),via1.GetDrillValue())==tuple(x*1000 for x in action[-2:])
copper=exact('cfd1a510')
ground2=fresh(83,'gpio2-tangenza')
assert copper.GetNetname()==ground2.GetNetname()=='GND'
assert copper.GetWidth()==500000 and copper.GetLayer()==B and uid(copper) not in changed
assert copper.HitTest(ground2.GetPosition()) and ground2.FlashLayer(B)
assert all(uid(land(k)) in {uid(o) for o in b.GetConnectivity().GetConnectedItems(ground2)}
           for k in ('C1603.2','C1604.2'))
def extra():
    stitch=fresh(58,'gpio2-tangenza')
    assert stitch.GetNetname()=='GND'
    position=node(stitch)
    assert position==(69.1,.47518)
    hole=m['returns']['gpio2_held']['edge_stitch']['excellon']
    assert hole['centre']==[69.1,-.475]
    edge=position[1]-stitch.GetWidth(F)/2e6
    drill_edge=abs(hole['centre'][1])-stitch.GetDrillValue()/2e6
    assert min(edge,drill_edge)>.25
    # Guard the full, shifted U12 feed, the explicitly widened CS0 passage
    # and the clearance to the top board edge at the new common ground via.
    assert exact('792b476e').GetWidth(F)==600000
    cs0_gap=m['returns']['gpio2_held']['cs0']
    assert cs0_gap>25
    assert m['lengths']['+1V8_SYS'][1]-m['lengths']['+1V8_SYS'][0]<.340
    feed={i[:8] for i,d in changed.items() if (d.get('before') or d['after'])['net']=='+1V8_SYS'}
    assert feed==set('7aa94848 fe3c99bb f5bc3314 72c8689e d34e5620 3e3c8ceb df74c3a4 0a8adee0 7dbcbdf3'.split())
    for k in ('3e3c8ceb','fe3c99bb'):
        obj=exact(k)
        assert obj.GetDrillValue()==300000 and obj.GetWidth(F)==600000
        assert all(obj.FlashLayer(side) for side in layers)
    return dict(edge_copper_um=round(1000*edge,6),edge_residual_um=round(1000*(edge-.25),6),
                edge_excellon_drill_um=round(1000*drill_edge,6),ground_stitch=uid(stitch),
                cs0_residual_um=cs0_gap,c1603_stitch=uid(ground2))
additional=extra()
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
npu_ids,=[item['only'] for item in previous['sections'] if item['label']=='37 VDD_NPU']
assert not set(npu_ids).intersection(changed)
npu_radii=[npu(old,tracks0,npu_ids),npu(b,new,npu_ids)]
assert npu_radii[0]==previous['npu_radii_um'][1]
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
# Measure the limit of each CPU land joint independently of the shape
# of the via. These radii apply to the two-dimensional copper envelope.
def bond(board,table,pin,seq,stop):
    pad=board.FindFootprintByReference('U1').FindPadByNumber(pin)
    route=[pad]+[exact(i,table) for i in seq]
    tip=node(exact(stop,table)) if isinstance(stop,str) else stop
    sh=pcb.SHAPE_POLY_SET()
    for item in route:
        assert item.IsOnLayer(F) and item.GetNetname()==pad.GetNetname()
        part=pcb.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(part,F,0,25,pcb.ERROR_INSIDE)
        sh.BooleanAdd(part)
    def holds(rad):
        reduced=pcb.SHAPE_POLY_SET(sh)
        reduced.Deflate(rad*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        return any(all(reduced.COutline(k).PointInside(x) and reduced.Contains(x)
                       for x in (pad.GetPosition(),vec(tip))) for k in range(reduced.OutlineCount()))
    lo,hi=0,601
    while hi-lo>1:
        mid=(lo+hi)//2
        if holds(mid):lo=mid
        else:hi=mid
    assert holds(lo) and not holds(hi)
    return lo
bonds={}
for pin,tag1,stop,target in [('M3','LCD CS','f22be0fe',98),('N3','LCD CLK','223282e4',99),('J3','K3 J3 ground','2fb9b84a',75)]:
    ids,=[row['only'] for row in previous['sections'] if row['label']==tag1]
    assert not set(ids).intersection(changed)
    vals=[bond(old,tracks0,pin,ids,stop),bond(b,new,pin,ids,stop)]
    assert vals[1]==vals[0]==previous['extra_checks']['land_joint_radii_um'][pin][1] and vals[1]>=target
    bonds[pin]=vals
additional['land_joint_radii_um']=bonds
# Measure solid outer copper envelopes including the pad at each terminal.
# Hole diameter and radial annulus are checked separately in the hole audit.
def contact_radius(board,table,keys,from_label,to_label,include_barrel=True):
    def item(label):
        if '.' in label:
            ref,pin=label.split('.')
            return board.FindFootprintByReference(ref).FindPadByNumber(pin)
        return exact(label,table)
    land1,land2=item(from_label),item(to_label)
    objects=[land1,land2]+[exact(k,table) for k in keys]
    full=pcb.SHAPE_POLY_SET()
    for o in sorted(objects,key=uid):
        assert o.IsOnLayer(F) and o.GetNetname()==land1.GetNetname()
        if via(o):
            if not include_barrel:continue
            assert o.FlashLayer(F)
        poly=pcb.SHAPE_POLY_SET()
        o.TransformShapeToPolygon(poly,F,0,25,pcb.ERROR_INSIDE)
        full.BooleanAdd(poly)
    def holds(rad):
        reduced=pcb.SHAPE_POLY_SET(full)
        reduced.Deflate(rad*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        return any(all(reduced.COutline(k).PointInside(x.GetPosition()) and reduced.Contains(x.GetPosition())
                    for x in (land1,land2)) for k in range(reduced.OutlineCount()))
    lo,hi=0,600
    while hi-lo>1:
        mid=(lo+hi)//2
        if holds(mid):lo=mid
        else:hi=mid
    assert holds(lo) and not holds(hi)
    return lo
contact_tests={}
for label,test in previous['extra_checks']['terminal_cross_sections'].items():
    x,z=test['ends']
    before=after=test['routes'][1]
    assert all(uid(exact(k)) not in changed for k in before)
    radii=[contact_radius(old,tracks0,before,x,z),contact_radius(b,new,after,x,z)]
    assert radii[0]==radii[1]==test['radii_um'][1]
    contact_tests[label]=dict(ends=[x,z],routes=[before,after],radii_um=radii)
    if label=='PHY wide':
        dat=[contact_radius(old,tracks0,before,x,z,False),contact_radius(b,new,after,x,z,False)]
        assert dat[1]==dat[0]==test['without_barrel_radii_um'][1]
        print('wide no annulus',dat)
        contact_tests[label]['without_barrel_radii_um']=dat

# Keep the local mounting and edge reserves including the actual rotated lands.
def pad_radius(pad,center):
    poly=pcb.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(poly,pad.GetParentFootprint().GetLayer(),0,25,pcb.ERROR_OUTSIDE)
    assert not poly.Contains(vec(center)) and poly.OutlineCount()==1
    t=poly.COutline(0)
    pts=[xy(t.CPoint(i)) for i in range(t.PointCount())]
    return min(film.point_segment(center,a,z) for a,z in zip(pts,pts[1:]+pts[:1]))
reserved['H8105_contacts']=min(pad_radius(land(v['pad']),(70.2,34))-2.711 for v in m['contacts'].values())
assert reserved['H8105_contacts']>0
def edge_gap(t):
    x,y=xy(t.GetStart())
    u,v=xy(t.GetEnd())
    rad=t.GetWidth(F)/2e6 if via(t) else t.GetWidth()/2e6
    return min(x,y,u,v,90-x,90-u,40-y,40-v)-rad-.25
reserved['edge']=min(edge_gap(new[i]) for i in tracked)
assert reserved['edge']>=0
# Explicitly check the previous double feed, all of its inner copper and both
# hole pairs on 1.0 V as well as the two front branches and ground for C516.
for i,o in tracks0.items():
    if o.GetNetname() in ('+3V3_PHY','+1V0_PHY') and (via(o) or o.GetLayer()!=F):
        assert i not in changed
for k in ('11f16c28','d4db1853'):
    v=exact(k)
    assert v.GetNetname()=='+3V3_PHY' and via(v) and v.GetDrillValue()==300000 and v.GetWidth(F)==600000
    assert all(v.FlashLayer(side) for side in layers)
for k in ('9f60b0aa','7308db34','93820db2','6df4ae25','2ac28963'):
    o=exact(k)
    assert o.GetWidth()==1050000 and o.GetNetname()=='+3V3_PHY' and o.GetLayer()==I2
for k in ('d931d9f4','0f830040'):
    assert exact(k).GetWidth()==600000
for label,row in contact_tests.items():
    assert row['radii_um'][1]>=row['radii_um'][0]
additional['terminal_cross_sections']=contact_tests
for net in ('ETH_TXCLK','PHY_TXCLK','ETH_RESET_GPIO_N'):
    assert not any((c.get('before') or c['after'])['net']==net for c in changed.values())
assert m['lengths']['ETH_TXCLK'][1]<2.82 and m['lengths']['PHY_TXCLK']==[0,0]
assert m['lengths']['+3V3_SYS'][1]-m['lengths']['+3V3_SYS'][0]<.457
assert m['lengths']['+3V3_SYS'][1]-sum(span(new[i]) for i in series(58))<m['lengths']['+3V3_SYS'][0]
assert not any(uid(t) in changed for t in strips(tracks0,'+1V1_LPDDR4',F)+strips(new,'+1V1_LPDDR4',F))
assert totals(new,'+1V1_LPDDR4')['F.Cu']-totals(tracks0,'+1V1_LPDDR4')['F.Cu']<.031
# Every barrel appears exactly once in the T2 route, and every trace joins
# at its centre. Pad reach and branch-free lengths are tested separately.
def reset_route():
    signal='ETH_RESET_GPIO_N'
    ports=[fresh(j,'reset-ponente') for j in (6,8,31,32)]
    layers_seen=[F,I2,F,B,F]
    for j,t in enumerate(ports):
        assert via(t) and t.GetNetname()==signal and t.GetWidth(F)==450000 and t.GetDrillValue()==200000
        assert {l for l in layers if t.FlashLayer(l)}==set(layers_seen[j:j+2])
    ends=['U1.T2',*[list(node(o)) for o in ports],'R515.1']
    points=[node(land(ends[0])),*[node(t) for t in ports],node(land(ends[-1]))]
    consumed=[uid(o) for o in ports]
    runs=[]
    for j,side in enumerate(layers_seen):
        length,ids=path(signal,side,points[j],points[j+1])
        consumed.extend(ids)
        assert all(new[i].GetWidth()==200000 for i in ids)
        add_section(signal+' '+str(j),signal,side,99,ids,ends[j:j+2])
        runs.append(dict(layer=b.GetLayerName(side),ends=ends[j:j+2],width_um=200,length_mm=length))
    assert len(set(consumed))==len(consumed)
    assert set(consumed)=={i for i,t in new.items() if t.GetNetname()==signal}
    total=sum(x['length_mm'] for x in runs)
    assert abs(total-m['lengths'][signal][1])<.00005 and total<81.56
    returns=[m['returns']['perimeter_mm'][uid(t)][1] for t in ports]
    assert all(v[0]<1.85 for v in returns)
    assert returns[1][1]==uid(fresh(35,'reset-ponente'))
    assert returns[2][1]==uid(exact('3018483e'))
    return dict(signal=signal,total_mm=total,sections=runs,ground_mm=returns)
reset=reset_route()
assert json.loads(json.dumps(reset))==previous['reset']
def reset_n():
    signal='RESET_N'
    z=exact('92dd7489')
    assert uid(z) not in changed and z.GetNetname()==signal and z.GetLayer()==I2 and z.GetWidth()==200000
    last=previous['reset_n']
    ports=[exact(key) for key in last['vias']]
    parts=last['sections']
    assert not set(changed).intersection(sum(parts,[])+last['vias'])
    assert all(new[i].GetWidth()==200000 for part in parts for i in part)
    assert node(land('U1.1P12'))==xy(new[parts[0][0]].GetStart())
    for j in (0,1):
        assert ports[j].GetPosition()==new[parts[j][-1]].GetEnd()==new[parts[j+1][0]].GetStart()
    for part in parts:
        assert all(new[x].GetEnd()==new[y].GetStart() for x,y in zip(part,part[1:]))
    tip=xy(new[parts[2][-1]].GetEnd())
    dist=film.point_segment(tip,xy(z.GetStart()),xy(z.GetEnd()))
    assert dist<.001 and z.HitTest(vec(tip))
    runs=[sum(span(new[i]) for i in part) for part in parts]
    assert runs==last['branch_mm'] and sum(runs)<8.05 and m['lengths'][signal][1]<=m['lengths'][signal][0]
    returns=[m['returns']['pmic_mm'][uid(t)][1] for t in ports]
    assert returns[0][0]<1.9 and returns[1][0]<.68
    return dict(signal=signal,branch_mm=runs,vias=[uid(t) for t in ports],tee_offset_um=1000*dist,
                ground_mm=returns,sections=parts,join=['U1.1P12','U4.67'])
reset_n_result=reset_n()
assert json.loads(json.dumps(reset_n_result))==previous['reset_n']
# Re-evaluate the eight prior CPU contacts using the actual destination
# pads of the adopted board, including both ends of each bridge.
joints={}
def inherited_route(label):
    row,=[row for row in previous['sections'] if row['label']==label]
    return row['only']
for a0,after in [('U1.1L9',inherited_route('L9 L10 face')),('U1.1R12',inherited_route('R12 P13 face')),
                 ('U1.1M7',['e8d1d728']),('U1.1J10',['80375c05']),
                 ('U1.1M10',['02be6bde']),('U1.1M11',['3fc78eb2'])]:
    z1=previous['extra_checks']['cpu_joints'][a0]['ends'][1]
    vals=[contact_radius(old,tracks0,after,a0,z1),contact_radius(b,new,after,a0,z1)]
    joints[a0]=dict(ends=[z1,z1],radii_um=vals)
for pin,ids,point in [('1M9',['05544467','704fe537','f35b408e'],(43,21.95)),
                      ('1P11',['1ab8478e'],(44.435,23.42))]:
    vals=[bond(board,table,pin,ids,point) for board,table in ((old,tracks0),(b,new))]
    print('joint',pin,point,vals)
    joints['U1.'+pin]=dict(ends=[point,point],radii_um=vals)
additional['cpu_joints']=joints
# Follow the loaded centre lines all the way through each moved terminal.
# The same-layer copper below excludes disconnected via annuli.
def route_test(label,net,side,rad,ids,*ends):
    for i in ids:
        t=new[i]
        assert t.GetLayer()==side and t.GetNetname()==net and t.GetWidth()/2000>rad
    add_section(label,net,side,rad,ids,list(ends))
def reversed_tip(i):
    return tip(i,'end')
joint_limits={'U1.1L9':91,'U1.1R12':118,'U1.1M7':114,'U1.1J10':125,'U1.1M10':99,
              'U1.1M11':99,'U1.1M9':99,'U1.1P11':249}
assert all(joints[x]['radii_um'][1]>=lim for x,lim in joint_limits.items())
for k,t in joints.items():assert t['radii_um']==[previous['extra_checks']['cpu_joints'][k]['radii_um'][1]]*2
# Both terminal traces must be rigid translations with the live pad.
old_pad=old.FindFootprintByReference('C1606').FindPadByNumber('1')
delta=land('C1606.1').GetPosition()-old_pad.GetPosition()
for k in ('08a0f68f','3b1f257f'):
    u,t=exact(k,tracks0),exact(k)
    assert t.GetWidth()==u.GetWidth()==800000
    for x,y in ((t.GetStart(),u.GetStart()),(t.GetEnd(),u.GetEnd())):
        assert max(abs(j) for j in (x-y-delta))<=1
    assert (t.GetEnd()-t.GetStart())==(u.GetEnd()-u.GetStart())
assert new[inherited_route('181 VDD_CPU')[-1]].GetEnd()==exact('08a0f68f').GetStart()
assert exact('08a0f68f').GetEnd()==exact('3b1f257f').GetStart()
assert land('C1606.1').HitTest(exact('08a0f68f').GetEnd())
assert abs(m['lengths']['VDD_CPU'][1]-m['lengths']['VDD_CPU'][0])<2.1
for key,limit in [('EXP_SPI_CLK',.38),('EXP_SPI_CS0_N',.09),('EXP_I2C_SCL',.5),
                  ('PMIC_INT_N',.41),('PMIC_SDA',.16),('THERMAL_SHUTDOWN',.05),
                  ('WIFI_HOST_WAKE',.19),('DEBUG_TX',0.),('ETH_MDC',0.),
                  ('+1V1_LPDDR4',.164),('VDDA_0V9',.66),('VDD_LOGIC',.53),
                  ('VDDA0V9_PMU',.61),('VCCA1V8_IMAGE',0.),('VCCA1V8_PMU',0.),
                  ('+3V3_PMU',.44),('VDDA0V9_IMAGE',.01),('VDD_NPU',.014),
                  ('+3V3_IO',0.),('+3V58_WIFI',.51)]:
    assert m['lengths'][key][1]-m['lengths'][key][0]<=limit,(key,m['lengths'][key])
# Compare the actual branch length of the two supply paths independently
# from the sum of the parallel copper segments.
branch_lengths={}
for label in ('C1629 live','C1629 return','C1606 return','upper LPDDR','lower LPDDR'):
    seq=inherited_route({'upper LPDDR':'LPDDR4 In2 parallel a','lower LPDDR':'LPDDR4 In2 parallel b'}.get(label,label))
    assert not set(seq).intersection(changed)
    branch_lengths[label]=[sum(span(tab[i]) for i in seq) for tab in (tracks0,new)]
    assert branch_lengths[label]==[previous['extra_checks']['branch_lengths_mm'][label][1]]*2
assert branch_lengths['C1629 live'][1]<1.4 and branch_lengths['C1629 return'][1]<3.65
assert branch_lengths['C1606 return'][1]<1.0
additional['branch_lengths_mm']=branch_lengths
# Check both short contacts at U4 by eroding the union of the oval
# terminal and its actual routed strokes. The width drawn away from the
# pin is not a suitable proxy for the contact at its very tip.
sw4=fresh(23,r['stage'])
stitch=fresh(30,r['stage'])
reset_barrel='da811b27-314e-4951-9af7-766cb808ca20'
reset_f=['da811b27-314e-4951-9af7-'+k for k in ('005755005126','005755005100','005730004850')]
def launch(table,board,pin,seq,stop):
    r0=contact_radius(board,table,seq,pin,stop)
    r1=contact_radius(board,table,seq,pin,stop,False)
    p=board.FindFootprintByReference('U4').FindPadByNumber(pin.split('.')[1])
    o=exact(seq[0],table)
    assert p.GetShape()==pcb.PAD_SHAPE_OVAL and tuple(p.GetSize())==(150000,740000)
    x,y=xy(p.GetPosition())
    tip=(x,y-.295)
    pos=xy(o.GetStart())
    rad=math.dist(tip,pos)
    rr=o.GetWidth()/2e6
    pen=.075+rr-rad
    chord=2*math.sqrt(.075**2-((rad*rad+.075**2-rr*rr)/(2*rad))**2)
    return dict(radius_um=r0,without_ring_um=r1,land_center=[x,y],start=pos,
                cap_overlap_um=pen*1000,chord_um=chord*1000)
snap=dict(SW4=launch(new,b,'U4.65',series(49),uid(sw4)),
          previous_reset=launch(tracks0,old,'U4.67',reset_f,reset_barrel),
          reset=launch(new,b,'U4.67',reset_f,reset_barrel))
print('LAUNCH',snap)
additional['pmic_launch']=snap
for label in ('SW4','reset'):
    h=snap[label]
    assert h['radius_um']==h['without_ring_um']==23 and h['chord_um']>46.4
    assert h['cap_overlap_um']>6.4 and h['radius_um']>=snap['previous_reset']['radius_um']
    assert h['cap_overlap_um']>=snap['previous_reset']['cap_overlap_um']
# Keep the entire front and back sections distinct from their contact.
sw_pt=list(node(sw4))
near_pt=list(node(stitch))
assert {uid(t) for t in new.values() if t.GetNetname()=='PMIC_SW4'}==set(series(49,50)+[uid(sw4)])
assert sw4.GetDrillValue()==200000 and sw4.GetWidth(F)==450000
assert sum(span(new[i]) for i in series(49,50))<1.178
assert set(l for l in layers if sw4.FlashLayer(l))=={F,B}
assert set(l for l in layers if stitch.FlashLayer(l))=={pcb.In1_Cu,pcb.In4_Cu,B}
assert stitch.GetNetname()=='GND'
assert node(sw4)==(58.392,4.839) and node(stitch)==(60.936,2.552)
assert node(sw4)==xy(new[series(49)[-1]].GetEnd())==xy(new[series(50)[0]].GetStart())
assert all(new[i].GetWidth()==200000 for i in series(49))
assert all(new[i].GetWidth()==400000 for i in series(50))
route_test('SW4 land','PMIC_SW4',F,23,series(49),'U4.65',sw_pt)
route_test('SW4 L404','PMIC_SW4',B,199,series(50),sw_pt,'L404.1')
route_test('PMIC reset land','RESET_N',F,23,series(*reset_f),'U4.67',hole(reset_barrel))
route_test('PMIC VDC pin','PMIC_VDC',F,40,series('15c423ce','e2945e50','38fb84c8','b2007ef7'),'U4.61',hole('cf0be9c6'))
route_test('PMIC VDC filter','PMIC_VDC',B,99,series(60),'C410.1','R411.1','R410.2',hole('cf0be9c6'))
route_test('PMIC VDC return','GND',B,149,series(59),'R411.2','C410.2',hole('22adbd94'))
route_test('PMIC C425 ground','GND',F,149,series('2b4c51b6','af1bac31','c77c74ae'),'C425.2',hole('22adbd94'))
route_test('PMIC C484 return','GND',B,149,series(56),'C484.2',hole('22adbd94'))
route_test('PMIC west common ground','GND',B,149,series(56,76,'9c7b6980'),hole('22adbd94'),'C484.2','C466.2',hole('c0022cfd'))
route_test('PMIC C469 return','GND',B,219,series(66,71),'C469.2','C481.2',near_pt)
route_test('PMIC northern ground','GND',B,149,series(62,71),hole('642e8e9e'),near_pt,'C481.2')
route_test('PMIC C470 return','GND',B,149,series('3ed9a480','df23ed5e','d02db198'),'C470.2',hole('429ab354'))
route_test('PMIC C412 return','GND',B,149,series('c224632a','6ff5167f'),'C412.2',hole('429ab354'))
route_test('PMIC SD input','+3V3_SD',F,40,series('af8f23a9'),'U4.58',hole('1eb61ea3'))
route_test('PMIC SD decoupling','+3V3_SD',B,159,series('acad3f6b'),hole('1eb61ea3'),'C469.1')
route_test('PMIC IO input','+3V3_IO',F,62,series('0da47795','29564a3d'),'U4.55',hole('9259d16f'))
route_test('PMIC IO decoupling','+3V3_IO',B,249,series(75),hole('9259d16f'),'C470.1')
route_test('PMIC PWRON rear','PMIC_PWRON_N',B,99,series('bc1ced10','7654c1da'),'C412.1',hole('98710ec6'))
for i in ('cc7c3fe8','fc569869'):
    route_test('PMIC PWRON '+i,'PMIC_PWRON_N',F,60,series(i),'U4.52',hole('98710ec6'))
route_test('PMIC U4 pin 66','+3V3_SYS',F,62,series('711cf528','4fa7c41e','4962e96a','dd1573a2','0bce38e5'),'U4.66',hole('41e0e270'))
route_test('PMIC C425 input','+3V3_SYS',F,249,series('c9b8786a'),'C425.1',hole('e370d732'))
route_test('PMIC C484 input','+3V3_SYS',B,149,series(57),hole('41e0e270'),'C484.1')
route_test('PMIC SYS parallel face','+3V3_SYS',B,99,series(77,78,79),hole('41e0e270'),at(78),at(78,-1),hole('e370d732'))
route_test('PMIC SYS parallel inner','+3V3_SYS',I2,199,series(58),hole('41e0e270'),hole('e370d732'))
route_test('PMIC SYS C481','+3V3_SYS',B,149,series(63),hole('e370d732'),'C481.1')
route_test('PMIC SYS R410','+3V3_SYS',B,124,series(61),hole('e370d732'),'R410.1')
route_test('PMIC SYS C485','+3V3_SYS',B,149,series('8ff928aa','92c4d0e1','5d69ddd7'),tip('8ff928aa'),'C485.1')
route_test('PMIC C462 live','VDDA0V9_PMU',B,149,series('ce4c3a2f'),tip('ce4c3a2f'),'C462.1')
route_test('PMIC lower return','GND',B,174,series(55),'C485.2','C462.2','C434.2')
# Output arms and two actual plated thermal pads. Verify drill and
# electrical contact to each filled reference independently.
thermal=[]
for j,ref,x,rad in [(51,'C434',59,399),(52,'C444',61,299)]:
    route_test('NPU '+ref,'VDD_NPU',B,399,series(j),'L404.2',ref+'.1')
    pos=(x,10.)
    barrel,=[p for p in b.FindFootprintByReference('U4').Pads() if node(p)==pos]
    assert barrel.GetNumber()=='69' and barrel.GetNetname()=='GND'
    assert barrel.GetAttribute()==pcb.PAD_ATTRIB_PTH and tuple(barrel.GetDrillSize())==(300000,300000)
    assert tuple(barrel.GetSize())==(600000,600000)
    assert all(barrel.IsOnLayer(l) for l in layers)
    assert all(reference(b,l).Contains(barrel.GetPosition()) for l in (pcb.In1_Cu,pcb.In4_Cu))
    assert node(barrel)==xy(new[series(j+2)[-1]].GetEnd())
    route_test('NPU '+ref+' return','GND',B,rad,series(j+2),ref+'.2',at(j+2,-1))
    thermal.append(dict(cap=ref,pth=uid(barrel),at=node(barrel),pad_diameter_um=600,drill_um=300,annulus_um=150,
                        live_mm=sum(span(new[i]) for i in series(j)),return_mm=sum(span(new[i]) for i in series(j+2))))
additional['thermal']=thermal
for obj,site,act in [('C434.1',51,-1),('C444.1',52,-1),('L404.2',51,0),('L404.2',52,0),('L404.1',50,-1)]:
    assert math.dist(node(land(obj)),at(site,act)['point'])<.000003
route_test('L405 direct','+1V8_SYS',F,299,series('72c8689e'),'L405.2',hole('3e3c8ceb'))
route_test('L405 second','+1V8_SYS',F,299,series('7aa94848'),'L405.2',hole('fe3c99bb'))
route_test('L405 parallel','+1V8_SYS',I3,299,series('df74c3a4','f5bc3314'),hole('3e3c8ceb'),hole('fe3c99bb'),reversed_tip('df74c3a4'))
route_test('C435 shoulder','+1V8_SYS',F,199,series('7dbcbdf3','0a8adee0','d34e5620'),'C435.1',hole('3e3c8ceb'))
# Do not inadvertently consume the extra width of the corner on In4.
assert all(new[i].GetWidth()==600000 for i in series(73))
assert sum(span(new[i]) for i in series(73))<=sum(span(exact(i,tracks0)) for i in ('2307fa00','2d7bd30f'))
route_test('PMIC In4 trunk','+3V3_SYS',pcb.In4_Cu,299,series(73,'85b3f841'),at(73),at(73,-1),reversed_tip('85b3f841'))
for net,limit in [('PMIC_SCL',.265),('PMIC_SW4',1.178),('PMIC_PWRON_N',.72),('PMIC_VDC',0.),('+3V3_SD',0.),('RESET_N',0.),('PMIC_SW5',0.)]:
    assert m['lengths'][net][1]-m['lengths'][net][0]<=limit,(net,limit)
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

# All the same checks, on the same copper or a directly identified successor.
for idx,f0 in enumerate(previous['sections']):
    fresh_ids=f0['only']
    endpoints=f0['ends']
    if idx in translated:
        fresh_ids=translated[idx]['only']
        endpoints=translated[idx]['ends']
    assert any(all(z[k]==f0[k] for k in ('label','net','layer','radius_um','verified_radius_um')) and
        z['only']==fresh_ids and (idx in translated or z['uuids']==f0['uuids']) and
        json.loads(json.dumps(z['ends']))==json.loads(json.dumps(endpoints)) for z in erosion),(idx,f0['label'])
print(minimum)
save(s/'vincoli.json',dict(sha256=sha(s/NAME),minimum_um=minimum,reserved_mm=reserved,sections=erosion,
    mdi_mm=lengths,retained_mdi_mm=retained,power_strokes=ramps,power_vias=feeds,future_rails=future,uart=uart,cs1=cs1,
    miso=miso,inherited_count=len(previous['sections']),replaced_sections=translated,tp11=service_check,wifi_contact_radii_um=wifi,extra_checks=additional,gpio2=gpio2,gpio3=gpio3,npu_radii_um=npu_radii,reset=reset,reset_n=reset_n_result))
