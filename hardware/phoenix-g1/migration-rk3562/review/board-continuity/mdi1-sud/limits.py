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
    while left:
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
    assert x==stop,(stop,x)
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
        if pair in (2,3):
            assert all(abs(u[k]-v[k])<.000001 for k in u),(net,u,v)
        if pair==0:
            assert 0<delta<.375 and u['B.Cu']==v['B.Cu']
            assert all(uid(t) not in changed for t in strips(new,net,B))
        if pair!=1:retained[net]=dict(before=u,after=v,delta=delta)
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
# Measure where the full-width trunks intersect actual drill discs. Restrict
# each witness to its own branch. Do not rely on an automatically flashed ring.
def series(*keys):
    out=[]
    for j in keys:
        if isinstance(j,str):out.append(uid(exact(j)))
        else:
            assert actions[j][0]=='track'
            out.extend(tag(j,k) for k in range(len(actions[j][-1])-1))
    return out
feeds=[]
for key,side,keys,w,dia in [('8ee66fc4',I3,(16,),1550,600),('6736d79c',I2,(152,),1050,550),
        ('ef325adf',B,(32,77),1550,600),('e080ef91',B,(32,77),1550,600),
        ('ef325adf',I3,(34,76),1550,600),('e080ef91',I3,(34,76),1550,600)]:
    via_obj=exact(key)
    assert via_obj.GetWidth(F)==dia*1000 and via_obj.GetDrillValue()==300000 and via_obj.FlashLayer(side)
    items=[new[i] for i in series(*keys)]
    assert all(t.GetWidth()==1000*w and t.GetLayer()==side and t.GetNetname()==via_obj.GetNetname() for t in items)
    gap=min(film.point_segment(node(via_obj),xy(t.GetStart()),xy(t.GetEnd())) for t in items)
    overlap=w/2000+.15-gap
    print(key,b.GetLayerName(side),overlap)
    assert overlap>.1
    feeds.append(dict(uuid=uid(via_obj),layer=b.GetLayerName(side),trunk_width_um=w,distance_mm=gap,drill_overlap_mm=overlap))
def hole(key):return list(node(exact(key)))
def at(j):return dict(point=[v/1000 for v in actions[j][-1][0]])
a3,b3,a8,b8=map(hole,['8ee66fc4','c668e769','ef325adf','e080ef91'])
assert exact('c668e769').GetWidth(F)==600000 and exact('c668e769').GetDrillValue()==300000
core='+1V0_PHY'
add_section('U5.3 to C512',core,F,99,series('063ec98c',9,10,11),['U5.3',a3,b3,'C512.1'])
add_section('U5.3 double feed',core,I3,274,series(16,17,18),[at(16),a3,b3])
add_section('U5.8',core,F,99,series('c58b43ae',28,29),['U5.8',a8,b8])
add_section('U5.8 double feed',core,I3,299,series(34,35,36,76),[at(34),a8,b8])
add_section('U5.8 distribution',core,B,299,series(32,77,30,31,72),[at(32),a8,b8])
add_section('C513',core,B,199,series(30,'78fed119'),[b8,'C513.1'])
add_section('C518','+3V3_PHY',I2,279,series(152,153),[at(152),hole('6736d79c')])
add_section('C522 return','GND',B,139,series('bc7b5df4',39),['C522.2',hole('c247f44f')])
add_section('C512 return','GND',F,149,series(14),['C512.2',hole('182f4bcf')])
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
print(minimum)
save(s/'vincoli.json',dict(sha256=sha(s/NAME),minimum_um=minimum,reserved_mm=reserved,sections=erosion,
    mdi_mm=lengths,retained_mdi_mm=retained,power_strokes=ramps,power_vias=feeds))
