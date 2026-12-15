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
    while here!=goal:
        t,=[x for x in left.values() if here in (tuple(x.GetStart()),tuple(x.GetEnd()))]
        end=tuple(t.GetEnd()) if tuple(t.GetStart())==here else tuple(t.GetStart())
        assert end!=here and t.GetWidth()==width
        path.append(dict(uuid=uid(t),net=net,layer=b.GetLayerName(layer),width_um=width/1000,start_nm=here,end_nm=end,
                         length_um=math.dist(here,end)/1000))
        del left[uid(t)]
        here=end
    assert here==goal and path and (not left or net=='LPDDR4_DQ15_B' and layer==pcb.In3_Cu)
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
assert set(r['routes'])=={sig} and not r['retained'] and len(r['stitches'])==2
spec=r['routes'][sig]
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
prior=read(p.parent/'route.json')['routes']['LPDDR4_DQ15_B']
saved['LPDDR4_DQ15_B']=dict(prior,pads=prior['pads'][::-1])
assert len(spec['barrels'])==len(spec['bridges'])==1 and spec['sides']==[2,0]
signals={sig,'LPDDR4_DQ15_A','LPDDR4_DM1_A','LPDDR4_DQ9_A','LPDDR4_DQ15_B','EMMC_D0','EMMC_IO_1V8',
         'VDD_NPU','GND','+1V8_SYS','EXP_GPIO1','EXP_GPIO2','EXP_GPIO3'}
steps=read(W/'actions.json')
assert not m['returns']['worse'] and not m['components'] and not m['contacts'] and not m['courtyards']
def id0(k):return uid(pick(prev,k))
moved={id0(row[1]):row[3] for row in steps if row[0]=='move'}
new_signal=set(spec['bridges'])
stitches=set(r['stitches'])
new_vias=new_signal|stitches
assert set(moved)=={id0(s) for s in ('2d3b4f85','eed9064d','f7422d4f')}
assert set(m['vias'])==set(moved)|new_vias
outer_only={id0(s[1]) for s in steps if s[0]=='external'}
assert outer_only=={id0('2d3b4f85'),id0('f7422d4f')}
assert not any(row[0] in ('remove','functional') for row in steps)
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
assert gb.keys()-ga.keys()==stitches and all(gb[i]==ga[i] for i in ga)
assert ca.keys()|new_signal==cb.keys() and c0.keys()|new_signal==cu.keys()
improved={k:dict(before=ca[k],after=cb[k]) for k in ca if ca[k]!=cb[k]}
assert set(improved)|new_signal==m['returns']['changed'].keys()
for init,last in ((ca,cb),(c0,cu)):
    assert all(last[i]==init[i] for i in init if i not in improved)
    assert all(last[i][0]<init[i][0] and last[i][1] in gb for i in improved)
    assert all(i not in init and last[i][0]<2 and last[i][1] in stitches for i in new_signal)
assert all(cb[i]==cu[i]for i in set(improved)|new_signal)
selector_changes={i:now[i].GetNetname() for i in cb if cb[i]!=cu.get(i)}
assert selector_changes=={i:prev[i].GetNetname()for i in ca if ca[i]!=c0.get(i)}
added=now.keys()-prev.keys()
adjust={uid(pick(prev,row[1]))for row in steps if row[0]=='ends'}
assert {prev[i].GetNetname() for i in adjust}==signals-{sig}
assert set(m['edits'])==added|adjust|set(m['vias'])
assert prev.keys()<now.keys()
assert added>new_vias and all(via(now[i])==(i in new_vias) and now[i].GetNetname() in signals for i in added)
assert {v['net'] for x in m['edits'].values() for v in x.values() if v}==signals
for n,growth in [('VDD_NPU',.00947),('EMMC_D0',.086102),('EMMC_IO_1V8',.002),('EXP_GPIO1',.117),
        ('EXP_GPIO2',.040),('EXP_GPIO3',.057),('+1V8_SYS',.053),('GND',.050),
        ('LPDDR4_DQ15_A',0),('LPDDR4_DQ15_B',.069),('LPDDR4_DQ9_A',.081),('LPDDR4_DM1_A',.045)]:
    assert length(now,n)-length(prev,n)<growth,(n,length(now,n)-length(prev,n))
assert length(now,sig)<29.0
for n in ('VDD_NPU','EMMC_D0','EMMC_IO_1V8','+1V8_SYS','GND','EXP_GPIO3'):
    assert widths(now,n)==widths(prev,n),n
for n in ('LPDDR4_DM1_A','LPDDR4_DQ15_A','LPDDR4_DQ15_B','LPDDR4_DQ9_A'):
    assert all(abs((b1-a1)-(length(now,n)-length(prev,n)))<.000002 for a1,b1 in zip(widths(prev,n),widths(now,n)))
ta,tb,tu,t0=map(data,(a,b,alt,origin_usb))
assert all(tb[i]==v for i,v in ta.items() if i not in adjust) and all(tu[i]==v for i,v in t0.items() if i not in adjust)
assert all(tb[i]==tu[i] for i in (added-new_vias)|adjust)
assert all(ta[i][0]==tb[i][0] and ta[i][3:]==tb[i][3:] for i in adjust)
assert not any(t.GetNetname() in ['LPDDR4_CLKP_A','LPDDR4_CLKN_A','SOC_EMMC_CLK','LPDDR4_CKE0_A',rail,'EMMC_CLK'] and uid(t) in adjust for t in now.values())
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
    direct={uid(t):br.GetLayerName(t.GetLayer())for t in conn.GetConnectedTracks(v) if not via(t)}
    assert len(lands)>=2 and len(contact)>=2
    if v.GetNetname()=='GND':
        assert uid(pad(br,'U4.69')) in lands and set(contact)=={'In1.Cu','In4.Cu'}|set(direct.values())
    else:
        assert set(contact)==set(direct.values())
    return dict(pos_mm=xy(v.GetPosition()),net=v.GetNetname(),pads=lands,contacts=contact,flashes=flashes(v),
                direct=direct,mode=int(v.Padstack().UnconnectedLayerMode()))
bridges={}
warn={z['uuid'] for d in [p.parent,q.parent]for v in read(d/'drc.json')['violations']for z in v['items']}
assert not set(m['vias'])&warn
def crosscheck(base,br,table,i):
    row=via_witness(br,table,i)
    if base['net']=='GND':
        terminal=uid(pad(br,'R1105.1'))
        assert terminal=='988dd1c8-6b29-40c2-8a6a-579943f9e321' and terminal not in base['pads']
        assert row==dict(base,pads=sorted(base['pads']+[terminal]))
        return [terminal]
    assert row==base
    return []
for i in sorted(m['vias']):
    current=via_witness(b,now,i)
    with_selector=crosscheck(current,alt,usb,i)
    if i in new_vias:
        prior=None
        assert current['contacts']==current['flashes'] and current['mode']==2
        if i in new_signal:
            assert current['net']==sig and current['contacts']==['F.Cu','In2.Cu']
            assert len(current['direct'])==2
            assert set(current['pads'])=={uid(pad(b,x))for x in spec['pads']}
            assert cb[i][0]<.9
        else:
            assert current['net']=='GND' and i in gb
            if i==r['stitches'][0]:
                assert current['contacts']==['In1.Cu','In4.Cu'] and not current['direct']
            else:
                assert current['contacts']==['In1.Cu','In4.Cu','B.Cu'] and current['direct']=={id0('434f3aaa'):'B.Cu'}
                assert uid(pad(b,'U8001.A6')) in current['pads']
                assert {cb[id0(k)][1] for k in ('2d3b4f85','f7422d4f','66b8b933')}=={i}
        assert now[i].GetWidth(pcb.F_Cu)==450000 and now[i].GetDrillValue()==200000
        assert now[i].GetViaType()==pcb.VIATYPE_THROUGH
    else:
        prior=via_witness(a,prev,i)
        assert not crosscheck(prior,origin_usb,idx(origin_usb),i)
        assert prior['net']==current['net'] and prior['contacts']==current['contacts'] and prior['pads']==current['pads']
        # Recompute *all* touching tracks, including partial overlaps with short
        # legs. The centre of each retained spoke must still meet the drill.
        def ends(tab):
            pt=tuple(tab[i].GetPosition())
            return {k:b.GetLayerName(t.GetLayer()) for k,t in tab.items() if not via(t)
                    and t.GetNetname()==current['net'] and pt in (tuple(t.GetStart()),tuple(t.GetEnd()))}
        endpoint=ends(prev)
        assert endpoint.items()<=prior['direct'].items()
        if i==id0('f7422d4f'):
            new,=r['extensions'][id0('0a4065b7')]
            endpoint[new]=endpoint.pop(id0('0a4065b7'))
        assert endpoint==ends(now) and endpoint.items()<=current['direct'].items()
        assert set(endpoint.values())==set(current['contacts']) and cb[i][0]<ca[i][0],(i,endpoint,current,cb[i],ca[i])
        print('contacts',i[:8],list(k[:8]for k in prior['direct']),list(k[:8]for k in current['direct']),flush=True)
        if i in outer_only:
            assert prior['mode']==0 and len(prior['flashes'])==6
            assert current['mode']==3 and current['flashes']==current['contacts']==['F.Cu','B.Cu']
        else:
            assert prior['mode']==current['mode'] and prior['flashes']==current['flashes']
    assert all(v%1000==0 for v in tuple(now[i].GetPosition()))
    bridges[i]=dict(before=prior,after=current,selector_additional_ground=with_selector,nearest_before=ca.get(i),nearest_after=cb.get(i))
for table,base in [(now,prev),(usb,idx(origin_usb))]:
    assert all(flashes(t)==flashes(table[i]) and t.Padstack().UnconnectedLayerMode()==table[i].Padstack().UnconnectedLayerMode()
               for i,t in base.items() if via(t) and i not in outer_only)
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
assert path==link(usb)
keys={v['uuid'] for v in path}
assert keys=={i for i in added-new_vias if tb[i][0]==sig}=={k for trial in r['cuts']for k in trial}
legs=front(now,sig,first,pin0)
assert legs==front(usb,sig,first,pin0)==front(prev,sig,first,pin0)==[id0('6c13d67b')]
assert set(legs)=={i for i,t in ta.items()if t[0]==sig}
assert set(legs)|keys=={i for i,t in tb.items()if t[0]==sig}
all_paths.extend(dict(x,interrupted='parent')for x in path)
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
    assert front_ids=={i for i,t in tb.items() if t[0]==n and t[3]==pcb.F_Cu}
    assert front_ids|keys=={i for i,t in tb.items()if t[0]==n}
    launch=math.fsum(now[i].GetLength()/1e6 for i in front_ids)
    assert abs(length(now,n)*1000-total(path)-launch*1000)<.1
    paths[n]=dict(length_um=total(path),front_included_mm=length(now,n),front_mm=launch,segments=len(path),
                  maximum_turn_deg=max([0]+bends),min_leg_um=min(x['length_um']for x in path))
    retained_path[n]=path
    assert keys&adjust=={i for i in adjust if prev[i].GetNetname()==n and i not in front_ids}
assert {o['uuid'] for o in all_paths}=={i for i in added-new_vias if tb[i][0]==sig}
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

assert set(retained_path)==set(saved)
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
assert abs((np1['length_mm']-np0['length_mm'])-(length(now,'VDD_NPU')-length(prev,'VDD_NPU')))<.00001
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
        # Bound net area consumed by the new aperture and the moved barrels and check every
        # residual loss polygon, including any disjoint from the new vias.
        assert (loss.Area()-gain.Area())/1e12<.39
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
            if k not in adjust|added:
                assert prior and same_shape(prior,shadow(obj,l))
                row.update(previous_um2=before.Area()/1e6,
                           newly_uncovered_um2=dif(after,before).Area()/1e6,
                           recovered_um2=dif(before,after).Area()/1e6)
                print('unaltered',k[:8],row,flush=True)
                if n=='+1V8_SYS':
                    pin=id0('b2c28fe8')
                    assert k in (uid(pad(dest,'U2.U12')),id0('b61e6480'))
                    assert pin in moved and current[pin].GetNetname()==n
                    assert not dif(before,disk(backup[pin],layer)).Area()
                    assert not dif(after,disk(current[pin],layer)).Area()
                    row.update(aperture=pin,nonlocal_loss_um2=0)
                else:
                    assert n=='USB_TX1_N' and k.startswith('95abe245')
                    assert not dif(after,before).Area()
                    pin=id0('93c6bc30')
                    assert pin not in m['edits'] and current[pin].GetNetname()==n
                    assert not dif(after,disk(current[pin],layer)).Area()
                    assert not dif(before,disk(backup[pin],layer)).Area()
                    # Unfracture both fills independently. The inserted edge
                    # vertices are on the same flat face of the original
                    # regular antipad. Bound the displacement at the grid.
                    x,y=tuple(current[pin].GetPosition())
                    assert (x,y)==(10415000,17060000) and not current[pin].FlashLayer(layer)
                    assert current[pin].GetDrillValue()==200000
                    def boundary(o,plane):
                        plane=pcb.SHAPE_POLY_SET(plane)
                        plane.Unfracture()
                        cut=dif(shadow(o,l),plane)
                        assert cut.OutlineCount()==1
                        line=cut.COutline(0)
                        pts=[tuple(line.CPoint(h))for h in range(line.PointCount())]
                        return cut.Area()/1e6,pts
                    prev_area,pts=boundary(backup[k],src)
                    cur_area,new_pts=boundary(obj,final)
                    assert cur_area<=prev_area
                    assert len(pts)==len(new_pts)
                    face=sorted(set(pts)^set(new_pts))
                    assert face
                    errors=[abs((u-x)*math.cos(math.pi/12)-(v-y)*math.sin(math.pi/12)-350500)
                            for u,v in face]
                    assert max(errors)<=1,(face,errors)
                    row.update(aperture=pin,unfractured_before_um2=prev_area,unfractured_after_um2=cur_area,
                               inserted_vertices_nm=face,boundary_error_nm=errors)
            else:
                assert not m['coverage'][k]['outside_local_antipads_um2']
                for i in sorted(set(moved)|new_vias):
                    if current[i].GetNetname()==n:
                        after.BooleanSubtract(disk(current[i],layer))
                assert after.Area()==0,(k,after.Area())
            touched[k]=row
        assert touched.keys()==m0['hits'].keys()
        keep={k:v for k,v in touched.items() if k not in adjust|added}
        assert not {uid(obj) for obj,l,area in along(dest,web,sides)}-set(keep)
        key=layer_name+('_native' if dest is b else '_selector')
        outside_losses[key]=dict(net_gain_um2=(gain.Area()-loss.Area())/1e6,loss_um2=loss.Area()/1e6,
                 web_um2=web.Area()/1e6,intersections=touched)
        print('plane',key,web.Area()/1e6,len(touched),flush=True)
save(q.parent/'budget.json',budget)
report=dict(sha256=sha(q),parent=sha(p),ordered_path=all_paths,via_evidence=controls,dimensions=paths,
    loss_outside_aperture_um2=outside_losses,d0_before=old_d0,d0_after=new_d0,
    bridges=bridges,retained_path=retained_path,ground_contact=earth,unchanged_drills=sum((old_holes&new_holes).values()),moved_pth=len(moved),added_pth=len(new_vias),data_path=data_path,d0_pull_before=dp0,d0_pull_after=dp1,npu_before=np0,npu_after=np1,
    unchanged_signal_returns=len(ca)-len(improved),improved_returns=improved,common_ground=len(gb),
    rail_before=rail0,rail_after=rail1,selector_identical=True,selector_specific_return_ids=selector_changes,selector_parent_sha256=sha(selector_source),
    unchanged_limits=len(old['return_distance_limits_mm']))
save(q.parent/'percorso.json',report)
print('CPU-DDR',paths)
