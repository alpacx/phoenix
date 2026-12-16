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


sig='LPDDR4_DQ14_A'
addr='LPDDR4_A1_A'
cke='LPDDR4_CKE0_B'
rail='+1V1_LPDDR4'
a0='LPDDR4_A0_A'
a5='LPDDR4_A5_B'
reset='LPDDR4_RESETN'
dq='LPDDR4_DM0_A'
d7='LPDDR4_DQ7_A'
d2='LPDDR4_DQ2_A'
d6='LPDDR4_DQ6_A'
d8='LPDDR4_DQ8_A'
cs='LPDDR4_CS0N_A'
cka='LPDDR4_CKE0_A'
assert set(r['routes'])=={dq} and not r['retained'] and len(r['stitches'])==2
clock='LPDDR4_CLKP_B'
def id0(k):return uid(pick(prev,k))
spec=dict(pads=['U2.C9','U1.A3'],barrels=[id0('db122e67')],bridges=[id0('af39779e')],sides=[2,0],width_um=76.2)
def retained(pads,prefixes,width):
    return dict(pads=pads,barrels=[uid(pick(prev,k))for k in prefixes],sides=[3],width_um=width,bridges=[])
saved={addr:retained(['U1.A10','U2.J2'],['35abb989','1bb9eb94'],200),
       cke:retained(['U1.C16','U2.P4'],['273fe446','6a758a7f'],76.2),
       a5:retained(['U1.1A8','U2.P11'],['736bec16','3301f0c1'],76.2),
       reset:retained(['U1.1B11','U2.T11'],['f6d17d64','ee740707'],200),
       a0:dict(pads=['U1.B10','U2.H2'],barrels=[uid(pick(prev,k)) for k in ('e2ee3223','e8e760e8')],
               width_um=76.2,sides=[5,3],bridges=[uid(pick(prev,'b55458df'))])}
saved['LPDDR4_A4_B']=retained(['U1.1A9','U2.R11'],['6c53e1f0','bac6f921'],76.2)
saved['LPDDR4_DQ15_A']=retained(['U1.B3','U2.B9'],['c848a81a','2d3b4f85'],76.2)
saved['LPDDR4_DQ15_A']['sides']=[5]
saved['LPDDR4_DM1_A']=retained(['U1.A2','U2.C10'],['3ca8962b','f7422d4f'],76.2)
saved['LPDDR4_DM1_A']['sides']=[5]
saved['LPDDR4_DQ9_A']=retained(['U1.C1','U2.C11'],['6eb3f56a','120b67e2'],76.2)
saved['LPDDR4_DQ9_A'].update(sides=[2,5],bridges=[uid(pick(prev,'5eb736ca'))])
saved['LPDDR4_DQ15_B']=dict(pads=['U1.B25','U2.AA9'],barrels=[id0('1b797b8b'),id0('9bec51ff')],
        sides=[3,2,3],width_um=76.2,bridges=[id0('26b80793'),id0('470707a9')])
saved[cka]=dict(pads=['U1.C12','U2.J4'],barrels=[id0('6dd809ab'),id0('aab5640e')],sides=[5,2,3,2],
        width_um=76.2,bridges=[id0(k) for k in ('201d9376','5f3bf7fa','d3e9d497')])
saved[d7]=dict(pads=['U1.C6','U2.B4'],barrels=[id0('468f9b90'),id0('1a0b7632')],sides=[2,3,2],
        width_um=76.2,bridges=[id0('cee409ce'),id0('c3ed9ea3')])
saved[cs]=retained(['U1.B11','U2.H4'],['3a2063fc','ce59aa49'],76.2)
saved[d2]=dict(pads=['U1.A8','U2.E2'],barrels=[id0('84443181'),id0('6c246d2e')],sides=[3,0,5],
        width_um=76.2,bridges=[id0('4c919376'),id0('9047a49f')])
saved[d6]=dict(pads=['U1.A6','U2.C4'],barrels=[id0('a565e466'),id0('bb915513')],sides=[3,2,5],
        width_um=76.2,bridges=[id0('e5ca278b'),id0('9b111c19')])
saved[d8]=dict(pads=['U1.C2','U2.B11'],barrels=[id0('1daba8df'),id0('237a2388')],sides=[2,5],
        width_um=76.2,bridges=[id0('54f2e6b1')])
signals={'GND',dq,d2,d6,d8,sig,cs,cke,'EXP_GPIO1','EXP_GPIO2','EMMC_RESET_N','EMMC_3V3','EMMC_IO_1V8','+1V8_SYS'}
steps=read(W/'actions.json')
assert not m['returns']['worse']
assert not m['components'] and not m['contacts'] and not m['courtyards']
moved={id0(row[1]):row[3] for row in steps if row[0]=='move'}
new_signal=set(r['routes'][dq]['bridges'])
stitches=set(r['stitches'])
new_vias=stitches|new_signal
assert not new_signal and set(m['vias'])==set(moved)|new_vias
assert set(moved)=={id0(k) for k in ('0830b420','281d4f37','369afd5e','4c919376','693eb4c1',
                                      '826f86d8','83b571a0','a9a2845b','c4a4510d','e5ca278b','fcd49475')}
outer_only={id0(s[1]) for s in steps if s[0]=='external'}
functional={id0(s[1]) for s in steps if s[0]=='functional'}
assert outer_only=={id0('a9a2845b')} and not functional
assert not any(row[0]=='remove' for row in steps)
assert all(x['outside_local_antipads_um2']==0 for x in m['coverage'].values())
assert m['coverage'].keys()==m['tracks'].keys()|m['contacts'].keys()
selector_source=ROOT/'selector-source'/NAME
selector_source.parent.mkdir(exist_ok=True)
for nm in ('fp-lib-table','phy-joint.kicad_dru','phy-joint.kicad_pro'):
    shutil.copyfile(p.parent/nm,selector_source.parent/nm)
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,p,selector_source)
assert sha(selector_source)==read(p.parent/'selector.json')['sha256']
origin_usb=load(selector_source)
g0,c0=ground(origin_usb)


assert ga==g0 and gb==gu
assert gb.keys()-ga.keys()==stitches and {i for i in ga if ga[i]!=gb[i]}==set(moved)&ga.keys()
assert ca.keys()|new_signal==cb.keys() and c0.keys()|new_signal==cu.keys()
improved={k:dict(before=ca[k],after=cb[k]) for k in ca if ca[k]!=cb[k]}
assert set(improved)|new_signal==m['returns']['changed'].keys()
for init,last in ((ca,cb),(c0,cu)):
    assert all(last[i]==init[i] for i in init if i not in improved)
    assert all(last[i][0]<init[i][0] and last[i][1] in gb for i in improved)
    assert all(i not in init and last[i][0]<2 and last[i][1] in gb for i in new_signal)
assert all(cb[i]==cu[i]for i in set(improved)|new_signal)
selector_changes={i:now[i].GetNetname() for i in cb if cb[i]!=cu.get(i)}
assert selector_changes=={i:prev[i].GetNetname()for i in ca if ca[i]!=c0.get(i)}
added=now.keys()-prev.keys()
adjust={uid(pick(prev,row[1]))for row in steps if row[0]=='ends'}
assert {prev[i].GetNetname() for i in adjust}==signals-{dq}
assert set(m['edits'])==added|adjust|set(m['vias'])
assert prev.keys()<now.keys()
assert added>new_vias and all(via(now[i])==(i in new_vias) and now[i].GetNetname() in signals for i in added)
assert {v['net'] for x in m['edits'].values() for v in x.values() if v}==signals
# Check original absolute and stage budgets even when tighter than the bank.
for n in ('EMMC_3V3','EMMC_IO_1V8','+1V8_SYS','EMMC_RESET_N','EXP_GPIO1','EXP_GPIO2','GND',sig,d2,d8,cs):
    assert length(now,n)<length(prev,n),(n,length(now,n)-length(prev,n))
ceilings={sig:29,'LPDDR4_DQ15_B':31.5,d7:35,dq:37,cke:25.77,d2:34.88,d6:24.5,d8:27.300441+.57,clock:1.9}
for n,lim in ceilings.items():assert length(now,n)<lim,(n,length(now,n),lim)
narrow={dq,cs,cke,d2,d6,d8,sig,'EXP_GPIO1','EXP_GPIO2'}
for n in signals-narrow:assert widths(now,n)==widths(prev,n),n
for n in narrow:
    assert all(abs((b1-a1)-(length(now,n)-length(prev,n)))<.000002 for a1,b1 in zip(widths(prev,n),widths(now,n))),n
ta,tb,tu,t0=map(data,(a,b,alt,origin_usb))
assert all(tb[i]==v for i,v in ta.items() if i not in adjust) and all(tu[i]==v for i,v in t0.items() if i not in adjust)
assert all(tb[i]==tu[i] for i in (added-new_vias)|adjust)
assert all(ta[i][0]==tb[i][0] and ta[i][3:]==tb[i][3:] for i in adjust)
assert not any(t.GetNetname() in ['LPDDR4_CLKP_A','LPDDR4_CLKN_A','SOC_EMMC_CLK','EMMC_CLK','LPDDR4_A1_A','LPDDR4_A0_A','LPDDR4_CS0_A'] and uid(t) in adjust for t in now.values())
def delta_vias(before,after):
    x,y=via_shape(before),via_shape(after)
    assert x.keys()|new_vias==y.keys() and not x.keys()&new_vias
    assert {i for i in x if x[i]!=y[i]}==set(moved)
    for i,coords in moved.items():
        assert x[i][0]==y[i][0] and x[i][2:]==y[i][2:]
        assert y[i][1]==tuple(round(v*1000)for v in coords)
    return {i:(x.get(i),y[i]) for i in m['vias']}
assert delta_vias(a,b)==delta_vias(origin_usb,alt)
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
bridges={}
warn={z['uuid'] for d in [p.parent,q.parent]for v in read(d/'drc.json')['violations']for z in v['items']}
assert not set(m['vias'])&warn
for i in sorted(m['vias']):
    current=via_witness(b,now,i)
    prior=None
    with_selector=[]
    if i in new_vias:
        assert now[i].GetWidth(pcb.F_Cu)==450000 and now[i].GetDrillValue()==200000
        assert now[i].GetViaType()==pcb.VIATYPE_THROUGH
        if i in new_signal:
            assert current['net']==dq and current['contacts']==current['flashes']==['In2.Cu','In3.Cu']
            assert len(current['direct'])==2 and current['mode']==2
            assert set(current['pads'])=={uid(pad(b,x))for x in r['routes'][dq]['pads']}
        else:
            assert current['net']=='GND' and current['contacts']==current['flashes']==['In1.Cu','In4.Cu']
            assert not current['direct'] and current['mode']==2 and i in gb
    else:
        prior=via_witness(a,prev,i)
        assert current['net']==prior['net'] and prior['pads']==current['pads'],i
        assert set(prior['contacts'])<=set(current['contacts'])
        assert set(prior['direct'].values())==set(current['direct'].values())
        # Preserve every direct attachment, including taps away from a vertex.
        owners={u:v for v,block in r['extensions'].items() for u in block}
        assert {owners.get(k,k):l for k,l in current['direct'].items()}==prior['direct'],i
        added_rings=set(current['rings'])-set(prior['rings'])
        assert set(prior['rings'])<=set(current['rings'])
        if added_rings:
            assert added_rings|{i}=={id0('090d6f11'),id0('2fd7295f')}
            assert all(min(current['rings'][k]['shared_um'].values())>20 for k in added_rings)
        else:assert prior['contacts']==current['contacts']
        assert ca.get(i) is None or cb[i][0]<=ca[i][0]
        if i in outer_only|functional:
            assert prior['mode']==0 and len(prior['flashes'])==6
            assert current['mode']==(3 if i in outer_only else 2)
            assert set(current['flashes'])==set(current['contacts'])|({'F.Cu','B.Cu'} if i in outer_only else set())
        else:
            assert prior['mode']==current['mode'] and prior['flashes']==current['flashes']
    for baseline,br,tab in [(prior,origin_usb,idx(origin_usb)),(current,alt,usb)]:
        if baseline is None:continue
        row=via_witness(br,tab,i)
        if baseline['net']=='GND':
            terminal=uid(pad(br,'R1105.1'))
            assert terminal=='988dd1c8-6b29-40c2-8a6a-579943f9e321' and terminal not in baseline['pads']
            assert row==dict(baseline,pads=sorted(baseline['pads']+[terminal]))
            with_selector.append(terminal)
        else:assert row==baseline
    assert all(v%1000==0 for v in tuple(now[i].GetPosition()))
    bridges[i]=dict(before=prior,after=current,selector_additional_ground=sorted(set(with_selector)),nearest_before=ca.get(i),nearest_after=cb.get(i))
for table,base in [(now,prev),(usb,idx(origin_usb))]:
    assert all(flashes(t)==flashes(table[i]) and t.Padstack().UnconnectedLayerMode()==table[i].Padstack().UnconnectedLayerMode()
               for i,t in base.items() if via(t) and i not in outer_only|functional)
# Direct F.Cu link from A12 to both common ground returns.
earlier=id0('3870d838')
tap=id0('693eb4c1')
tip=id0('3a3b9432')
extra,=r['extensions'][earlier]
earth_tap=[]
for br,tab in [(a,prev),(origin_usb,idx(origin_usb)),(b,now),(alt,usb)]:
    path=[tab[k] for k in ([earlier,extra] if extra in tab else [earlier])]
    assert all(t.GetWidth()==200000 and t.GetNetname()=='GND' and t.GetLayer()==pcb.F_Cu for t in path)
    assert pad(br,'U1.A12').HitTest(path[0].GetStart())
    assert path[-1].GetEnd()==tab[tip].GetPosition()
    assert all(t.GetEnd()==u.GetStart() for t,u in zip(path,path[1:]))
    v=tab[tap]
    reach=min(film.point_segment(xy(v.GetPosition()),xy(t.GetStart()),xy(t.GetEnd())) for t in path)
    assert reach<=.30000001
    row=dict(distance_mm=reach,overlap_um=round(325-1000*reach,6),path=[uid(t) for t in path])
    for key in [tap,tip]:
        assert key in ga and key in gb
        ct=br.GetConnectivity()
        assert {uid(o) for o in ct.GetConnectedTracks(tab[key])}&set(row['path'])
        assert {uid(pad(br,x)) for x in ('U1.A12','U4.69')}<={uid(o) for o in ct.GetConnectedItems(tab[key])}
        assert all(ct.IsConnectedOnLayer(tab[key],l) for l in (pcb.F_Cu,pcb.In1_Cu,pcb.In4_Cu))
    earth_tap.append(row)
assert earth_tap[0]==earth_tap[1] and earth_tap[2]==earth_tap[3]
assert earth_tap[2]['overlap_um']>earth_tap[0]['overlap_um']
def holes(keys,table):
    def hole(i):
        x,y=(round(v,3) for v in xy(table[i].GetPosition()))
        return ((x,-y),(x,-y),table[i].GetDrillValue()/2e6,'PTH')
    return Counter(map(hole,keys))
old_holes,new_holes=export_drills(p),export_drills(q)
assert old_holes-new_holes==holes(moved,prev)
assert new_holes-old_holes==holes(set(moved)|new_vias,now)
print('via and drill OK',len(bridges),len(improved),flush=True)
def d0_chain(tab):
    strokes=[pick(tab,k)for k in ('67f7980f','89dab87c','ffcf738a')]
    assert all(ta[uid(t)]==tb[uid(t)]==tu[uid(t)] for t in strokes)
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
    assert cb[uid(pick(now,k))][0]<v and cu[uid(pick(now,k))][0]<v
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

def expand(keys,rev=False):
    return [j for i in keys for j in (r['extensions'].get(i,[])[::-1]+[i] if rev else [i]+r['extensions'].get(i,[]))]

first,=spec['barrels']
middle,=spec['bridges']
pin0,pin1=spec['pads']
def link(table):
    path=chain(table,sig,pcb.In2_Cu,first,middle,76200)
    here=tuple(table[middle].GetPosition())
    for i in front(table,sig,middle,pin1):
        t=table[i]
        end=tuple(t.GetEnd())
        assert tuple(t.GetStart())==here and end!=here and t.GetWidth()==76200
        path.append(dict(uuid=i,net=sig,layer='F.Cu',width_um=76.2,start_nm=here,end_nm=end,length_um=math.dist(here,end)/1000))
        here=end
    assert here==tuple(pad(b,pin1).GetPosition())
    return path
path=link(now)
assert path==link(usb) and link(prev)==link(idx(origin_usb))
assert [o['uuid'] for o in path]==[o['uuid'] for o in link(prev)]
keys={v['uuid'] for v in path}
assert keys&adjust=={i for i in adjust if prev[i].GetNetname()==sig}
legs=front(now,sig,first,pin0)
assert legs==front(usb,sig,first,pin0)==front(prev,sig,first,pin0)==[id0('6c13d67b')]
assert set(legs)|keys=={i for i,t in ta.items()if t[0]==sig}
assert set(legs)|keys=={i for i,t in tb.items()if t[0]==sig}
retained_path[sig]=path
bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(path,path[1:]) if x['layer']==y['layer']]
assert max(bends)<45,(sig,max(bends))
launch=math.fsum(now[i].GetLength()/1e6 for i in legs)
assert abs(length(now,sig)*1000-total(path)-launch*1000)<.1
paths[sig]=dict(length_um=total(path),front_included_mm=length(now,sig),front_mm=launch,segments=len(path),
                maximum_turn_deg=max(bends),min_leg_um=min(x['length_um']for x in path))
controls[sig]=[]
assert cb[first][0]<=ca[first][0]
for pin,i in zip((pin0,pin1),(first,middle)):
    assert cb[i]==cu[i]
    for br,tab in ((b,now),(alt,usb)):
        conn=br.GetConnectivity()
        assert uid(pad(br,'U4.69')) in {uid(x) for x in conn.GetConnectedItems(tab[cb[i][1]])}
        assert {l for l in layers if conn.IsConnectedOnLayer(tab[i],l)}=={pcb.F_Cu,pcb.In2_Cu}
        assert {uid(o) for o in conn.GetConnectedItems(tab[i]) if isinstance(o,pcb.PAD)}=={uid(pad(br,label)) for label in spec['pads']}
    controls[sig].append(dict(uuid=i,position_mm=xy(now[i].GetPosition()),ground_mm=cb[i][0],ground=cb[i][1],
                 previous=flashes(prev[i])if i in prev else [],after=flashes(now[i]),pin=pin,front_segments=front(now,sig,i,pin)))
route=r['routes'][dq]
assert route['pads']==['U2.C3','U1.B7'] and route['barrels']==[id0('3e227285'),id0('16e15de3')]
assert route['sides']==[3] and route['width_um']==76.2
assert set(route['barrels'])==r['resolutions'].keys() and set(route['bridges'])==new_signal
path=walk(now,dq,route,route['bridges'])
assert path==walk(usb,dq,route,route['bridges'])
assert [[row['uuid']] for row in path]==r['cuts']
assert len(path)==58 and len({row['uuid'] for row in path})==len(path)
controls[dq]=[]
launch_ids=[]
for pin,i in zip(route['pads'],route['barrels']):
    assert i in ca and cb[i]==cu[i] and cb[i][0]<=ca[i][0]
    assert i in warn and i not in m['vias']
    legs=front(now,dq,i,pin)
    assert legs==front(usb,dq,i,pin)==front(prev,dq,i,pin) and len(legs)==1
    assert now[legs[0]].GetWidth()==(100000 if pin=='U2.C3' else 76200)
    launch_ids+=legs
    for br,tab in ((b,now),(alt,usb)):
        conn=br.GetConnectivity()
        assert uid(pad(br,'U4.69')) in {uid(x) for x in conn.GetConnectedItems(tab[cb[i][1]])}
        assert {l for l in layers if conn.IsConnectedOnLayer(tab[i],l)}=={pcb.F_Cu,pcb.In3_Cu}
        assert {uid(o) for o in conn.GetConnectedItems(tab[i]) if isinstance(o,pcb.PAD)}=={uid(pad(br,label)) for label in route['pads']}
    controls[dq].append(dict(uuid=i,position_mm=xy(now[i].GetPosition()),ground_mm=cb[i][0],ground=cb[i][1],
                 previous=flashes(prev[i]),after=flashes(now[i]),pin=pin,front_segments=legs))
all_paths.extend(dict(row,interrupted='parent')for row in path)
assert set(launch_ids)=={i for i,t in ta.items()if t[0]==dq}
assert set(launch_ids)|{row['uuid']for row in path}=={i for i,t in tb.items()if t[0]==dq}
bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(path,path[1:]) if x['layer']==y['layer']]
assert max(bends)<45
launch=math.fsum(now[i].GetLength()/1e6 for i in launch_ids)
assert abs(length(now,dq)*1000-total(path)-launch*1000)<.1
paths[dq]=dict(length_um=total(path),front_included_mm=length(now,dq),front_mm=launch,segments=len(path),
               maximum_turn_deg=max(bends),min_leg_um=min(x['length_um']for x in path))
for n,section in saved.items():
    bridges_on_path=section['bridges']
    path=walk(now,n,section,bridges_on_path)
    assert path==walk(usb,n,section,bridges_on_path)
    keys={v['uuid']for v in path}
    original=walk(prev,n,section,bridges_on_path)
    assert expand([row['uuid']for row in original])==[row['uuid']for row in path],n
    assert original==walk(idx(origin_usb),n,section,bridges_on_path)
    bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(path,path[1:]) if x['layer']==y['layer']]
    assert max([0]+bends)<45,(n,max(bends))
    controls[n]=[]
    front_ids=set()
    for pin,i,side in zip(reversed(section['pads']),section['barrels'],[section['sides'][0],section['sides'][-1]]):
        t=now[i]
        assert i in cu and cu[i]==cb[i] and cb[i][0]<=ca[i][0]
        assert t.GetNetname()==n and t.FlashLayer(layers[side]) and t.FlashLayer(pcb.F_Cu)
        legs=front(now,n,i,pin)
        assert legs==front(usb,n,i,pin)==expand(front(prev,n,i,pin),True)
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
    assert front_ids=={i for i,t in tb.items() if t[0]==n and t[3]==pcb.F_Cu and i not in keys}
    assert front_ids|keys=={i for i,t in tb.items()if t[0]==n}
    launch=math.fsum(now[i].GetLength()/1e6 for i in front_ids)
    assert abs(length(now,n)*1000-total(path)-launch*1000)<.1
    paths[n]=dict(length_um=total(path),front_included_mm=length(now,n),front_mm=launch,segments=len(path),
                  maximum_turn_deg=max([0]+bends),min_leg_um=min(x['length_um']for x in path))
    retained_path[n]=path
    assert keys&adjust=={i for i in adjust if prev[i].GetNetname()==n and i not in front_ids}
def stroke(t):
    x,y=tuple(t.GetStart()),tuple(t.GetEnd())
    return dict(uuid=uid(t),net=t.GetNetname(),layer=b.GetLayerName(t.GetLayer()),width_um=t.GetWidth()/1000,
                start_nm=x,end_nm=y,length_um=math.dist(x,y)/1000)
def shape(legs):
    assert all(x['end_nm']==y['start_nm'] for x,y in zip(legs,legs[1:]))
    bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(legs,legs[1:])]
    return dict(length_mm=total(legs)/1000,maximum_turn_deg=max([0]+bends),legs=legs)
def contacts(br,o):
    return {uid(x) for x in br.GetConnectivity().GetConnectedItems(o) if isinstance(x,pcb.PAD)}
def clock_shape(tab,br):
    c=id0('45cc55a9')
    v=tab[c]
    assert v.GetNetname()==clock and xy(v.GetPosition())==(43.2,14.95)
    assert {ll for ll in layers if br.GetConnectivity().IsConnectedOnLayer(v,ll)}=={pcb.F_Cu}
    assert contacts(br,v)=={uid(pad(br,'U1.B15'))}
    legs=front(tab,clock,c,'U1.B15')[::-1]
    assert not set(legs)&adjust and len(legs)==19
    assert {i for i,t in tab.items() if not via(t) and t.GetNetname()==clock}==set(legs)|{id0('db94947a')}
    p=shape([stroke(tab[i])for i in legs])
    assert p['legs'][0]['start_nm']==tuple(pad(br,'U1.B15').GetPosition())
    assert p['legs'][-1]['end_nm']==tuple(v.GetPosition()) and all(z['width_um']==76.2 for z in p['legs'])
    assert {id0('55ea583d'),c}<=warn
    return p
clock_access=[clock_shape(prev,a),clock_shape(now,b)]
assert clock_access==[clock_shape(idx(origin_usb),origin_usb),clock_shape(usb,alt)]
assert [z['uuid'] for z in clock_access[0]['legs']]==[z['uuid']for z in clock_access[1]['legs']]
assert clock_access[1]['length_mm']<1.38 and clock_access[1]['maximum_turn_deg']<45
def return_branch(tab,br):
    group=[tab[id0(i)] for i in ('e726412e','91397992','e98c6b9b','f14ad676')]
    assert all(t.GetWidth()==400000 and t.GetNetname()=='GND' and t.GetLayer()==pcb.B_Cu for t in group)
    v0,v1=[id0(k) for k in ('b8deed8c','11cab8e5')]
    assert v0 in ga and v1 in ga
    assert group[0].GetStart()==tab[v0].GetPosition() and group[-1].GetEnd()==tab[v1].GetPosition()
    for pos,name in ((group[0].GetEnd(),'C1618.2'),(group[2].GetEnd(),'C1609.2')):
        assert pad(br,name).HitTest(pos)
    lands={uid(pad(br,x)) for x in ('C1618.2','C1609.2','U4.69')}
    assert all(lands<=contacts(br,x) for x in [*group,tab[v0],tab[v1]])
    return shape([stroke(t)for t in group])
pair_measure=[return_branch(prev,a),return_branch(now,b)]
assert pair_measure==[return_branch(idx(origin_usb),origin_usb),return_branch(usb,alt)]
assert pair_measure[0]==pair_measure[1] and clock_access[0]==clock_access[1]
k=id0('c8aaf416')
leg=now[k]
assert leg.GetWidth()==200000 and leg.GetNetname()=='GND' and leg.GetLayer()==pcb.F_Cu and k not in adjust
assert leg.GetLength()==472000
contact={}
for br,tab in ((b,now),(alt,usb)):
    link_pads={pin:uid(pad(br,pin)) for pin in ('U1.C13','U1.C14','U1.C15','U1.B14','U4.69')}
    assert set(link_pads.values())<=contacts(br,tab[k])
    assert all(pad(br,pin).HitTest(x) for pin,x in [('U1.C14',tab[k].GetStart()),('U1.C15',tab[k].GetEnd())])
    before=origin_usb if br is alt else a
    assert contacts(br,tab[k])==contacts(before,pad(before,'U1.C14'))
    contact['selector' if br is alt else 'native']=dict(link_pads=link_pads,count=len(contacts(br,tab[k])))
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

assert set(retained_path)==set(saved)|{sig}
data_path=chain(now,'EMMC_D0',pcb.In3_Cu,'d7baf347','d68483ba',200000)
assert data_path==chain(usb,'EMMC_D0',pcb.In3_Cu,'d7baf347','d68483ba',200000)
assert [v['uuid'] for v in data_path]==[v['uuid']for v in chain(prev,'EMMC_D0',pcb.In3_Cu,'d7baf347','d68483ba',200000)]
data_bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(data_path,data_path[1:])]
print('data path',max(data_bends),len(data_path),flush=True)
assert max(data_bends)<=45
# Recompute the same NPU bridge independently on both physical layouts.
def npu(tab,br,section_file):
    rows=[row for row in read(section_file)['sections'] if row['label'].startswith('NPU through ')]
    assert len(rows)==6 and sum(len(row['only'])for row in rows)==35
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
np0=npu(prev,a,p.parent/'sections.json')
np1=npu(now,b,q.parent/'sections.json')
assert np0==npu(idx(origin_usb),origin_usb,p.parent/'sections.json') and np1==npu(usb,alt,q.parent/'sections.json')
assert np0['barrels']==np1['barrels'] and [x['order'] for x in np0['spans']]==[x['order']for x in np1['spans']]
def tapped(tab,br):
    c=pick(tab,'487d86a6')
    assert c.GetDrillValue()==300000 and c.GetWidth(pcb.F_Cu)==600000
    top=[pick(tab,k) for k in ('47ba8720','ab43fc55','3c3e9f42','1353e987')]
    rear=pick(tab,'41af15b8')
    assert all(t.GetLayer()==pcb.In2_Cu for t in top)
    assert all(t.GetWidth()==500000 and t.GetNetname()=='VDD_NPU' for t in top+[rear])
    assert top[-1].GetEnd()==c.GetPosition()==rear.GetEnd()
    land=pad(br,'C1623.1')
    assert rear.GetLayer()==pcb.B_Cu and land.HitTest(rear.GetStart(),rear.GetWidth()//2)
    assert uid(land) in contacts(br,rear)
    overlap=pcb.SHAPE_POLY_SET()
    ring=pcb.SHAPE_POLY_SET()
    land.TransformShapeToPolygon(overlap,pcb.B_Cu,0,25,pcb.ERROR_INSIDE)
    rear.TransformShapeToPolygon(ring,pcb.B_Cu,0,25,pcb.ERROR_INSIDE)
    overlap.BooleanIntersection(ring)
    assert overlap.OutlineCount()==1 and overlap.Area()>0
    # The end cap of this stroke lands on the rounded pad corner.
    # Check that a disk at the common endpoint fits inside the conductor.
    h=pcb.SHAPE_POLY_SET()
    h.BooleanAdd(ring)
    h.Deflate(249000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
    assert h.Contains(rear.GetStart())
    assert {uid(pad(br,k))for k in ('C1623.1','U1.1G3','L404.2')}<=contacts(br,c)
    assert {ll for ll in layers if br.GetConnectivity().IsConnectedOnLayer(c,ll)}=={pcb.In2_Cu,pcb.B_Cu}
    body=shape([stroke(x) for x in top])
    assert body['maximum_turn_deg']<=45 and top[0].GetStart()==pick(prev,'47ba8720').GetStart()
    assert rear.GetStart()==pick(prev,'41af15b8').GetStart()
    outer=rear.GetLength()/1e6
    inner=body['length_mm']
    estimates=[]
    for temp,factor,plating in [(20,1,20),(85,1,20),(85,.8,15)]:
        sheet=17.24*(outer/35+inner/15.2)/(.50*factor)
        barrel=17.24*1600/(math.pi*plating*(300+plating))
        estimates.append(dict(temp_C=temp,width_factor=factor,plating_um=plating,tap_mohm=(sheet+barrel)*(1+.00393*(temp-20))))
    return dict(overlap_um2=overlap.Area()/1e6,order=body,via=uid(c),drill_mm=.30,outer_mm=outer,inner_mm=inner,length_mm=outer+inner,estimates=estimates)
tap0,tap1=tapped(prev,a),tapped(now,b)
assert tap0==tapped(idx(origin_usb),origin_usb) and tap1==tapped(usb,alt)
assert tap1['overlap_um2']>=tap0['overlap_um2']-2*math.pi*250*.025
assert np0==np1 and tap1==tap0
assert all(y['tap_mohm']==x['tap_mohm']for x,y in zip(tap0['estimates'],tap1['estimates']))
assert abs((tap1['length_mm']-tap0['length_mm'])-(length(now,'VDD_NPU')-length(prev,'VDD_NPU')))<.00001
branches={}
for net in ('EMMC_3V3','EMMC_IO_1V8','+1V8_SYS','GND'):
    def dims(tab):
        lengths=defaultdict(list)
        for k,t in tab.items():
            if k in added|adjust and not via(t) and t.GetNetname()==net:
                lengths[b.GetLayerName(t.GetLayer()),t.GetWidth()/1000].append(t.GetLength()/1e6)
        body=[dict(layer=l,width_um=w,length_mm=math.fsum(values),squares=1000*math.fsum(values)/w)
              for (l,w),values in sorted(lengths.items())]
        return dict(body=body,trace_sum_mohm_20C=math.fsum(x['squares']*17.24/(35 if x['layer'] in ('F.Cu','B.Cu') else 15.2) for x in body))
    x,y=dims(prev),dims(now)
    assert x==dims(idx(origin_usb)) and y==dims(usb)
    assert y['trace_sum_mohm_20C']<x['trace_sum_mohm_20C']
    branches[net]=dict(before=x,after=y)
assert all(v['bridge_mohm']-u['bridge_mohm']<.02 for u,v in zip(np0['estimates'],np1['estimates']))
# Distinguish the D0 pull-up from the data run on the other side of d7baf347.
def d0_pull(tab):
    body=chain(tab,'EMMC_D0',pcb.In2_Cu,'d7baf347','8574f52a',200000)
    last=pick(tab,'c5e62fcb')
    assert last.GetStart()==pick(tab,'8574f52a').GetPosition()
    assert last.GetEnd()==pad(b,'R8001.2').GetPosition()
    bends=[abs((turn(x)-turn(y)+180)%360-180) for x,y in zip(body,body[1:])]
    pull=(total(body)+last.GetLength()/1000)/1000
    return dict(path=body,pull_mm=pull,maximum_turn_deg=max(bends),data_mm=length(tab,'EMMC_D0')-pull)
dp0=d0_pull(prev);dp1=d0_pull(now)
assert dp1==d0_pull(usb) and dp0==d0_pull(idx(origin_usb))
assert dp1['maximum_turn_deg']<45
assert expand([x['uuid'] for x in dp0['path']])==[x['uuid'] for x in dp1['path']]

# Measure the delta in both layouts, including every projected pad, drawing
# and line. If a rounded Boolean intersection reports a sliver on an unchanged
# object, compare the two independently clipped shadows for set equality.
def disk(obj,l):
    ring=pcb.SHAPE_LINE_CHAIN()
    rad=max(obj.GetDrillValue()/2e6+.2505,obj.GetWidth(l)/2e6+.2005 if obj.FlashLayer(l) else 0)
    radius=rad/math.cos(math.pi/24)+.00001
    x,y=xy(obj.GetPosition())
    for j in range(24):
        phi=(j+.5)*math.pi/12
        ring.Append(vec((x+radius*math.cos(phi),y+radius*math.sin(phi))))
    ring.SetClosed(True)
    window=pcb.SHAPE_POLY_SET()
    window.AddOutline(ring)
    return window
def dif(x,y):
    piece=pcb.SHAPE_POLY_SET(x)
    piece.BooleanSubtract(y)
    return piece
def same_shape(x,y):
    return not dif(x,y).Area() and not dif(y,x).Area()
def along(br,poly,sides):
    if not poly.OutlineCount():return
    box=poly.BBox()
    for obj in [*br.GetTracks(),*br.GetPads(),*br.GetDrawings()]:
        if via(obj) or not obj.GetBoundingBox().Intersects(box):continue
        for side in sides:
            if not obj.IsOnLayer(side):continue
            sh=shadow(obj,side)
            sh.BooleanIntersection(poly)
            if sh.Area():yield obj,side,sh.Area()/1e6
outside_losses={}
for layer,sides in [(pcb.In1_Cu,(pcb.F_Cu,pcb.In2_Cu)),(pcb.In4_Cu,(pcb.B_Cu,pcb.In3_Cu))]:
    layer_name=b.GetLayerName(layer)
    m0=m['planes'][layer_name]
    for base,dest,backup,current in ((a,b,prev,now),(origin_usb,alt,idx(origin_usb),usb)):
        src,final=reference(base,layer),reference(dest,layer)
        assert src.OutlineCount()==final.OutlineCount()==1
        loss=dif(src,final)
        gain=dif(final,src)
        assert abs(loss.Area()/1e12-m0['loss_mm2'])<1e-6
        assert abs(gain.Area()/1e12-m0['gain_mm2'])<1e-6
        # Bound the net area lost to the shifted signal and supply barrels.
        assert (loss.Area()-gain.Area())/1e12<.11
        web=pcb.SHAPE_POLY_SET(loss)
        for k in sorted(set(moved)|new_vias):
            if current[k].GetNetname()!='GND':web.BooleanSubtract(disk(current[k],layer))
        touched={}
        old_pads={uid(x):x for x in base.GetPads()}
        for obj,l,area in along(dest,loss,sides):
            k=uid(obj)
            n=obj.GetNetname()
            prior=shadow(backup.get(k,old_pads.get(k)),l) if k in backup or k in old_pads else None
            before=dif(prior,src) if prior else None
            after=dif(shadow(obj,l),final)
            row=dict(net=n,intersection_um2=area,now_without_reference_um2=after.Area()/1e6)
            if k not in adjust|added|m['contacts'].keys():
                assert prior and same_shape(prior,shadow(obj,l))
                row.update(previous_um2=before.Area()/1e6,newly_uncovered_um2=dif(after,before).Area()/1e6,
                           recovered_um2=dif(before,after).Area()/1e6)
                assert k==id0('1e1d0855') and n=='+3V3_SYS' and l==pcb.In2_Cu
                pin=id0('e370d732')
                assert pin not in m['edits'] and current[pin].GetNetname()==n
                assert not dif(before,disk(backup[pin],layer)).Area(),k
                assert not dif(after,disk(current[pin],layer)).Area(),k
                assert not row['newly_uncovered_um2'] and not row['recovered_um2']
                assert area<.011
                row.update(aperture=pin,nonlocal_loss_um2=0)
            else:
                assert not m['coverage'][k]['outside_local_antipads_um2']
                left=pcb.SHAPE_POLY_SET(after)
                for hole in current.values():
                    if not left.Area():break
                    if via(hole) and hole.GetNetname()==n:
                        left.BooleanSubtract(disk(hole,layer))
                assert not left.Area(),(k,left.Area())
            touched[k]=row
        assert touched.keys()==m0['hits'].keys()
        keep={k:v for k,v in touched.items() if k not in adjust|added|m['contacts'].keys()}
        fixed={}
        # No web crosses any changed trace. The sole unmodified intersection
        # must have identical clipped masks in the two boards, verified above.
        assert not {uid(obj) for obj,l,area in along(dest,web,sides)}-set(keep)
        key=layer_name+('_native' if dest is b else '_selector')
        outside_losses[key]=dict(net_gain_um2=(gain.Area()-loss.Area())/1e6,loss_um2=loss.Area()/1e6,
                 web_um2=web.Area()/1e6,intersections=touched,fixed_apertures=fixed)
        print('plane',key,web.Area()/1e6,len(touched),flush=True)
save(q.parent/'budget.json',budget)
report=dict(sha256=sha(q),A12=earth_tap[::2],length_spare_um={n:round((v-length(now,n))*1000,6) for n,v in ceilings.items()},parent=sha(p),clock_access=clock_access,return_pair=pair_measure,bridge=contact,ordered_path=all_paths,via_evidence=controls,dimensions=paths,
    loss_outside_aperture_um2=outside_losses,d0_before=old_d0,d0_after=new_d0,
    bridges=bridges,retained_path=retained_path,ground_contact=earth,unchanged_drills=sum((old_holes&new_holes).values()),moved_pth=len(moved),added_pth=len(new_vias),data_path=data_path,d0_pull_before=dp0,d0_pull_after=dp1,npu_before=np0,npu_after=np1,tap_before=tap0,tap_after=tap1,branches=branches,
    unchanged_signal_returns=len(ca)-len(improved),improved_returns=improved,common_ground=len(gb),
    rail_before=rail0,rail_after=rail1,selector_identical=True,selector_specific_return_ids=selector_changes,selector_parent_sha256=sha(selector_source),
    unchanged_limits=len(old['return_distance_limits_mm']))
save(q.parent/'percorso.json',report)
print('CPU-DDR',paths)
