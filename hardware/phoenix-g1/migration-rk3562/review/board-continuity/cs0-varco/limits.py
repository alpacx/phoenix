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
sig='LPDDR4_CS0N_A'
power='EMMC_3V3'
allowed={sig,power,'EMMC_RESET_N','GND'}
assert {v['net'] for x in m['edits'].values() for v in x.values() if v}==allowed
removed={i for i in prev if i not in now}
assert {i[:8] for i in removed}=={'a624eccd','21e7c39f','573843fd','6f74a80d'}
ta,tb,tu=map(data,(a,b,alt))
assert all(tb[i]==v for i,v in ta.items() if i not in removed)
assert all(tb[i]==tu[i] for i in tb.keys()-ta.keys())
assert all(tb[i][0] in (sig,power) for i in tb.keys()-ta.keys())
assert {i[:8] for i,t in prev.items() if via(t) and flashes(t)!=flashes(now[i])}=={'c4a4510d','79171a3f'}
for k in ('c4a4510d','79171a3f'):
    x,y,z=[pick(t,k)for t in (prev,now,usb)]
    assert flashes(y)==flashes(z)
    for br,t in ((a,x),(b,y),(alt,z)):
        c=br.GetConnectivity()
        assert {br.GetLayerName(l)for l in br.GetEnabledLayers().CuStack() if c.IsConnectedOnLayer(t,l)} <= set(flashes(y))
        assert not t.IsLocked()
assert native_pairs(b,r['controls'])==len(r['controls'])
assert native_pairs(alt,r['controls'])==len(r['controls'])
for k,v in old['return_distance_limits_mm'].items():
    assert cb[uid(pick(now,k))][0]<v
budget=dict(old,sha256=sha(q),lengths={},narrow_mm={})
for n in sorted(set(old['lengths'])|set(old['maximum_growth_mm'])|set(old['remaining_growth_um'])|allowed):
    x,y=[length(table,n)for table in (prev,now)]
    if n in old['lengths']:assert x==old['lengths'][n][1],(n,x,old['lengths'][n])
    if n!=sig:assert y<=x,(n,x,y)
    budget['lengths'][n]=[x,y]
    for key in ('remaining_growth_um','incremental_spare_um'):
        if n in old[key]:
            budget[key][n]=round(old[key][n]+(x-y)*1000,6)
            assert budget[key][n]>=0
for n in sorted(set(old['narrow_mm'])|allowed):
    x,y=[widths(table,n) for table in (prev,now)]
    if n in old['narrow_mm']:assert all(abs(j-k)<1e-8 for j,k in zip(old['narrow_mm'][n][1],x))
    if n!=sig:assert x==y
    budget['narrow_mm'][n]=[x,y]
def route(tab):
    return chain(tab,sig,pcb.In3_Cu,'3a2063fc','ce59aa49',76200)
def branch(tab):
    return chain(tab,power,pcb.In3_Cu,'41f7a8d7','d3fe68f2',500000)
trace=route(now)
assert trace==route(usb) and branch(now)==branch(usb)
assert {row['uuid'] for row in trace}=={k for trial in r['cuts'] for k in trial}
def total(t):return math.fsum(x['length_um'] for x in t)
assert total(branch(now))<total(branch(prev))
assert total(trace)<34679.028
def turn(row):
    x,y=row['start_nm']
    u,v=row['end_nm']
    return math.degrees(math.atan2(v-y,u-x))
bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(trace,trace[1:])]
assert max(bends)<45
assert not any(net==sig for i,(net,_,__,l,___) in ta.items() if l!=pcb.F_Cu)
controls={}
for n in (sig,power,'EMMC_RESET_N','LPDDR4_A1_A'):
    controls[n]=[dict(uuid=i,position_mm=xy(t.GetPosition()),ground_mm=cb[i][0],ground=cb[i][1],
                previous=flashes(prev[i]),after=flashes(t)) for i,t in sorted(now.items()) if via(t) and t.GetNetname()==n]
    for v in controls[n]:
        assert v['uuid'] in cu and cu[v['uuid']]==cb[v['uuid']]
        assert uid(pad(b,'U4.69')) in {uid(x) for x in b.GetConnectivity().GetConnectedItems(now[v['ground']])}
# Recheck both launches and the contact at the centre of each fixed barrel.
for t in (now,usb):
    for pin,key in zip(('U2.H4','U1.B11'),('3a2063fc','ce59aa49')):
        via_pt=tuple(pick(t,key).GetPosition())
        pad_pt=tuple(pad(b,pin).GetPosition())
        assert any(z.GetNetname()==sig and z.GetLayer()==pcb.F_Cu and not via(z)
                and {tuple(z.GetStart()),tuple(z.GetEnd())}=={via_pt,pad_pt} for z in t.values())
save(q.parent/'budget.json',budget)
report=dict(sha256=sha(q),parent=sha(p),ordered_path=[dict(x,interrupted='parent')for x in trace],
    via_evidence=controls,length_um=total(trace),maximum_turn_deg=max(bends),front_included_mm=length(now,sig),
    unchanged_drills=True,all_copper_returns_unchanged=len(cb),common_ground=len(ga),
    supply_before_um=total(branch(prev)),supply_after_um=total(branch(now)),supply_before=branch(prev),supply_after=branch(now),
    a1_a_mm=length(now,'LPDDR4_A1_A'),selector_identical=True,selector_specific_return_ids=selector_changes,selector_parent_sha256=sha(selector_source),unchanged_limits=len(old['return_distance_limits_mm']))
save(q.parent/'percorso.json',report)
print('CPU-DDR',total(trace),'supply',total(branch(prev)),total(branch(now)),controls[sig])
