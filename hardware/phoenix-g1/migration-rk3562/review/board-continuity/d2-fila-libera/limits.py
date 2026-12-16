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
        assert t.GetNetname()==v.GetNetname()
        assert i in {uid(q)for q in conn.GetConnectedTracks(t)}
        if v.GetNetname()=='GND':
            assert v.GetDrillValue()+t.GetDrillValue()==500000
        else:
            assert v.GetNetname()=='+1V8_SYS' and {i[:8],k[:8]}=={'b050fd70','cef52a8f'}
            assert v.GetDrillValue()==t.GetDrillValue()==300000
        radii=(v.GetDrillValue()+t.GetDrillValue())/2000
        axis=math.dist(tuple(t.GetPosition()),tuple(v.GetPosition()))/1000
        assert axis-radii>=250
        shared=[l for l in br.GetEnabledLayers().CuStack() if t.FlashLayer(l) and v.FlashLayer(l)]
        overlap={br.GetLayerName(l):(t.GetWidth(l)+v.GetWidth(l))/2000-axis for l in shared}
        assert len(overlap)==6 and min(overlap.values())>10
        if v.GetNetname()=='+1V8_SYS':
            assert min(overlap.values())>48
        rings[k]=dict(axis_um=axis,drill_clearance_um=axis-radii,shared_um=overlap)
    shared_layers={l for row in rings.values() for l in row['shared_um']}
    assert len(lands)>=2 and len(contact)>=2
    if v.GetNetname()=='GND':
        assert uid(pad(br,'U4.69')) in lands and set(contact)=={'In1.Cu','In4.Cu'}|set(direct.values())|shared_layers
    else:
        assert set(contact)==set(direct.values())|shared_layers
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
for category in ('remaining_growth_um','incremental_spare_um','return_distance_limits_mm'):
    budget[category]=old[category].copy()
new_launch,=r['signal_vias']
assert new_launch[:8] not in budget['return_distance_limits_mm']
budget['return_distance_limits_mm'][new_launch[:8]]=1.80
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
for key,limit in budget['return_distance_limits_mm'].items():
    i=uid(pick(now,key))
    assert cb[i][0]<limit and cu[i][0]<limit
assert signals=={'+1V8_SYS','EMMC_D0','EXP_GPIO1','EXP_GPIO2','EXP_GPIO3','GND','VDD_NPU',
                 'LPDDR4_DM1_A','LPDDR4_DQ12_A','LPDDR4_DQ9_A','LPDDR4_DQ15_B','LPDDR4_DQ5_A','LPDDR4_DQ15_A','LPDDR4_DQ14_A','LPDDR4_DQ6_A','LPDDR4_A0_A','LPDDR4_A1_A'}
for i in ('b050fd70','cef52a8f'):
    key=uid(pick(now,i))
    present=via_witness(b,now,key)
    assert len(present['rings'])==1 and present==via_witness(a,prev,key)==via_witness(alt,usb,key)
assert native_pairs(b,r['controls'])==native_pairs(alt,r['controls'])==len(r['controls'])
assert m['returns']['common_ground']==m['returns']['previous_common_ground']+len(r['ground_vias'])
old_tracks,new_tracks,usb_tracks=map(data,(a,b,alt))
assert old_tracks.keys()<=new_tracks.keys()
assert {i for i in old_tracks if old_tracks[i]!=new_tracks[i]}==set(r['touched'])
assert all(new_tracks[i]==usb_tracks[i] for i,t in new_tracks.items() if i in m['edits'] or t[0] in {'EMMC_CLK','SOC_EMMC_CLK','EMMC_3V3','+1V1_LPDDR4','LPDDR4_A0_B','LPDDR4_A1_B'})
v_old,v_new,v_usb=map(via_shape,(a,b,alt))
assert v_old.keys()<=v_new.keys()
moved={uid(pick(prev,x))for x in r['moves']+r['rings']}
assert {i for i in v_old if v_new[i]!=v_old[i] or flashes(prev[i])!=flashes(now[i])}==moved
assert all(v_new[i][0]==v_old[i][0] and v_new[i][2:]==v_old[i][2:] for i in moved)
# The approved selector moves CC_OUT2_N and adds one PTH. Compare the
# full selector delta to the independently regenerated parent assembly.
import shutil
parent_usb=u.with_name("parent-selector.kicad_pcb")
for suffix in ('.kicad_pro','.kicad_dru'):
    shutil.copyfile(p.with_suffix(suffix),parent_usb.with_suffix(suffix))
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,p,parent_usb)
assert sha(parent_usb)==read(p.parent/'selector.json')['sha256']
origin=load(parent_usb)
v_origin=via_shape(origin)
def edits(x,y):
    return {i:(x.get(i),y.get(i)) for i in sorted(x.keys()|y.keys()) if x.get(i)!=y.get(i)}
assert edits(records(p.read_text()),records(parent_usb.read_text()))==edits(records(q.read_text()),records(u.read_text()))
selector_vias=edits(v_old,v_origin)
assert selector_vias==edits(v_new,v_usb)
assert len(selector_vias)==2 and len(v_usb)==len(v_new)+1
assert all(v_usb[i]==v_new[i] and flashes(usb[i])==flashes(now[i]) for i in v_new if i not in selector_vias)
assert all(i not in m['edits'] for i in selector_vias)
orig_items=idx(origin)
assert edits({i:flashes(prev[i])for i in v_old},{i:flashes(orig_items[i])for i in v_origin})==edits({i:flashes(now[i])for i in v_new},{i:flashes(usb[i])for i in v_usb})
assert v_new.keys()-v_old.keys()==set(r['signal_vias']+r['ground_vias'])
stitch,=r['ground_vias']
assert gb.keys()-ga.keys()=={stitch}
assert witness[stitch]['net']=='GND'
assert set(witness[stitch]['contacts'])==set(witness[stitch]['flashes'])=={'In1.Cu','In4.Cu'}
assert cb[uid(pick(now,'2d3b4f85'))][1]==stitch
new_dq5,=r['signal_vias']
assert cb[new_dq5]==cu[new_dq5]
assert set(witness[new_dq5]['contacts'])==set(witness[new_dq5]['flashes'])=={'F.Cu','In3.Cu'}
for br,tab,live in [(a,prev,'F.Cu'),(b,now,'In3.Cu'),(alt,usb,'In3.Cu')]:
    key=uid(pick(tab,'343243ff'))
    assert set(via_witness(br,tab,key)['contacts'])=={live,'B.Cu'}

for i in moved:
    assert set(witness[i]['contacts'])==set(witness[i]['flashes'])
    oldpads=set(via_witness(a,prev,i)['pads'])
    expected_pads=oldpads | ({uid(pad(b,'U1.D2'))} if now[i].GetNetname()=='GND' else set())
    assert set(witness[i]['pads'])==expected_pads
    if now[i].GetNetname()=='GND':
        assert i in ga and i in gb and i in gu
    else:
        assert cb[i][0]==cu[i][0] and cb[i][0]<=ca[i][0]
        if i[:8] in r['moves']:
            assert cb[i][0]<ca[i][0] and cb[i][0]<1.80
def terminals(br,tab,net):
    conn=br.GetConnectivity()
    return sorted(sorted(uid(x) for x in conn.GetConnectedItems(t) if isinstance(x,pcb.PAD))
                  for t in tab.values() if via(t) and t.GetNetname()==net)
for n in ('EMMC_RESET_N','EMMC_STRB','LCD_BL_PWM','EMMC_IO_1V8','EMMC_3V3','+1V1_LPDDR4','EXP_GPIO2','+1V8_SYS','EMMC_IO_1V8','+3V3_SYS','VDD_GPU','PMIC_SW2','LPDDR4_ZQ_240R','LCD_DC','VDD_NPU','VDD_CPU','EXP_GPIO1','LPDDR4_CKE0_A'):
    assert terminals(a,prev,n)==terminals(b,now,n)==terminals(alt,usb,n)
# Bound the check to the route from the F.Cu pad to the opposite pad.
def signal(br,tab,returns,net,src,dst):
    start=pad(br,src)
    end=pad(br,dst)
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
            walk.append(dict(uuid=i,via=contact,return_mm_uuid=returns[i]))
        else:
            if i in prev:
                assert t.GetWidth()==prev[i].GetWidth() and t.GetLayer()==prev[i].GetLayer()
            else:assert t.GetWidth()==76200
            z=t.GetEnd() if at==t.GetStart() else t.GetStart()
            walk.append(dict(uuid=i,layer=br.GetLayerName(layer),start=xy(at),end=xy(z),
                             length_mm=t.GetLength()/1e6,width_um=t.GetWidth()/1000))
            at=z
    assert at==end.GetPosition() and layer==pcb.F_Cu
    assert len(steps)>=2 and len(set(steps))==len(steps)
    return dict(order=walk,length_mm=length(tab,net),breaks=steps)
memory={}
for n,src,dst in [('LPDDR4_DQ6_A','U2.C4','U1.A6'),('LPDDR4_DQ14_A','U2.C9','U1.A3'),('LPDDR4_DQ15_A','U2.B9','U1.B3'),('LPDDR4_DM1_A','U2.C10','U1.A2'),('LPDDR4_A0_A','U2.H2','U1.B10'),
        ('LPDDR4_A1_A','U2.J2','U1.A10'),('LPDDR4_DQ9_A','U2.C11','U1.C1'),('LPDDR4_DQ10_B','U2.V11','U1.B27'),
        ('LPDDR4_A0_B','U2.R2','U1.B18'),('LPDDR4_A1_B','U2.P2','U1.A18'),('LPDDR4_DQ15_B','U2.AA9','U1.B25'),('LPDDR4_DQ2_B','U2.V2','U1.A20'),('LPDDR4_DQ1_B','U2.Y2','U1.B20'),('LPDDR4_DQ7_B','U2.AA4','U1.A22'),('LPDDR4_DQ5_A','U2.E4','U1.B5'),('LPDDR4_DQ9_B','U2.Y11','U1.C27'),('LPDDR4_CKE0_A','U2.J4','U1.C12')]:
    path=signal(b,now,cb,n,src,dst)
    assert path==signal(alt,usb,cu,n,src,dst)
    original=signal(a,prev,ca,n,src,dst)
    assert path['breaks']==original['breaks']+([new_dq5] if n=='LPDDR4_DQ5_A' else [])
    assert {o['uuid'] for o in path['order']}=={i for i,t in now.items() if t.GetNetname()==n}
    assert {o['uuid'] for o in original['order']}<={o['uuid'] for o in path['order']}
    assert all(cb[i][0]<=ca[i][0]+1e-8 for i in original['breaks'])
    if n=='LPDDR4_A1_B':
        assert all(cb[i][0]<1.30 for i in original['breaks'][1:-1])
    memory[n]=path
n='LPDDR4_DQ12_A'
path=signal(b,now,cb,n,'U2.F9','U1.A4')
assert path==signal(alt,usb,cu,n,'U2.F9','U1.A4')
assert path['breaks']==[uid(pick(now,'9b320e69')),uid(pick(now,'66b8b933'))]
assert {o['uuid'] for o in path['order']}=={i for i,t in now.items() if t.GetNetname()==n}
memory[n]=path
for n in ('EMMC_3V3','+3V3_SYS','RECOVERY_ADC','LPDDR4_DQ9_B','VDD_GPU','VDD_CPU','LCD_DC','LPDDR4_CKE0_A','LPDDR4_DQ10_B','EMMC_RESET_N','EMMC_STRB','LCD_BL_PWM'):
    assert length(now,n)==length(prev,n) and widths(prev,n)==widths(now,n)
assert budget['incremental_spare_um']['LPDDR4_A1_A']>0
assert length(now,'LPDDR4_A1_A')-length(prev,'LPDDR4_A1_A')<.022167
for n in ('LPDDR4_DM1_A','LPDDR4_DQ14_A','LPDDR4_DQ12_A','LPDDR4_DQ6_A','LPDDR4_A0_A','LPDDR4_DQ15_A'):
    assert length(now,n)<length(prev,n)
assert length(now,'LPDDR4_DQ9_A')-length(prev,'LPDDR4_DQ9_A')<.025
def turns(net):
    route=memory[net]['order']
    angles=[]
    for a0,b0 in zip(route,route[1:]):
        if 'via' in a0 or 'via' in b0:continue
        if not any(t['uuid'] in m['edits'] for t in (a0,b0)):continue
        dx,dy=[tuple(x-y for x,y in zip(o['end'],o['start'])) for o in (a0,b0)]
        angle=math.degrees(math.atan2(abs(dx[0]*dy[1]-dx[1]*dy[0]),sum(x*y for x,y in zip(dx,dy))))
        angles.append(angle)
    return max(angles)
angles={n:turns(n) for n in sorted(signals) if n.startswith('LPDDR4_')}
assert max(angles.values())<=45,angles
rails={}
for n in ('+1V8_SYS','GND','VDD_NPU','EMMC_D0'):
    keys={i for i in m['edits'] if i in new_tracks and new_tracks[i][0]==n}
    def layerstats(tab):
        stats={}
        for i in sorted(keys & tab.keys()):
            v=tab[i]
            name=b.GetLayerName(v.GetLayer())
            row=stats.setdefault(name,dict(squares=0,mm=0,minimum_um=1000000))
            row['squares']+=v.GetLength()/v.GetWidth()
            row['mm']+=v.GetLength()/1e6
            row['minimum_um']=min(row['minimum_um'],v.GetWidth()/1000)
        return stats
    assert layerstats(now)==layerstats(usb)
    rails[n]=dict(before=layerstats(prev),after=layerstats(now))
    assert {k:v['minimum_um'] for k,v in rails[n]['before'].items()}=={k:v['minimum_um'] for k,v in rails[n]['after'].items()}
selector_lengths={}
for n in sorted(signals):
    # The independent assembly adds the common return of R1105. Compare
    # precisely the same absolute change in conductor length in both boards.
    ends=[length(t,n) for t in (prev,orig_items,now,usb)]
    print(n,ends,flush=True)
    before,paired_before,after,paired_after=ends
    assert round(paired_before-before,6)==round(paired_after-after,6)
    if n!='GND':assert paired_after==after
    if n!='LPDDR4_DQ5_A':
        assert after<before
    else:
        assert 0<after-before<2.83
    selector_lengths[n]=ends
assert budget['remaining_growth_um']['+1V1_LPDDR4']>390
assert budget['incremental_spare_um']['GND']>0
assert budget['remaining_growth_um']['EMMC_IO_1V8']>16
# The previous GND breakout and bridge remain intact in both assemblies.
prior=read(p.parent/'electrical.json')
assert prior['sha256']==sha(p)
ground_ids=prior['ground_vias_unchanged']
assert len(ground_ids)==2
for i in ground_ids:
    assert v_new[i]==v_old[i] and cb.get(i) is None
    earlier=via_witness(a,prev,i)
    assert via_witness(b,now,i)==dict(earlier,pads=sorted(earlier['pads']+[uid(pad(b,'U1.D2'))]))
fixed={}
for n in ('EMMC_CLK','SOC_EMMC_CLK','LPDDR4_DQ9_B','LPDDR4_DQ7_B','LPDDR4_DQ2_B','LPDDR4_DQ1_B','LPDDR4_A0_B','LPDDR4_A1_B'):
    assert length(now,n)==length(prev,n)==length(usb,n)
    fixed[n]=dict(length_mm=length(now,n),objects=sum(t.GetNetname()==n for t in now.values()))
save(q.parent/'electrical.json',dict(sha256=sha(q),npu_before=np0,npu_after=np1,vias=witness,
    signals=memory,rails=rails,turns_deg=angles,ground_vias_unchanged=ground_ids,fixed=fixed,selector_lengths=selector_lengths,selector_vias=selector_vias,return_limits=len(budget['return_distance_limits_mm'])))
save(q.parent/'return.json',dict(sha256=sha(q),via=new_dq5,parent=r['sha256'],ground=cb[new_dq5][1],mm=cb[new_dq5][0],limit_mm=1.8,spare_um=1000*(1.8-cb[new_dq5][0])))
assert cb[new_dq5][0]<1.80,('DQ5_A return',cb[new_dq5])
