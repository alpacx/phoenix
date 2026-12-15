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
    left={i:t for i,t in table.items() if not via(t) and t.GetNetname()==net and t.GetLayer()==layer and (layer!=pcb.F_Cu or i not in ta)}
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

sig='LPDDR4_A0_A'
addr='LPDDR4_A1_A'
cke='LPDDR4_CKE0_B'
rail='+1V1_LPDDR4'
assert set(r['routes'])=={sig} and not r['retained'] and not r['stitches']
spec=r['routes'][sig]
def retained(pads,prefixes,width):
    return dict(pads=pads,barrels=[uid(pick(prev,k))for k in prefixes],sides=[3],width_um=width)
saved={addr:retained(['U1.A10','U2.J2'],['35abb989','1bb9eb94'],200),
       cke:retained(['U1.C16','U2.P4'],['273fe446','6a758a7f'],76.2)}
added_bridges=set(spec['bridges'])
stitches=set(r['stitches'])
delta_bridges=added_bridges|stitches
signals={sig,addr,cke,'GND'}
steps=read(W/'actions.json')
assert not m['components'] and not m['returns']['worse']
assert m['vias'].keys()==delta_bridges
assert all(x['outside_local_antipads_um2']==0 for x in m['coverage'].values())
assert m['coverage'].keys()==m['tracks'].keys()
selector_source=ROOT/'selector-source'/NAME
selector_source.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_dru','phy-joint.kicad_pro'):
    shutil.copyfile(p.parent/nm,selector_source.parent/nm)
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,p,selector_source)
assert sha(selector_source)==read(p.parent/'selector.json')['sha256']
origin_usb=load(selector_source)
g0,c0=ground(origin_usb)

assert ga==g0 and gb==gu
assert gb.keys()-stitches==ga.keys() and all(ga[k]==gb[k]for k in ga)
improved={k:dict(before=ca[k],after=cb[k]) for k in ca if ca[k]!=cb[k]}
assert set(improved)|added_bridges==m['returns']['changed'].keys()
for init,last in ((ca,cb),(c0,cu)):
    assert last.keys()-added_bridges==init.keys()
    assert all(last[i]==init[i] for i in init if i not in improved)
    assert all(last[i][0]<init[i][0] and last[i][1] in stitches for i in improved)
    assert all(last[i][0]<1.55 for i in added_bridges)
assert all(cb[i]==cu[i]for i in set(improved)|added_bridges)
assert max(cb[i][0]for i in spec['barrels'])<1.354
assert not improved and ga==gb and len(added_bridges)==1
selector_changes={i:now[i].GetNetname() for i in cb if cb[i]!=cu.get(i)}
assert selector_changes=={i:prev[i].GetNetname()for i in ca if ca[i]!=c0.get(i)}
added=now.keys()-prev.keys()
adjust={uid(pick(prev,row[1]))for row in steps if row[0]=='ends'}
assert {prev[i].GetNetname() for i in adjust}==signals-{sig}
assert all(now[i].GetNetname()==sig for i in added)
assert set(m['edits'])==added|adjust
assert length(now,addr)<length(prev,addr)
assert 0<length(now,cke)-length(prev,cke)<.077
assert length(now,sig)<19.65
assert 0<length(now,'GND')-length(prev,'GND')<.073
assert widths(now,addr)==widths(prev,addr)
assert widths(now,'GND')==widths(prev,'GND')
assert all(abs((b1-a1)-(length(now,cke)-length(prev,cke)))<1e-6 for a1,b1 in zip(widths(prev,cke),widths(now,cke)))
def only_bridges(before,after):
    x,y=via_shape(before),via_shape(after)
    assert x.keys() < y.keys() and y.keys()-x.keys()==delta_bridges
    assert all(x[i]==y[i]for i in x)
    return {i:y[i]for i in delta_bridges}
assert only_bridges(a,b)==only_bridges(origin_usb,alt)
expect={spec['bridges'][0]:([27759000,9475000],['In3.Cu','B.Cu'],['In3.Cu','B.Cu'])}
bridges={}
for key,(pos,fl,touch) in sorted(expect.items()):
    bridge=now[key]
    n=sig
    assert bridge.GetNetname()==n and list(bridge.GetPosition())==pos
    assert bridge.GetDrillValue()==200000 and all(bridge.GetWidth(l)==450000 for l in b.GetEnabledLayers().CuStack())
    assert flashes(bridge)==flashes(usb[key])==fl
    for br,tab in ((b,now),(alt,usb)):
        conn=br.GetConnectivity()
        obj=tab[key]
        connected={br.GetLayerName(ll) for ll in br.GetEnabledLayers().CuStack() if conn.IsConnectedOnLayer(obj,ll)}
        direct={uid(t):br.GetLayerName(t.GetLayer())for t in conn.GetConnectedTracks(obj) if not via(t)}
        pads={uid(t) for t in conn.GetConnectedItems(obj) if isinstance(t,pcb.PAD)}
        assert connected==set(touch),(n,connected)
        if key in stitches:
            assert uid(pad(br,'U4.69')) in pads and not direct and key in gb
            row=dict(uuid=key,net=n,pos_mm=xy(obj.GetPosition()),layers=fl,connected=sorted(connected),reference='U4.69')
        else:
            assert connected==set(direct.values())
            assert len(direct)==2 and pads=={uid(pad(br,name)) for name in spec['pads']}
            assert uid(pad(br,'U4.69')) in {uid(x) for x in conn.GetConnectedItems(tab[cb[key][1]])}
            row=dict(uuid=key,net=n,pos_mm=xy(obj.GetPosition()),layers=fl,connected=sorted(connected),direct=direct,
                     pads=sorted(pads),nearest_common_mm=cb[key][0],ground=cb[key][1],prior=ca.get(key))
        assert bridges.setdefault(key,row)==row
# Compare native and selector reference loss with the individual signal apertures.
def disk(obj):
    ring=pcb.SHAPE_LINE_CHAIN()
    radius=.3505/math.cos(math.pi/24)+.00001
    x,y=xy(obj.GetPosition())
    for j in range(24):
        phi=(j+.5)*math.pi/12
        ring.Append(vec((x+radius*math.cos(phi),y+radius*math.sin(phi))))
    ring.SetClosed(True)
    window=pcb.SHAPE_POLY_SET()
    window.AddOutline(ring)
    return window
def overlap(br,poly,sides,ignore):
    if not poly.OutlineCount():return {}
    box=poly.BBox()
    hits={}
    for obj in [*br.GetTracks(),*br.GetPads(),*br.GetDrawings()]:
        if via(obj) or uid(obj) in ignore or not obj.GetBoundingBox().Intersects(box):continue
        for side in sides:
            if not obj.IsOnLayer(side):continue
            sh=shadow(obj,side)
            sh.BooleanIntersection(poly)
            if sh.Area():hits[uid(obj)]=sh.Area()/1e6
    return hits
outside_losses={}
for layer in [pcb.In1_Cu,pcb.In4_Cu]:
    m0=m['planes'][b.GetLayerName(layer)]
    assert len(m0['hits'])==(0 if layer==pcb.In1_Cu else 2) and all(i in m['tracks'] and row['net']==sig for i,row in m0['hits'].items())
    assert 0<=m0['gain_mm2']<1e-6 and 0<m0['loss_mm2']<.362
    sides=(pcb.F_Cu,pcb.In2_Cu) if layer==pcb.In1_Cu else (pcb.B_Cu,pcb.In3_Cu)
    for old_board,next_board in ((a,b),(origin_usb,alt)):
        loss=pcb.SHAPE_POLY_SET(reference(old_board,layer))
        loss.BooleanSubtract(reference(next_board,layer))
        gain=pcb.SHAPE_POLY_SET(reference(next_board,layer))
        gain.BooleanSubtract(reference(old_board,layer))
        assert abs(loss.Area()/1e12-m0['loss_mm2'])<1e-6
        assert abs(gain.Area()/1e12-m0['gain_mm2'])<1e-6
        previous_hits=overlap(old_board,loss,sides,set())
        assert set(previous_hits)<={uid(pick(prev,'e35fb16f'))}
        assert not overlap(next_board,loss,sides,set(m['tracks']))
        assert set(overlap(next_board,loss,sides,set()))==set(m0['hits'])
        key=b.GetLayerName(layer)+('_native' if old_board is a else '_selector')
        # A0_A and CKE0_A share an opening. Check the portions outside the A0_A aperture.
        web=pcb.SHAPE_POLY_SET(loss)
        for i in sorted(added_bridges):web.BooleanSubtract(disk(now[i]))
        assert not overlap(next_board,web,sides,set())
        assert not overlap(old_board,web,sides,set(previous_hits))
        neighbour=pick(now,'201d9376')
        assert neighbour.GetNetname()=='LPDDR4_CKE0_A' and xy(neighbour.GetPosition())==(28.105,9.0)
        link=pcb.PCB_TRACK(b)
        link.SetStart(now[spec['bridges'][0]].GetPosition())
        link.SetEnd(neighbour.GetPosition())
        link.SetWidth(708000)
        capsule=shadow(link,pcb.F_Cu)
        initial=loss.Area()/1e6
        loss.BooleanSubtract(capsule)
        outside_losses[key]=dict(gain_um2=gain.Area()/1e6,loss_um2=initial,loss_outside_capsule_um2=loss.Area()/1e6,
                                 web_um2=web.Area()/1e6,web_intersections=0,previous_hits=previous_hits)
        print(key,outside_losses[key],flush=True)
        assert 0<web.Area()<.006*1e12
        assert gain.Area()<1e6 and loss.Area()<1e6
def holes(keys,table):
    def hole(i):
        x,y=xy(table[i].GetPosition())
        return ((x,-y),(x,-y),.1,'PTH')
    return Counter(map(hole,keys))
old_holes,new_holes=export_drills(p),export_drills(q)
assert not old_holes-new_holes
assert new_holes-old_holes==holes(delta_bridges,now)
assert signals|{'GND'}=={v['net'] for x in m['edits'].values() for v in x.values() if v}
ta,tb,tu,t0=map(data,(a,b,alt,origin_usb))
assert prev.keys()<now.keys()
assert all(tb[i]==v for i,v in ta.items() if i not in adjust) and all(tu[i]==v for i,v in t0.items() if i not in adjust)
assert all(tb[i]==tu[i] for i in (tb.keys()-ta.keys())|adjust  )
assert all(tb[i][0] in signals for i in tb.keys()-ta.keys())
assert old['lengths']['EMMC_D0'][1]==length(now,'EMMC_D0')==length(usb,'EMMC_D0')
for table,base in [(now,prev),(usb,idx(origin_usb))]:
    assert all(flashes(t)==flashes(table[i]) for i,t in base.items() if via(t))
def d0_chain(tab):
    strokes=[pick(tab,k)for k in ('67f7980f','89dab87c','ffcf738a')]
    assert all(data(b)[uid(t)]==data(a)[uid(t)] for t in strokes)
    assert all(x.GetEnd()==y.GetStart()for x,y in zip(strokes,strokes[1:]))
    assert strokes[0].GetStart()==pick(tab,'40249448').GetEnd()
    centre=pad(b,'U8001.A3').GetPosition()
    assert pad(b,'U8001.A3').HitTest(strokes[-1].GetEnd()) and pad(b,'U8001.A3').GetSize().x==250000
    assert strokes[-1].GetEnd()==centre
    # The penultimate rounded end remains overlapped with A3 when the short leg is cut.
    contact=225-math.dist(tuple(centre),tuple(strokes[-2].GetEnd()))/1000
    assert contact>0
    return dict(order=[uid(t) for t in strokes],length_um=math.fsum(t.GetLength()/1000 for t in strokes),
                overlap_um=contact,ends_nm=[list(t.GetEnd())for t in strokes])
old_d0=d0_chain(prev)
new_d0=d0_chain(now)
assert new_d0==d0_chain(usb)==old_d0
assert new_d0['length_um']==old_d0['length_um']
assert native_pairs(b,r['controls'])==len(r['controls'])
assert native_pairs(alt,r['controls'])==len(r['controls'])
for k,v in old['return_distance_limits_mm'].items():
    assert cb[uid(pick(now,k))][0]<v
budget=dict(old,sha256=sha(q),lengths={},narrow_mm={})
for n in sorted(set(old['lengths'])|set(old['maximum_growth_mm'])|set(old['remaining_growth_um'])|signals):
    x,y=[length(table,n)for table in (prev,now)]
    if n in old['lengths']:assert x==old['lengths'][n][1],(n,x,old['lengths'][n])
    if n not in signals:assert y==x,(n,x,y)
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

def walk(layout,n,shape,via_ids):
    sequence=[shape['barrels'][0]]+list(via_ids)+[shape['barrels'][1]]
    assert len(sequence)==1+len(shape['sides'])
    rows=[]
    for l,start,end in zip(shape['sides'],sequence,sequence[1:]):
        rows.extend(chain(layout,n,layers[l],start,end,round(shape['width_um']*1000)))
    return rows
all_paths=[]
paths={}
controls={}
retained_path={}
for n,section,bridges_on_path in [(sig,spec,spec['bridges']),(addr,saved[addr],[]),(cke,saved[cke],[]) ]:
    path=walk(now,n,section,bridges_on_path)
    assert path==walk(usb,n,section,bridges_on_path)
    keys={v['uuid']for v in path}
    if n==sig:
        assert keys|added_bridges==added-stitches=={k for trial in r['cuts']for k in trial}
        assert all(t[3]==pcb.F_Cu for i,t in ta.items()if t[0]==n)
        all_paths.extend(dict(x,interrupted='parent')for x in path)
    else:
        original=walk(prev,n,section,bridges_on_path)
        assert [row['uuid']for row in original]==[row['uuid']for row in path]
        assert original==walk(idx(origin_usb),n,section,bridges_on_path)
        assert keys&adjust=={i for i in adjust if prev[i].GetNetname()==n}
    bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(path,path[1:]) if x['layer']==y['layer']]
    assert max([0]+bends)<45
    controls[n]=[]
    front_ids=set()
    for pin,i,side in zip(reversed(section['pads']),section['barrels'],[section['sides'][0],section['sides'][-1]]):
        t=now[i]
        assert i in cu and cu[i]==cb[i] and cb[i][0]<=ca[i][0]
        assert t.GetNetname()==n and t.FlashLayer(layers[side]) and t.FlashLayer(pcb.F_Cu)
        legs=front(now,n,i,pin)
        assert legs==front(usb,n,i,pin)==front(prev,n,i,pin)
        assert not front_ids.intersection(legs)
        front_ids.update(legs)
        row=dict(uuid=i,position_mm=xy(t.GetPosition()),ground_mm=cb[i][0],ground=cb[i][1],
                 previous=flashes(prev[i]),after=flashes(t),pin=pin,front_segments=legs)
        for br,tab in ((b,now),(alt,usb)):
            assert uid(pad(br,'U4.69')) in {uid(x) for x in br.GetConnectivity().GetConnectedItems(tab[row['ground']])}
            conn=br.GetConnectivity()
            assert {l for l in layers if conn.IsConnectedOnLayer(tab[i],l)}=={pcb.F_Cu,layers[side]}
            assert {uid(o) for o in conn.GetConnectedItems(tab[i]) if isinstance(o,pcb.PAD)}=={uid(pad(br,label)) for label in section['pads']}
        controls[n].append(row)
    assert front_ids=={i for i,t in ta.items() if t[0]==n and t[3]==pcb.F_Cu}
    assert front_ids|keys=={i for i,t in tb.items()if t[0]==n}
    launch=math.fsum(now[i].GetLength()/1e6 for i in front_ids)
    assert abs(length(now,n)*1000-total(path)-launch*1000)<.1
    paths[n]=dict(length_um=total(path),front_included_mm=length(now,n),front_mm=launch,segments=len(path),
                  maximum_turn_deg=max([0]+bends),min_leg_um=min(x['length_um']for x in path))
    if n in saved:retained_path[n]=path
assert {o['uuid'] for o in all_paths}==tb.keys()-ta.keys()
def rail_tap(table,br):
    head,joint,via0,via1=[pick(table,k) for k in ['3cd344e3','7331b460','34ccd1f6','27d7c273']]
    body=[pick(table,k)for k in ['750b7dbd','0d150b95','56f53978']]
    path=[head]+body
    assert all(t.GetWidth()==600000 and t.GetLayer()==pcb.In3_Cu and t.GetNetname()==rail for t in path+[joint])
    assert all(i.GetEnd()==j.GetStart()for i,j in zip(path,path[1:]))
    assert joint.GetEnd()==via0.GetPosition() and joint.GetStart()==via1.GetPosition()
    end=path[-1].GetEnd()
    delta=[math.dist(tuple(end),tuple(t.GetPosition()))/1e6 for t in [via0,via1]]
    assert abs(sum(delta)-joint.GetLength()/1e6)<1e-6
    for obj in [via0,via1,*path,joint]:
        assert uid(pad(br,'L403.2')) in {uid(x)for x in br.GetConnectivity().GetConnectedItems(obj)}
    legs=[dict(start_nm=tuple(t.GetStart()),end_nm=tuple(t.GetEnd()))for t in path]
    bend=max(abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(legs,legs[1:]))
    assert bend<45
    before=math.fsum(t.GetLength()/1e6 for t in body)
    return dict(width_um=600,order=[uid(t)for t in body],junction=uid(joint),position=xy(end),bend_deg=bend,
                barrels=[uid(via0),uid(via1)],body_mm=before,along_axis_to_drills_mm=[before+d for d in delta])
rail0,rail1=rail_tap(prev,a),rail_tap(now,b)
assert rail1==rail_tap(usb,alt) and rail0==rail_tap(idx(origin_usb),origin_usb)
assert rail1==rail0
def gnd_return(br,tab):
    first=pick(tab,'e35fb16f')
    last=pick(tab,'8f1d6a05')
    end=pick(tab,'b86a2b34')
    assert first.GetStart()==pad(br,'U2.N4').GetPosition()
    assert first.GetEnd()==last.GetStart() and last.GetEnd()==end.GetPosition()
    assert all(t.GetWidth()==300000 and t.GetLayer()==pcb.F_Cu for t in (first,last))
    assert uid(end) in gb and all(t.GetNetname()=='GND'for t in (first,last,end))
    for obj in [first,last,end]:
        lands={uid(t) for t in br.GetConnectivity().GetConnectedItems(obj) if isinstance(t,pcb.PAD)}
        assert {uid(pad(br,key))for key in ['U2.K4','U2.N4','U4.69']}<=lands
    return dict(from_pad='U2.N4',through=[uid(first),uid(last)],common_ground=uid(end),width_um=300,
                before_offset_um=math.dist(tuple(prev[uid(first)].GetStart()),tuple(first.GetStart()))/1000,
                length_mm=(first.GetLength()+last.GetLength())/1e6)
earth=gnd_return(b,now)
assert earth==gnd_return(alt,usb)
assert not any(t.GetNetname() in ['LPDDR4_CLKP_A','LPDDR4_CLKN_A','VDD_NPU','EMMC_D0','LPDDR4_CKE0_A'] and uid(t) in adjust for t in now.values())
assert set(retained_path)==set(saved)

save(q.parent/'budget.json',budget)
report=dict(sha256=sha(q),parent=sha(p),ordered_path=all_paths,via_evidence=controls,dimensions=paths,
    loss_outside_aperture_um2=outside_losses,d0_before=old_d0,d0_after=new_d0,
    bridges=bridges,retained_path=retained_path,ground_contact=earth,unchanged_drills=sum((old_holes&new_holes).values()),added_pth=len(delta_bridges),
    unchanged_signal_returns=len(ca)-len(improved),improved_returns=improved,common_ground=len(gb),
    rail_before=rail0,rail_after=rail1,selector_identical=True,selector_specific_return_ids=selector_changes,selector_parent_sha256=sha(selector_source),
    unchanged_limits=len(old['return_distance_limits_mm']))
save(q.parent/'percorso.json',report)
print('CPU-DDR',paths)
