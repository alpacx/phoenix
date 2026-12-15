"""Recompute the parent length budgets, the via returns and the actual DDR path."""
from check_c1643_banco import *
from check_board import records
from collections import defaultdict
r=read(W/'route.json')
p,q=[ROOT/r[k]/NAME for k in ('source','stage')]
u=ROOT/'overlay'/NAME
a,b,alt=map(load,(p,q,u))
m=read(q.parent/'margini.json')
old=read(p.parent/'budget.json')
assert sha(p)==r['sha256']==old['sha256']
assert sha(q)==m['sha256']==read(q.parent/'verifica.json')['sha256']
assert sha(u)==read(q.parent/'selector.json')['sha256']
def via(t):return isinstance(t,pcb.PCB_VIA)
def idx(br):return {uid(t):t for t in br.GetTracks()}
def data(br):
    return {uid(t):(t.GetNetname(),tuple(t.GetStart()),tuple(t.GetEnd()),t.GetLayer(),t.GetWidth())
            for t in br.GetTracks() if not via(t)}
def via_shape(br):
    return {uid(t):(t.GetNetname(),tuple(t.GetPosition()),int(t.GetViaType()),t.TopLayer(),t.BottomLayer(),t.GetDrillValue(),
                tuple(t.GetWidth(l) for l in br.GetEnabledLayers().CuStack())) for t in br.GetTracks() if via(t)}
def flashes(t):
    return [b.GetLayerName(l)for l in b.GetEnabledLayers().CuStack() if t.FlashLayer(l)]
def pad(br,s):
    x,y=s.split('.')
    return br.FindFootprintByReference(x).FindPadByNumber(y)
def pick(table,key):
    t,=[v for i,v in table.items() if i.startswith(key)]
    return t
def chain(table,net,layer,first,last,width):
    here=tuple(pick(table,first).GetPosition())
    goal=tuple(pick(table,last).GetPosition())
    left={i:t for i,t in table.items() if not via(t) and t.GetNetname()==net and t.GetLayer()==layer}
    path=[]
    while left:
        t,=[x for x in left.values() if here in (tuple(x.GetStart()),tuple(x.GetEnd()))]
        end=tuple(t.GetEnd()) if tuple(t.GetStart())==here else tuple(t.GetStart())
        assert end!=here and t.GetWidth()==width
        path.append(dict(uuid=uid(t),net=net,layer=b.GetLayerName(layer),width_um=width/1000,start_nm=here,end_nm=end,
                         length_um=math.dist(here,end)/1000))
        del left[uid(t)]
        here=end
    assert here==goal and path
    return path
def length(table,n):
    return round(math.fsum(t.GetLength()/1e6 for t in table.values() if not via(t) and t.GetNetname()==n),6)
def widths(table,n):
    lengths=[(t.GetWidth(),t.GetLength()/1e6)for t in table.values() if not via(t) and t.GetNetname()==n]
    return [math.fsum(d for w,d in lengths if w<=cut) for cut in (120000,127000,150000)]
def ground(br):
    fill=[(l,reference(br,l))for l in (pcb.In1_Cu,pcb.In4_Cu)]
    vs=[v for v in br.GetTracks() if via(v)]
    gs={uid(v):xy(v.GetPosition()) for v in vs if v.GetNetname()=='GND'
        and all(v.FlashLayer(l) and sh.Contains(v.GetPosition()) for l,sh in fill)}
    return gs,{uid(t):min((math.dist(xy(t.GetPosition()),pt),i) for i,pt in gs.items()) for t in vs if t.GetNetname()!='GND'}
prev,now,usb=map(idx,(a,b,alt))
ga,ca=ground(a)
gb,cb=ground(b)
gu,cu=ground(alt)
assert ga==gb==gu and ca==cb
selector_source=ROOT/'selector-source'/NAME
selector_source.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_dru','phy-joint.kicad_pro'):
    shutil.copyfile(p.parent/nm,selector_source.parent/nm)
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,p,selector_source)
assert sha(selector_source)==read(p.parent/'selector.json')['sha256']
origin_usb=load(selector_source)
g0,c0=ground(origin_usb)
assert g0==gu and c0==cu
selector_changes={i:now[i].GetNetname() for i in cb if cb[i]!=cu.get(i)}
print('selector vias already different',selector_changes)
assert via_shape(a)==via_shape(b)
assert not m['components'] and not m['returns']['worse']
assert all(not x['hits'] and x['loss_mm2']<1e-6 for x in m['planes'].values())
assert all(x['outside_local_antipads_um2']==0 for x in m['coverage'].values())
for l in (pcb.In1_Cu,pcb.In4_Cu):
    loss=pcb.SHAPE_POLY_SET(reference(origin_usb,l))
    loss.BooleanSubtract(reference(alt,l))
    assert loss.Area()<1e6
    diff=pcb.SHAPE_POLY_SET(reference(alt,l))
    diff.BooleanSubtract(reference(origin_usb,l))
    assert abs(diff.Area()/1e12-m['planes'][b.GetLayerName(l)]['gain_mm2'])<1e-6
# Identical holes and land patterns, also on the selector copy for both transitions.
assert export_drills(p)==export_drills(q)
signals=set(r['routes'])
edited=set(r['edited'])
adjust={i for spec in r['edited'].values() for i in spec['affected']}
assert signals|edited=={v['net'] for x in m['edits'].values() for v in x.values() if v}
assert set(m['edits'])==adjust|(now.keys()-prev.keys()) and prev.keys()<now.keys()
ta,tb,tu,t0=map(data,(a,b,alt,origin_usb))
assert all(tb[i]==v for i,v in ta.items() if i not in adjust) and all(tu[i]==v for i,v in t0.items() if i not in adjust)
assert all(tb[i]==tu[i] for i in (tb.keys()-ta.keys())|adjust)
assert all(tb[i][0]==ta[i][0] and tb[i][3:]==ta[i][3:]==(pcb.In3_Cu,200000) for i in adjust)
assert all(not prev[i].IsLocked() for i in adjust)
assert all(via(prev[i]) or tb[i]==ta[i]for i in prev.keys()-adjust)
assert all(tb[i][0] in signals for i in tb.keys()-ta.keys())
assert via_shape(origin_usb)==via_shape(alt)
for table,base in [(now,prev),(usb,idx(origin_usb))]:
    assert all(flashes(t)==flashes(table[i]) for i,t in base.items() if via(t))
for plane in m['planes'].values():
    assert plane['gain_mm2']<1e-6 and plane['loss_mm2']<1e-6
assert native_pairs(b,r['controls'])==len(r['controls'])
assert native_pairs(alt,r['controls'])==len(r['controls'])
for k,v in old['return_distance_limits_mm'].items():
    assert cb[uid(pick(now,k))][0]<v
budget=dict(old,sha256=sha(q),lengths={},narrow_mm={})
for n in sorted(set(old['lengths'])|set(old['maximum_growth_mm'])|set(old['remaining_growth_um'])|signals|edited):
    x,y=[length(table,n)for table in (prev,now)]
    if n in old['lengths']:assert x==old['lengths'][n][1],(n,x,old['lengths'][n])
    if n=='EMMC_D0':assert x-y>.049
    elif n=='LPDDR4_RESETN':assert 0<y-x<.206 and n not in old['remaining_growth_um'] and n not in old['incremental_spare_um']
    elif n not in signals:assert y==x,(n,x,y)
    budget['lengths'][n]=[x,y]
    for key in ('remaining_growth_um','incremental_spare_um'):
        if n in old[key]:
            budget[key][n]=round(old[key][n]+(x-y)*1000,6)
            assert budget[key][n]>=0
for n in sorted(set(old['narrow_mm'])|signals|edited):
    x,y=[widths(table,n) for table in (prev,now)]
    if n in old['narrow_mm']:assert all(abs(j-k)<1e-8 for j,k in zip(old['narrow_mm'][n][1],x))
    if n not in signals:assert x==y
    budget['narrow_mm'][n]=[x,y]
def total(t):return math.fsum(x['length_um'] for x in t)
def turn(row):
    x,y=row['start_nm']
    u,v=row['end_nm']
    return math.degrees(math.atan2(v-y,u-x))
def front(tab,n,via_id,pin):
    pt=tuple(tab[via_id].GetPosition())
    goal=tuple(pad(b,pin).GetPosition())
    strips={i:t for i,t in tab.items() if not via(t) and t.GetNetname()==n and t.GetLayer()==pcb.F_Cu}
    legs=[]
    while pt!=goal:
        hits=[(i,t)for i,t in strips.items() if pt in (tuple(t.GetStart()),tuple(t.GetEnd()))]
        assert len(hits)==1,(n,pt,goal,len(hits))
        i,t=hits[0]
        other=[p for p in (tuple(t.GetStart()),tuple(t.GetEnd())) if p!=pt]
        pt,=other
        assert t.GetWidth()>=76200
        legs.append(i)
        del strips[i]
    return legs
layers=[pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu,pcb.B_Cu]
all_paths=[]
paths={}
controls={}
for n,spec in sorted(r['routes'].items()):
    side=layers[spec['side']]
    keys=spec['barrels']
    assert not any(net==n for i,(net,_,__,l,___) in ta.items() if l!=pcb.F_Cu)
    def route(tab):return chain(tab,n,side,*keys,round(spec['width_um']*1000))
    path=route(now)
    assert path==route(usb)
    assert {row['uuid'] for row in path}=={k for trial in r['cuts'] for k in trial if tb[k][0]==n}
    bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(path,path[1:])]
    assert max([0]+bends)<45
    controls[n]=[]
    front_ids=set()
    for pin,i in zip(reversed(spec['pads']),keys):
        t=now[i]
        assert i in cu and cu[i]==cb[i]
        assert t.GetNetname()==n and t.FlashLayer(side) and t.FlashLayer(pcb.F_Cu)
        legs=front(now,n,i,pin)
        assert legs==front(usb,n,i,pin)==front(prev,n,i,pin)
        assert not front_ids.intersection(legs)
        front_ids.update(legs)
        row=dict(uuid=i,position_mm=xy(t.GetPosition()),ground_mm=cb[i][0],ground=cb[i][1],
                 previous=flashes(prev[i]),after=flashes(t),pin=pin,front_segments=legs)
        for br,tab in ((b,now),(alt,usb)):
            assert uid(pad(br,'U4.69')) in {uid(x) for x in br.GetConnectivity().GetConnectedItems(tab[row['ground']])}
        controls[n].append(row)
    assert front_ids=={i for i,t in ta.items() if t[0]==n}
    assert abs(length(now,n)*1000-total(path)-length(prev,n)*1000)<.1
    all_paths.extend(dict(x,interrupted='parent')for x in path)
    paths[n]=dict(length_um=total(path),front_included_mm=length(now,n),front_mm=length(prev,n),segments=len(path),
                  maximum_turn_deg=max([0]+bends),min_leg_um=min(x['length_um']for x in path))
assert {o['uuid'] for o in all_paths}==tb.keys()-ta.keys()
def order_chain(tab,net,cfg):
    items=[]
    assert len(cfg['keys'])==len(cfg['reverse'])
    assert {i for i,t in tab.items() if not via(t) and t.GetNetname()==net and t.GetLayer()==pcb.In3_Cu}==set(cfg['keys'])
    for k,rev in zip(cfg['keys'],cfg['reverse']):
        t=tab[k]
        head,end=(t.GetEnd(),t.GetStart()) if rev else (t.GetStart(),t.GetEnd())
        assert tuple(head)!=tuple(end) and t.GetWidth()==200000 and t.GetNetname()==net
        if items:assert items[-1]['end_nm']==tuple(head)
        items.append(dict(uuid=k,start_nm=tuple(head),end_nm=tuple(end),length_um=t.GetLength()/1000))
    path=[]
    for node in [items[0]['start_nm'],items[-1]['end_nm']]:
        vid,=[i for i,t in tab.items() if via(t) and t.GetNetname()==net and tuple(t.GetPosition())==node]
        assert tab[vid].FlashLayer(pcb.In3_Cu)
        path.append(vid)
    bends=[abs((turn(x)-turn(y)+180)%360-180)for x,y in zip(items,items[1:])]
    return dict(order=items,barrels=path,maximum_turn_deg=max(bends),length_um=total(items))
retained={}
for net,cfg in r['edited'].items():
    f,g=order_chain(prev,net,cfg),order_chain(now,net,cfg)
    assert f['barrels']==g['barrels'] and g['maximum_turn_deg']<45
    assert g==order_chain(usb,net,cfg) and f==order_chain(idx(origin_usb),net,cfg)
    assert all(t['length_um']>200 for t in g['order'] if t['uuid'] in adjust)
    retained[net]=dict(before=f,after=g,delta_um=g['length_um']-f['length_um'])
save(q.parent/'budget.json',budget)
report=dict(sha256=sha(q),parent=sha(p),ordered_path=all_paths,regional_paths=retained,via_evidence=controls,dimensions=paths,
    unchanged_drills=True,all_copper_returns_unchanged=len(cb),common_ground=len(ga),
    selector_identical=True,selector_specific_return_ids=selector_changes,selector_parent_sha256=sha(selector_source),
    unchanged_limits=len(old['return_distance_limits_mm']))
save(q.parent/'percorso.json',report)
print('CPU-DDR',paths)
