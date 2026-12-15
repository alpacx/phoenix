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
sig,spec=next(iter(r['routes'].items()))
assert len(r['routes'])==1 and sig=='LPDDR4_DQ9_A'
join_id=spec['bridge']
assert ga==gb==gu and cb.keys()-{join_id}==ca.keys()
assert all(cb[i]==v for i,v in ca.items())
assert cb[join_id][0]<.75 and cu[join_id]==cb[join_id]
assert m['returns']['changed'].keys()=={join_id}
selector_source=ROOT/'selector-source'/NAME
selector_source.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_dru','phy-joint.kicad_pro'):
    shutil.copyfile(p.parent/nm,selector_source.parent/nm)
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,p,selector_source)
assert sha(selector_source)==read(p.parent/'selector.json')['sha256']
origin_usb=load(selector_source)
g0,c0=ground(origin_usb)
assert g0==gu and cu.keys()-{join_id}==c0.keys() and all(cu[i]==v for i,v in c0.items())
selector_changes={i:now[i].GetNetname() for i in cb if cb[i]!=cu.get(i)}
print('selector vias already different',selector_changes)
def only_bridge(old,cur):
    u,v=via_shape(old),via_shape(cur)
    assert all(v[i]==row for i,row in u.items()) and v.keys()-u.keys()=={join_id}
    return v[join_id]
assert only_bridge(a,b)==only_bridge(origin_usb,alt)
bridge=now[join_id]
assert tuple(bridge.GetPosition())==(32025000,9010000)
assert bridge.GetDrillValue()==200000 and bridge.GetWidth(pcb.F_Cu)==450000
assert bridge.GetNetname()==sig and flashes(bridge)==flashes(usb[join_id])==['F.Cu','In2.Cu','B.Cu']
for br,tab in ((b,now),(alt,usb)):
    via1=tab[join_id]
    conn=br.GetConnectivity()
    connected={br.GetLayerName(ll) for ll in br.GetEnabledLayers().CuStack() if conn.IsConnectedOnLayer(via1,ll)}
    direct={br.GetLayerName(k.GetLayer())for k in conn.GetConnectedTracks(via1) if not via(k)}
    pads={uid(item)for item in conn.GetConnectedItems(via1) if isinstance(item,pcb.PAD)}
    assert connected==direct=={'In2.Cu','B.Cu'} and pads=={uid(pad(br,name)) for name in spec['pads']}
    assert uid(pad(br,'U4.69')) in {uid(x) for x in conn.GetConnectedItems(tab[cb[join_id][1]])}
assert not m['components'] and not m['returns']['worse']
added=now.keys()-prev.keys()
adjust=set(r['d0'])
assert all(t['outside_local_antipads_um2']==0 for t in m['coverage'].values())
outside_losses={}
for layer in [pcb.In1_Cu,pcb.In4_Cu]:
    m0=m['planes'][b.GetLayerName(layer)]
    assert m0['hits'] and all(i in added and row['net']==sig for i,row in m0['hits'].items())
    assert m0['gain_mm2']<1e-6 and 0<m0['loss_mm2']<.40
    clearance=pcb.SHAPE_LINE_CHAIN()
    radius=.3505/math.cos(math.pi/24)+.00001
    x,y=xy(bridge.GetPosition())
    for j in range(24):
        phi=(j+.5)*math.pi/12
        clearance.Append(vec((x+radius*math.cos(phi),y+radius*math.sin(phi))))
    clearance.SetClosed(True)
    window=pcb.SHAPE_POLY_SET()
    window.AddOutline(clearance)
    for old_board,next_board in ((a,b),(origin_usb,alt)):
        loss=pcb.SHAPE_POLY_SET(reference(old_board,layer))
        loss.BooleanSubtract(reference(next_board,layer))
        assert abs(loss.Area()/1e12-m0['loss_mm2'])<1e-6
        sides=(pcb.F_Cu,pcb.In2_Cu) if layer==pcb.In1_Cu else (pcb.B_Cu,pcb.In3_Cu)
        # Test all old copper against the full loss, including the new hole.
        # KiCad's polygon subtraction can leave isolated integer-grid slivers.
        # No sliver may overlap a track or land in either configuration.
        def intersections(br):
            box=loss.BBox()
            if not loss.OutlineCount():return
            for obj in [*br.GetTracks(),*br.GetPads(),*br.GetDrawings()]:
                if via(obj) or not obj.GetBoundingBox().Intersects(box):continue
                for side in sides:
                    if not obj.IsOnLayer(side):continue
                    shadow1=shadow(obj,side)
                    shadow1.BooleanIntersection(loss)
                    assert shadow1.Area()==0,(uid(obj),shadow1.Area(),br.GetLayerName(layer))
        intersections(old_board)
        loss.BooleanSubtract(window)
        key=b.GetLayerName(layer)+('_native' if old_board is a else '_selector')
        outside_losses[key]=loss.Area()/1e6
        assert outside_losses[key]<1
        intersections(next_board)
        diff=pcb.SHAPE_POLY_SET(reference(next_board,layer))
        diff.BooleanSubtract(reference(old_board,layer))
        assert diff.Area()/1e12<1e-6
# Check the actual incremental Excellon tool, location and plating.
old_holes,new_holes=export_drills(p),export_drills(q)
delta_drills=Counter({((32.025,-9.01),(32.025,-9.01),.1,'PTH'):1})
assert old_holes+delta_drills==new_holes,(new_holes-old_holes,old_holes-new_holes)
signals=set(r['routes'])
assert signals|{'EMMC_D0'}=={v['net'] for x in m['edits'].values() for v in x.values() if v}
assert set(m['edits'])==added|adjust and prev.keys()<now.keys()
ta,tb,tu,t0=map(data,(a,b,alt,origin_usb))
assert all(tb[i]==v for i,v in ta.items() if i not in adjust) and all(tu[i]==v for i,v in t0.items() if i not in adjust)
assert all(tb[i]==tu[i] for i in (tb.keys()-ta.keys())|adjust)
assert all(tb[i][0] in signals for i in tb.keys()-ta.keys())
assert all(tb[i][0]==ta[i][0]=='EMMC_D0' and tb[i][3:]==ta[i][3:]==(pcb.B_Cu,200000) for i in adjust)
for table,base in [(now,prev),(usb,idx(origin_usb))]:
    assert all(flashes(t)==flashes(table[i]) for i,t in base.items() if via(t))
def d0_chain(tab):
    strokes=[pick(tab,k)for k in ('67f7980f','89dab87c','ffcf738a')]
    assert {uid(t) for t in strokes}==adjust
    assert all(x.GetEnd()==y.GetStart()for x,y in zip(strokes,strokes[1:]))
    assert strokes[0].GetStart()==pick(tab,'40249448').GetEnd()
    centre=pad(b,'U8001.A3').GetPosition()
    assert pad(b,'U8001.A3').HitTest(strokes[-1].GetEnd()) and pad(b,'U8001.A3').GetSize().x==250000
    if tab!=prev:assert strokes[-1].GetEnd()==centre
    # The penultimate rounded end remains overlapped with A3 when the short leg is cut.
    contact=225-math.dist(tuple(centre),tuple(strokes[-2].GetEnd()))/1000
    assert contact>0
    return dict(order=[uid(t) for t in strokes],length_um=math.fsum(t.GetLength()/1000 for t in strokes),
                overlap_um=contact,ends_nm=[list(t.GetEnd())for t in strokes])
old_d0=d0_chain(prev)
new_d0=d0_chain(now)
assert new_d0==d0_chain(usb) and new_d0['overlap_um']>old_d0['overlap_um']
assert new_d0['length_um']<old_d0['length_um']
assert native_pairs(b,r['controls'])==len(r['controls'])
assert native_pairs(alt,r['controls'])==len(r['controls'])
for k,v in old['return_distance_limits_mm'].items():
    assert cb[uid(pick(now,k))][0]<v
budget=dict(old,sha256=sha(q),lengths={},narrow_mm={})
for n in sorted(set(old['lengths'])|set(old['maximum_growth_mm'])|set(old['remaining_growth_um'])|signals):
    x,y=[length(table,n)for table in (prev,now)]
    if n in old['lengths']:assert x==old['lengths'][n][1],(n,x,old['lengths'][n])
    if n=='EMMC_D0':assert y<x
    elif n not in signals:assert y==x,(n,x,y)
    budget['lengths'][n]=[x,y]
    for key in ('remaining_growth_um','incremental_spare_um'):
        if n in old[key]:
            budget[key][n]=round(old[key][n]+(x-y)*1000,6)
            assert budget[key][n]>=0
for n in sorted(set(old['narrow_mm'])|signals):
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
    layer1,layer2=[layers[o] for o in spec['sides']]
    keys=spec['barrels']
    assert not any(net==n for i,(net,_,__,l,___) in ta.items() if l!=pcb.F_Cu)
    def route(tab):
        return chain(tab,n,layer1,keys[0],join_id,76200)+chain(tab,n,layer2,join_id,keys[1],76200)
    path=route(now)
    assert path==route(usb)
    assert {row['uuid'] for row in path}=={k for trial in r['cuts'] for k in trial if k!=join_id and tb[k][0]==n}
    bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(path,path[1:]) if x['layer']==y['layer']]
    assert max([0]+bends)<45
    controls[n]=[]
    front_ids=set()
    for pin,i,side in zip(reversed(spec['pads']),keys,(layer1,layer2)):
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
save(q.parent/'budget.json',budget)
report=dict(sha256=sha(q),parent=sha(p),ordered_path=all_paths,via_evidence=controls,dimensions=paths,
    loss_outside_aperture_um2=outside_losses,d0_before=old_d0,d0_after=new_d0,
    bridge=dict(uuid=join_id,net=sig,nearest_common_mm=cb[join_id][0],ground=cb[join_id][1],
           pos_mm=xy(bridge.GetPosition()),layers=flashes(bridge),connected=sorted(connected),pads=sorted(pads)),
    unchanged_drills=sum(old_holes.values()),added_pth=1,all_copper_returns_unchanged=len(ca),common_ground=len(ga),
    selector_identical=True,selector_specific_return_ids=selector_changes,selector_parent_sha256=sha(selector_source),
    unchanged_limits=len(old['return_distance_limits_mm']))
save(q.parent/'percorso.json',report)
print('CPU-DDR',paths)
