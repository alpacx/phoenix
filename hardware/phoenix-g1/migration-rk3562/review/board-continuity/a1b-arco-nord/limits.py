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
    left={i:t for i,t in table.items() if not via(t) and t.GetNetname()==net and t.GetLayer()==layer and (layer!=pcb.F_Cu or i not in ta or net==d2 and not i.startswith(("58bd6a10","752d56b9")))}
    path=[]
    while here!=goal:
        t,=[x for x in left.values() if here in (tuple(x.GetStart()),tuple(x.GetEnd()))]
        end=tuple(t.GetEnd()) if tuple(t.GetStart())==here else tuple(t.GetStart())
        assert end!=here and t.GetWidth()==width
        path.append(dict(uuid=uid(t),net=net,layer=b.GetLayerName(layer),width_um=width/1000,start_nm=here,end_nm=end,
                         length_um=math.dist(here,end)/1000))
        del left[uid(t)]
        here=end
    assert here==goal and path and (not left or net=='LPDDR4_DQ15_B' and layer==pcb.In3_Cu or net in ('LPDDR4_CKE0_A','LPDDR4_DQ7_A') and layer==pcb.In2_Cu)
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
def via_witness(br,tab,i):
    conn=br.GetConnectivity()
    v=tab[i]
    contact=[br.GetLayerName(ll) for ll in br.GetEnabledLayers().CuStack() if conn.IsConnectedOnLayer(v,ll)]
    lands=sorted(uid(t) for t in conn.GetConnectedItems(v) if isinstance(t,pcb.PAD))
    attached={uid(t):tab[uid(t)] for t in conn.GetConnectedTracks(v)}
    direct={k:br.GetLayerName(t.GetLayer()) for k,t in attached.items() if not via(t)}
    rings={}
    for k,t in attached.items():
        if not via(t):continue
        assert t.GetNetname()==v.GetNetname()=='GND'
        assert i in {uid(q)for q in conn.GetConnectedTracks(t)}
        assert v.GetDrillValue()+t.GetDrillValue()==500000
        axis=math.dist(tuple(t.GetPosition()),tuple(v.GetPosition()))/1000
        assert axis>=500
        shared=[l for l in br.GetEnabledLayers().CuStack() if t.FlashLayer(l) and v.FlashLayer(l)]
        overlap={br.GetLayerName(l):(t.GetWidth(l)+v.GetWidth(l))/2000-axis for l in shared}
        assert len(overlap)==6 and min(overlap.values())>10
        rings[k]=dict(axis_um=axis,drill_clearance_um=axis-250,shared_um=overlap)
    shared_layers={l for row in rings.values() for l in row['shared_um']}
    assert len(lands)>=2 and len(contact)>=2
    if v.GetNetname()=='GND':
        assert uid(pad(br,'U4.69')) in lands and set(contact)=={'In1.Cu','In4.Cu'}|set(direct.values())|shared_layers
    else:
        assert set(contact)==set(direct.values())
    return dict(pos_mm=xy(v.GetPosition()),net=v.GetNetname(),pads=lands,contacts=contact,flashes=flashes(v),
                direct=direct,rings=rings,mode=int(v.Padstack().UnconnectedLayerMode()))
def npu(tab,br,section_file):
    rows=[row for row in read(section_file)['sections'] if row['label'].startswith('NPU through ')]
    assert len(rows)==6 and sum(len(row['only'])for row in rows) in (35,36)
    assert [row['layer']for row in rows]==['B.Cu','In3.Cu','In2.Cu','F.Cu','In3.Cu','B.Cu']
    tracks=[];spans=[]
    for row in rows:
        path=[tab[k]for k in row['only']]
        assert all(t.GetNetname()=='VDD_NPU' and t.GetWidth()>=350000 and t.GetLayer()==br.GetLayerID(row['layer']) for t in path)
        assert all(x.GetEnd()==y.GetStart() for x,y in zip(path,path[1:]))
        spans.append(dict(order=row['only'],layer=row['layer'],length_mm=math.fsum(t.GetLength()/1e6 for t in path),
                     squares=math.fsum(t.GetLength()/t.GetWidth() for t in path)))
        tracks.append(path)
    assert tracks[0][0].GetStart()==pad(br,'C434.1').GetPosition()
    assert tracks[-1][-1].GetEnd()==pad(br,'C1623.1').GetPosition()
    barrels=[]
    for x,y in zip(tracks,tracks[1:]):
        assert x[-1].GetEnd()==y[0].GetStart()
        t,=[t for t in tab.values() if via(t) and t.GetPosition()==x[-1].GetEnd()]
        assert t.GetNetname()=='VDD_NPU' and t.GetDrillValue()==200000 and t.GetWidth(pcb.F_Cu)==450000
        assert set(flashes(t))=={br.GetLayerName(u.GetLayer()) for u in (x[-1],y[0])}
        conn=br.GetConnectivity()
        assert {k for k in layers if conn.IsConnectedOnLayer(t,k)}=={x[-1].GetLayer(),y[0].GetLayer()}
        assert {uid(pad(br,key)) for key in ('C434.1','L404.2','C1623.1','U1.1G3')}<={uid(v)for v in conn.GetConnectedItems(t)}
        barrels.append(uid(t))
    length_mm=math.fsum(t['length_mm'] for t in spans)
    spare=(old['new_npu_max_mm']-length_mm)*1000
    assert spare>0 and old['new_npu_max_mm']==30.4
    model=[]
    for temp,factor,plating in [(20,1,20),(85,1,20),(85,.8,15)]:
        sheet=math.fsum(row['squares']*17.24/((35 if row['layer'] in ('F.Cu','B.Cu') else 15.2)*factor)for row in spans)
        barrel=5*17.24*1600/(math.pi*plating*(200+plating))
        model.append(dict(temperature_C=temp,width_factor=factor,plating_um=plating,bridge_mohm=(sheet+barrel)*(1+.00393*(temp-20))))
    return dict(spans=spans,barrels=barrels,length_mm=length_mm,length_spare_um=spare,estimates=model)
layers=list(b.GetEnabledLayers().CuStack())
np0=npu(prev,a,p.parent/'sections.json')
np1=npu(now,b,q.parent/'sections.json')
assert np1==npu(usb,alt,q.parent/"sections.json")
assert np1['length_mm']<30.4
assert all(v['bridge_mohm']-u['bridge_mohm']<.02 for u,v in zip(np0['estimates'],np1['estimates']))
signals={t.GetNetname() for i,t in now.items() if i in m['edits']}
assert gb==gu and all(cb[i][0]==cu[i][0] for i,t in now.items() if i in cb and t.GetNetname() in signals)
assert all(cb[i][0]<=ca[i][0]+1e-8 for i in ca)
witness={i:via_witness(b,now,i) for i in m['vias']}
for i,baseline in witness.items():
    br=alt
    row=via_witness(alt,usb,i)
    if baseline['net']=='GND':
        terminal=uid(pad(br,'R1105.1'))
        assert terminal=='988dd1c8-6b29-40c2-8a6a-579943f9e321' and terminal not in baseline['pads']
        assert row==dict(baseline,pads=sorted(baseline['pads']+[terminal]))
    else:assert row==baseline
assert length(now,'LPDDR4_DQ15_B')<31.5
assert length(now,'LPDDR4_CKE0_A')<=length(prev,'LPDDR4_CKE0_A')
budget=dict(old,sha256=sha(q),lengths={},narrow_mm={})
for n in sorted(set(old['lengths'])|set(old['maximum_growth_mm'])|set(old['remaining_growth_um'])|signals):
    x,y=[length(table,n)for table in (prev,now)]
    if n in old['lengths']:assert x==old['lengths'][n][1],(n,x,old['lengths'][n])
    if n not in signals:assert y==x,(n,x,y)
    budget['lengths'][n]=[x,y]
    for key in ('remaining_growth_um','incremental_spare_um'):
        if n in old[key]:
            budget[key][n]=round(old[key][n]+(x-y)*1000,6)
for n in sorted(set(old['narrow_mm'])|signals):
    x,y=[widths(table,n) for table in (prev,now)]
    if n in old['narrow_mm']:assert all(abs(j-k)<1e-8 for j,k in zip(old['narrow_mm'][n][1],x))
    if n not in signals:assert x==y
    budget['narrow_mm'][n]=[x,y]
save(q.parent/'budget.json',budget)
for key in ('remaining_growth_um','incremental_spare_um'):
    for n,val in budget[key].items():assert val>=0,(n,val)
# Keep the original measured returns and upper bounds in both assemblies.
for key,limit in old['return_distance_limits_mm'].items():
    i=uid(pick(now,key))
    assert cb[i][0]<limit and cu[i][0]<limit
assert signals=={'+1V1_LPDDR4','EMMC_3V3','LPDDR4_A1_B'}
assert native_pairs(b,r['controls'])==native_pairs(alt,r['controls'])==len(r['controls'])
assert length(now,'EMMC_3V3')<length(prev,'EMMC_3V3')
assert length(now,'+1V1_LPDDR4')<length(prev,'+1V1_LPDDR4')
def terminals(br,tab,net):
    conn=br.GetConnectivity()
    return sorted(sorted(uid(x) for x in conn.GetConnectedItems(t) if isinstance(x,pcb.PAD))
                  for t in tab.values() if via(t) and t.GetNetname()==net)
for n in ('EMMC_3V3','+1V1_LPDDR4'):
    assert terminals(a,prev,n)==terminals(b,now,n)==terminals(alt,usb,n)
# Bound the check to the route from the F.Cu pad to the opposite pad.
def signal(br,tab,returns):
    net='LPDDR4_A1_B'
    start=pad(br,'U2.P2')
    end=pad(br,'U1.A18')
    remaining={i:t for i,t in tab.items() if t.GetNetname()==net}
    at=start.GetPosition()
    layer=pcb.F_Cu
    walk=[]
    steps=[]
    while remaining:
        i,=[k for k,t in remaining.items() if (via(t) and t.GetPosition()==at)
                              or (not via(t) and layer==t.GetLayer() and at in (t.GetStart(),t.GetEnd()))]
        t=remaining.pop(i)
        if via(t):
            contact=via_witness(br,tab,i)
            assert contact['pads']==sorted([uid(start),uid(end)])
            sides=set(contact['contacts'])
            sides.remove(br.GetLayerName(layer))
            name,=sides
            layer=br.GetLayerID(name)
            assert t.FlashLayer(layer)
            steps.append(i)
            if i in r['signal_vias']:assert returns[i][0]<1.30
            walk.append(dict(uuid=i,via=contact,return_mm_uuid=returns[i]))
        else:
            assert t.GetWidth()==(100000 if i.startswith('fce8578c') else 76200)
            z=t.GetEnd() if at==t.GetStart() else t.GetStart()
            walk.append(dict(uuid=i,layer=br.GetLayerName(layer),start=xy(at),end=xy(z),
                             length_mm=t.GetLength()/1e6,width_um=t.GetWidth()/1000))
            at=z
    assert at==end.GetPosition() and layer==pcb.F_Cu
    assert steps==[uid(pick(tab,'7365480a')),*r['signal_vias'],uid(pick(tab,'6154642e'))]
    return dict(order=walk,length_mm=length(tab,net),breaks=steps)
# Document centre-line and contact, including the inherited end offset at 41f7a8d7.
def feed(br,tab):
    first,second=[pick(tab,k) for k in ('41f7a8d7','64968671')]
    k=uid(pick(tab,'9445603f'))
    route=[tab[k]]+[tab[i] for i in r['splits']['9445603f'] if i in tab]+[pick(tab,'c304d68f')]
    for x,y in zip(route,route[1:]):assert x.GetEnd()==y.GetStart()
    for t in route:assert t.GetLayer()==pcb.In2_Cu and t.GetWidth()==350000 and t.GetNetname()=='EMMC_3V3'
    ends={}
    for v,t,x in [(first,route[0],route[0].GetStart()),(second,route[-1],route[-1].GetEnd())]:
        assert uid(t) in {uid(o) for o in br.GetConnectivity().GetConnectedTracks(v)}
        overlap=(v.GetWidth(pcb.In2_Cu)+t.GetWidth())/2000-math.dist(tuple(x),tuple(v.GetPosition()))/1000
        assert overlap>139
        ends[uid(v)]=overlap
    mm=math.fsum(t.GetLength()/1e6 for t in route)
    return dict(route=[uid(o) for o in route],length_mm=mm,radial_overlap_um=ends,squares=mm/.35)
def rail(br,tab):
    result={}
    for k in r['rings']:
        i=uid(pick(tab,k))
        witness=via_witness(br,tab,i)
        assert witness['net']=='+1V1_LPDDR4'
        assert set(witness['contacts'])==({'F.Cu','In3.Cu','In2.Cu'} if k=='27d7c273' else {'F.Cu','In3.Cu'})
        for tag in ('7331b460','39e286d6'):
            x=pick(tab,tag)
            assert uid(x) in witness['direct'] and x.GetWidth()==600000 and tab[i].GetPosition() in (x.GetStart(),x.GetEnd())
        result[i]=witness
    return result
memory=signal(b,now,cb)
assert memory==signal(alt,usb,cu)
e0,e1=feed(a,prev),feed(b,now)
assert e1==feed(alt,usb) and e0['radial_overlap_um']==e1['radial_overlap_um'] and e1['squares']<e0['squares']
v0,v1=rail(a,prev),rail(b,now)
assert v1==rail(alt,usb)
for i in v0:
    for key in ('pos_mm','net','pads','contacts','rings'):assert v0[i][key]==v1[i][key]
    assert set(v1[i]['flashes'])==set(v1[i]['contacts'])
    change=v0[i]['direct'].keys()^v1[i]['direct'].keys()
    # KiCad's direct-contact list for a remove-all padstack only lists
    # centre-connected strokes here. Also test the actual plotted-radius
    # overlap of each unchanged peripheral contact and its on-axis feed.
    absent={'34ccd1f6':['f7b3647d','0d150b95'],'27d7c273':['56f53978']}[i[:8]]
    assert change=={uid(pick(prev,k)) for k in absent} and v1[i]['direct'].keys()<v0[i]['direct'].keys()
    if i.startswith('34ccd1f6'):
        for stem,feed_id in [('f7b3647d','96ff5635'),('0d150b95','56f53978')]:
            t,z=pick(now,stem),pick(now,feed_id)
            assert t.GetEnd()==z.GetStart() and z.GetEnd()==now[i].GetPosition()
            assert uid(z) in v1[i]['direct'] and t.GetWidth()==z.GetWidth() and t.GetLayer()==z.GetLayer()
            def overlap(tab):
                x,v=pick(tab,stem),tab[i]
                assert v.FlashLayer(x.GetLayer())
                return (x.GetWidth()+v.GetWidth(x.GetLayer()))/2000-math.dist(tuple(x.GetEnd()),tuple(v.GetPosition()))/1000
            assert overlap(prev)==overlap(now)==overlap(usb) and overlap(now)>9
            v1[i].setdefault('peripheral_overlap_um',{})[uid(t)]=overlap(now)
    else:
        # Former fringe contact is now carried by the full 600 um rail.
        via1,via2=pick(now,'34ccd1f6'),now[i]
        branch,rail_x=pick(now,'56f53978'),pick(now,'7331b460')
        assert branch.GetEnd()==rail_x.GetEnd()==via1.GetPosition() and rail_x.GetStart()==via2.GetPosition()
        assert uid(rail_x) in {uid(x) for x in b.GetConnectivity().GetConnectedTracks(branch)}
        assert branch.GetLayer()==rail_x.GetLayer()==pcb.In3_Cu
        assert e1['squares']<e0['squares']
assert pick(now,'56f53978').GetEnd()==pick(now,'34ccd1f6').GetPosition()
assert pick(now,'56f53978').GetWidth()==600000
save(q.parent/'electrical.json',dict(sha256=sha(q),npu_before=np0,npu_after=np1,vias=witness,
    signal=memory,emmc=[e0,e1],lpddr4_supply=[v0,v1],return_limits=len(old['return_distance_limits_mm'])))
