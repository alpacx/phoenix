"""Recompute the parent length budgets, the via returns and the actual memory and RGMII paths."""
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
    if i in r['pending']['vias']:
        assert v.GetNetname()=='LPDDR4_DQ0_B' and lands==[uid(pad(br,'U1.B22'))]
        assert set(contact)=={'F.Cu','In3.Cu'} and not rings
        assert {r['pending']['launch'][-1],r['pending']['inner'][0]}<=direct.keys()
    else:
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
assert np0==np1==npu(usb,alt,q.parent/'sections.json')
assert np1['barrels']==np0['barrels'] and [x['order'] for x in np1['spans']]==[x['order'] for x in np0['spans']]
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
for new_launch in r['signal_vias']:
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
# Preserve both the absolute ceiling on this edit and the residual
# budget charged cumulatively since the original measurement.
for ledger in ('incremental_caps_mm','maximum_growth_mm'):
    for net,ceiling in old[ledger].items():
        assert round(length(now,net)-length(prev,net),6)<=ceiling,(net,ceiling)
# Keep the original measured returns and upper bounds in both assemblies.
for key,limit in budget['return_distance_limits_mm'].items():
    i=uid(pick(now,key))
    assert cb[i][0]<limit and cu[i][0]<limit
assert signals=={x[2] if x[0] in ('move','functional','ends') else x[1] for x in read(W/'actions.json') if x[0]!='place'}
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
actions=read(W/'actions.json')
moved={op[1] for op in actions if op[0] in ('move','functional')}
for op,short in [('move','moves'),('functional','rings')]:
    assert sorted(i[1][:8]for i in actions if i[0]==op)==sorted(r[short])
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
# The second native KiCad save rounds only two additional Fab polygons.
# Require the independent re-save to produce exactly those same two records,
# pin every changed coordinate and compare all selector records verbatim.
baseline=edits(records(p.read_text()),records(parent_usb.read_text()))
observed=edits(records(q.read_text()),records(u.read_text()))
fab={
'385edb05-0f8f-40af-ba02-e779422e85eb':('C514','F.Fab','425b3ffd-6acf-4c7b-b49e-d3dd35b055c2',
        '(xy 0.500001 -0.249999) (xy 0.500001 0.25) (xy -0.500001 0.249999) (xy -0.500001 -0.25)',
        '(xy 0.500001 -0.249999) (xy 0.500002 0.25) (xy -0.500001 0.249999) (xy -0.500002 -0.25)'),
'f6e1db3f-4c12-45b7-8503-5032c911e06f':('R523','B.Fab','c2717724-5dfc-47e7-a4db-45f58e338ca8',
        '(xy 0.524999 0.27) (xy -0.525 0.27) (xy -0.524999 -0.27) (xy 0.525 -0.27)',
        '(xy 0.524998 0.27) (xy -0.525 0.27) (xy -0.524998 -0.27) (xy 0.525 -0.27)')}
roundtrip=W/'native-resaved.kicad_pcb'
plain=load(q)
pcb.ZONE_FILLER(plain).Fill(plain.Zones())
assert pcb.SaveBoard(str(roundtrip),plain)
rows=records(roundtrip.read_text())
assert fab.keys()<=baseline.keys()
assert observed==baseline|{k:(records(q.read_text())[k],rows[k]) for k in fab}
for k,(ref,layer,polygon,oldpts,newpts) in fab.items():
    src,dst=observed[k]
    assert uid(b.FindFootprintByReference(ref))==k
    assert src.count(oldpts)==1 and src.replace(oldpts,newpts)==dst
    block=src[src.rindex('(fp_poly',0,src.index(oldpts)):src.index('\n\t\t)',src.index(oldpts))]
    assert '(layer "'+layer+'")' in block and '(uuid "'+polygon+'")' in block
selector_vias=edits(v_old,v_origin)
assert selector_vias==edits(v_new,v_usb)
assert len(selector_vias)==2 and len(v_usb)==len(v_new)+1
assert all(v_usb[i]==v_new[i] and flashes(usb[i])==flashes(now[i]) for i in v_new if i not in selector_vias)
assert all(i not in m['edits'] for i in selector_vias)
orig_items=idx(origin)
assert edits({i:flashes(prev[i])for i in v_old},{i:flashes(orig_items[i])for i in v_origin})==edits({i:flashes(now[i])for i in v_new},{i:flashes(usb[i])for i in v_usb})
assert v_new.keys()-v_old.keys()==set(r['signal_vias']+r['ground_vias'])
assert gb.keys()==ga.keys()|set(r['ground_vias'])
for i in r['ground_vias']:
    assert i in gb and set(witness[i]['contacts'])==set(witness[i]['flashes'])
    assert {'In1.Cu','In4.Cu'}<=set(witness[i]['contacts'])
stitch=uid(pick(now,'dca52b32'))
for br,tab,dist in [(a,prev,ca),(b,now,cb),(alt,usb,cu)]:
    z=via_witness(br,tab,stitch)
    assert set(z['contacts'])==set(z['flashes'])=={'In1.Cu','In4.Cu'}
    assert dist[uid(pick(tab,'2d3b4f85'))][1]==stitch
    key=uid(pick(tab,'343243ff'))
    assert set(via_witness(br,tab,key)['contacts'])=={'In3.Cu','B.Cu'}
    key=uid(pick(tab,'5a95b65e'))
    assert set(via_witness(br,tab,key)['contacts'])=={'In3.Cu','F.Cu'}
    assert dist[key]==ca[key] and dist[key][0]<1.80
new_dq0,=r['pending']['vias']
witness[new_dq0]=via_witness(b,now,new_dq0)
assert witness[new_dq0]==via_witness(a,prev,new_dq0)==via_witness(alt,usb,new_dq0)
assert cb[new_dq0]==cu[new_dq0]
assert set(witness[new_dq0]['contacts'])==set(witness[new_dq0]['flashes'])=={'F.Cu','In3.Cu'}
for i in moved:
    assert witness[i]['contacts']==via_witness(a,prev,i)['contacts']
    assert set(witness[i]['contacts'])<=set(witness[i]['flashes'])
    oldpads=set(via_witness(a,prev,i)['pads'])
    expected_pads=oldpads
    assert set(witness[i]['pads'])==expected_pads
    if now[i].GetNetname()=='GND':
        assert i in ga and i in gb and i in gu
    else:
        assert cb[i][0]==cu[i][0] and cb[i][0]<=ca[i][0]
        if i[:8] in r['moves']:
            assert cb[i][0]<=ca[i][0] and cb[i][0]<1.80
def terminals(br,tab,net):
    conn=br.GetConnectivity()
    return sorted(sorted(uid(x) for x in conn.GetConnectedItems(t) if isinstance(x,pcb.PAD))
                  for t in tab.values() if via(t) and t.GetNetname()==net)
for n in ('+3V3_IO','LPDDR4_DQ9_A','LPDDR4_DQ15_B','EMMC_RESET_N','EMMC_STRB','LCD_BL_PWM','EMMC_CLK','EMMC_D0','EMMC_3V3','+1V1_LPDDR4','EXP_GPIO2','+1V8_SYS','EMMC_IO_1V8','+3V3_SYS','VDD_GPU','PMIC_SW2','LPDDR4_ZQ_240R','LCD_DC','VDD_NPU','VDD_CPU','EXP_GPIO1','LPDDR4_CKE0_A'):
    assert terminals(a,prev,n)==terminals(b,now,n)==terminals(alt,usb,n)
for n in sorted(signals-{'GND','LPDDR4_DQ1_A'}):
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
            elif net=='LPDDR4_A1_A':
                original,=[prev[k] for k,parts in r['splits'].items() if i in parts]
                assert original.GetNetname()==net and original.GetLayer()==t.GetLayer()==pcb.In3_Cu
                assert t.GetWidth()==original.GetWidth()==200000
            else:
                assert net.startswith('LPDDR4_') and t.GetWidth()==76200
            z=t.GetEnd() if at==t.GetStart() else t.GetStart()
            walk.append(dict(uuid=i,layer=br.GetLayerName(layer),start=xy(at),end=xy(z),
                             length_mm=t.GetLength()/1e6,width_um=t.GetWidth()/1000))
            at=z
    assert at==end.GetPosition() and end.IsOnLayer(layer) and not end.IsOnLayer(pcb.F_Cu if layer==pcb.B_Cu else pcb.B_Cu),(net,xy(at),xy(end.GetPosition()),layer)
    assert len(steps)>=2 and len(set(steps))==len(steps)
    return dict(order=walk,length_mm=length(tab,net),breaks=steps)
# DQ0_B is still two separate pad groups. Follow both all the way to
# the immovable via markers and prove the added layer change at B22.
def pending(br,tab,returns):
    conn=br.GetConnectivity()
    inner=True
    at=pad(br,'U1.B22').GetPosition()
    net='LPDDR4_DQ0_B'
    walk=[]
    stubs={}
    for layer,keys in ((pcb.F_Cu,r['pending']['launch']),(pcb.In3_Cu,r['pending']['inner'] if inner else [])):
        if layer==pcb.In3_Cu and inner:
            assert tab[new_dq0].GetPosition()==at
            walk.append(dict(uuid=new_dq0,via=via_witness(br,tab,new_dq0),return_mm_uuid=returns[new_dq0]))
        for i in keys:
            t=tab[i]
            assert t.GetStart()==at and t.GetNetname()==net and t.GetWidth()==76200 and t.GetLayer()==layer and t.GetEnd()!=at
            walk.append(dict(uuid=i,layer=br.GetLayerName(layer),start=xy(at),end=xy(t.GetEnd()),
                             length_mm=t.GetLength()/1e6,width_um=t.GetWidth()/1000))
            at=t.GetEnd()
    aa=pick(tab,'96064747')
    assert aa.GetStart()==pad(br,'U2.AA2').GetPosition() and aa.GetLayer()==pcb.F_Cu and aa.GetWidth()==100000
    for code,pt,name,side,track in [('dcc7a183',at,'U1.B22',pcb.In3_Cu if inner else pcb.F_Cu,(r['pending']['inner'] if inner else r['pending']['launch'])[-1]),
                            ('69cc9a27',aa.GetEnd(),'U2.AA2',pcb.F_Cu,uid(aa))]:
        v=pick(tab,code)
        i=uid(v)
        assert v.GetPosition()==pt and v.GetNetname()==net and v_old[i]==v_new[i]==v_usb[i]
        assert len(flashes(v))==6 and [ll for ll in layers if conn.IsConnectedOnLayer(v,ll)]==[side]
        assert [uid(x) for x in conn.GetConnectedItems(v) if isinstance(x,pcb.PAD)]==[uid(pad(br,name))]
        direct=sorted(uid(t) for t in conn.GetConnectedTracks(v))
        assert track in direct and all(tab[k].GetLayer()==side for k in direct)
        stubs[i]=dict(terminal=name,direct=direct,contact=br.GetLayerName(side),pos_mm=xy(pt),return_mm_uuid=returns[i])
    assert {t['uuid'] for t in walk}|{uid(aa)}|stubs.keys()=={k for k,t in tab.items() if t.GetNetname()==net}
    return dict(order=walk,ends=stubs,other=uid(aa),length_mm=length(tab,net),breaks=[new_dq0] if inner else [],closed=False)
before_dq0=pending(a,prev,ca)
memory={'LPDDR4_DQ0_B':pending(b,now,cb)}
assert before_dq0==memory['LPDDR4_DQ0_B']==pending(alt,usb,cu)
for n,src,dst in [('LPDDR4_DQ0_A','U2.B2','U1.B6'),('LPDDR4_DQ2_A','U2.E2','U1.A8'),('LPDDR4_DQ8_A','U2.B11','U1.C2'),
        ('LPDDR4_CKE0_B','U2.P4','U1.C16'),('LPDDR4_A5_B','U2.P11','U1.1A8'),('LPDDR4_CS0N_A','U2.H4','U1.B11'),('LPDDR4_DM0_A','U2.C3','U1.B7'),('LPDDR4_DQ6_A','U2.C4','U1.A6'),('LPDDR4_DQ14_A','U2.C9','U1.A3'),('LPDDR4_DQ15_A','U2.B9','U1.B3'),('LPDDR4_DM1_A','U2.C10','U1.A2'),('LPDDR4_A0_A','U2.H2','U1.B10'),
        ('LPDDR4_A1_A','U2.J2','U1.A10'),('LPDDR4_DQ9_A','U2.C11','U1.C1'),('LPDDR4_DQ10_B','U2.V11','U1.B27'),
        ('LPDDR4_A0_B','U2.R2','U1.B18'),('LPDDR4_A1_B','U2.P2','U1.A18'),('LPDDR4_DQ15_B','U2.AA9','U1.B25'),('LPDDR4_DQ2_B','U2.V2','U1.A20'),('LPDDR4_DQ1_B','U2.Y2','U1.B20'),('LPDDR4_DQ7_B','U2.AA4','U1.A22'),('LPDDR4_DQ5_A','U2.E4','U1.B5'),('LPDDR4_DQ9_B','U2.Y11','U1.C27'),('LPDDR4_CKE0_A','U2.J4','U1.C12'),('LPDDR4_DQ7_A','U2.B4','U1.C6')]:
    path=signal(b,now,cb,n,src,dst)
    assert path==signal(alt,usb,cu,n,src,dst)
    original=signal(a,prev,ca,n,src,dst)
    assert path['breaks']==original['breaks']
    if n=='LPDDR4_DM0_A':
        assert path['breaks'][-1].startswith('16e15de3') and len(path['breaks'])==3
        assert [o['uuid'] for o in path['order'] if o.get('layer')=='B.Cu']==[o['uuid'] for o in original['order'] if o.get('layer')=='B.Cu']
    if n=='LPDDR4_DQ0_A':
        assert path['breaks']==[uid(pick(now,'e398de43')),uid(pick(now,'d4c5f20b'))]
        assert path['length_mm']<=original['length_mm']<40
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
assert path==signal(a,prev,ca,n,'U2.F9','U1.A4')
memory[n]=path
n='LPDDR4_DQ11_B'
path=signal(b,now,cb,n,'U2.U11','U1.B26')
assert path==signal(alt,usb,cu,n,'U2.U11','U1.B26')==signal(a,prev,ca,n,'U2.U11','U1.B26')
assert {o['uuid'] for o in path['order']}=={i for i,t in now.items() if t.GetNetname()==n}
memory[n]=path
n='ETH_RXD1'
path=signal(b,now,cb,n,'U1.W1','R508.1')
assert path==signal(alt,usb,cu,n,'U1.W1','R508.1')==signal(a,prev,ca,n,'U1.W1','R508.1')
assert len(path['breaks'])==7 and path['length_mm']<53
memory[n]=path
n='LPDDR4_DQ6_B'
memory[n]=signal(b,now,cb,n,'U2.Y4','U1.C22')
assert memory[n]==signal(alt,usb,cu,n,'U2.Y4','U1.C22')==signal(a,prev,ca,n,'U2.Y4','U1.C22')
assert len(memory[n]['breaks'])==4 and memory[n]['length_mm']<30

n='LPDDR4_DQ1_A'
assert r['joins']==[['U2.C2','U1.B8']]
path=signal(b,now,cb,n,*r['joins'][0])
assert path==signal(alt,usb,cu,n,*r['joins'][0])
assert path['breaks']==[uid(pick(now,'32cd8aa3')),*r['signal_vias']]
assert set(r['resolutions'])==set(path['breaks'][:1])
assert 0<path['length_mm']<40
assert {o['uuid'] for o in path['order']}=={i for i,t in now.items() if t.GetNetname()==n}
for key,side in zip(r['signal_vias'],('B.Cu','F.Cu'),strict=True):
    assert set(witness[key]['contacts'])==set(witness[key]['flashes'])=={'In3.Cu',side}
    assert len(witness[key]['direct'])==2 and cb[key]==cu[key] and cb[key][0]<1.80
    assert now[key].GetWidth(pcb.F_Cu)==450000 and now[key].GetDrillValue()==200000
for (net,side,rad,strokes,ends),chain in zip(r['legs'],r['chain'],strict=True):
    assert net==n and [row['uuid'] for row in path['order'] if row['uuid'] in strokes]==chain
    assert rad==37 and (strokes if side!='F.Cu' else strokes[::-1])==chain
    assert all(now[i].GetWidth()==76200 and b.GetLayerName(now[i].GetLayer())==side for i in chain)
    assert xy(now[strokes[0]].GetStart())==tuple(ends[0]) and xy(now[strokes[-1]].GetEnd())==tuple(ends[1])
    assert all(now[i].GetEnd()==now[j].GetStart()for i,j in zip(strokes,strokes[1:]))
memory[n]=path
for n in {t.GetNetname()for t in prev.values()}-signals:
    assert length(now,n)==length(prev,n) and widths(prev,n)==widths(now,n)
for n in signals-{'LPDDR4_DQ1_A'}:
    assert length(now,n)<=length(prev,n),n
    assert all(v<=u+1e-8 for u,v in zip(widths(prev,n),widths(now,n))),n
assert length(now,'LPDDR4_DQ6_A')<25 and all(t.GetWidth()==76200 for i,t in now.items() if i not in prev and t.GetNetname()=='LPDDR4_DQ6_A')
assert length(now,'LPDDR4_DQ7_A')<35 and all(t.GetWidth()==76200 for i,t in now.items() if i not in prev and t.GetNetname()=='LPDDR4_DQ7_A')
for n in ('LPDDR4_DQ5_A','LPDDR4_DQ9_B','LPDDR4_DQ10_B','+1V0_PHY','+3V3_PHY','VDD_GPU','VDD_NPU_COM','+5V_MAIN','+3V3_IO','+1V1_LPDDR4','+3V3_PMU','GND','VCCA_1V8','SOC_VBUS_DET','PHY_XIN','WIFI_BUCK_SW','WIFI_BUCK_OUT','RESET_N'):
    assert length(now,n)<=length(prev,n),n
assert budget['incremental_spare_um']['LPDDR4_A1_A']>0
def turns(net):
    route=memory[net]['order']
    angles=[]
    for a0,b0 in zip(route,route[1:]):
        if 'via' in a0 or 'via' in b0:continue
        if not any(t['uuid'] in m['edits'] for t in (a0,b0)):continue
        dx,dy=[tuple(x-y for x,y in zip(o['end'],o['start'])) for o in (a0,b0)]
        angle=math.degrees(math.atan2(abs(dx[0]*dy[1]-dx[1]*dy[0]),sum(x*y for x,y in zip(dx,dy))))
        angles.append(angle)
    return max(angles,default=0)
angles={n:turns(n) for n in sorted(signals) if n.startswith('LPDDR4_') or n=='ETH_RXD1'}
assert max(angles.values())<=45,angles
# Preserve the CLK sweep adopted at C24 and check every bend.
def clock(br,tab):
    names=['27930a2a','8af68251','06ddf810']+['6a844c97','64a37143']+['a0ef2451','ceb962d8']
    path=[pick(tab,k) for k in names]
    assert all(t.GetWidth()==200000 and t.GetLayer()==pcb.F_Cu and t.GetNetname()=='EMMC_CLK' for t in path)
    assert all(x.GetEnd()==y.GetStart() for x,y in zip(path,path[1:]))
    v=pick(tab,'27b0e44d')
    assert path[-1].GetEnd()==v.GetPosition() and path[0].GetEnd()==pick(prev,'27930a2a').GetEnd()
    assert set(via_witness(br,tab,uid(v))['contacts'])=={'F.Cu','B.Cu'}
    dx=[tuple(t.GetEnd()-t.GetStart()) for t in path]
    curve=[math.degrees(math.atan2(abs(x*v-y*u),x*u+y*v))for (x,y),(u,v) in zip(dx,dx[1:])]
    return dict(order=[uid(t) for t in path],length_mm=math.fsum(t.GetLength()/1e6 for t in path),angles_deg=curve)
clk0=clock(a,prev)
clk1=clock(b,now)
assert clk1==clock(alt,usb) and max(clk1['angles_deg'])<=45 and clk0['order']==clk1['order']
# Both ends of the clock are fixed. The last front stroke and first rear stroke
# meet at the moved plated hole and their combined length is conserved.
def clock_pair(tab):
    f,z,v=[pick(tab,k) for k in ['ceb962d8','7687d3d8','27b0e44d']]
    assert f.GetEnd()==z.GetEnd()==v.GetPosition()
    assert f.GetStart()==pick(prev,'ceb962d8').GetStart() and z.GetStart()==pick(prev,'7687d3d8').GetStart()
    assert f.GetWidth()==z.GetWidth()==200000 and z.GetLayer()==pcb.B_Cu
    return (f.GetLength()+z.GetLength())/1e6
assert 0<=clock_pair(prev)-clock_pair(now)<.000001 and clock_pair(now)==clock_pair(usb)
assert not any(now[i].GetNetname()=='EMMC_CLK' for i in m['edits'])

# Both branches created at clk-doppio carry VDD_GPU on F.Cu, away from
# the modified In2 escape. Recompute the parallel squares from real tracks.
from uuid import uuid5,NAMESPACE_URL
def gpu_branch(action,count,width):
    keys=[str(uuid5(NAMESPACE_URL,'phoenix/rk3562/clk-doppio/'+str(action)+'/'+str(k))) for k in range(count)]
    ts=[now[i] for i in keys]
    assert all(old_tracks[i]==new_tracks[i]==usb_tracks[i] for i in keys)
    assert all(t.GetWidth()==width*1000 and t.GetNetname()=='VDD_GPU' and t.GetLayer()==pcb.F_Cu for t in ts)
    assert all(x.GetEnd()==y.GetStart() for x,y in zip(ts,ts[1:]))
    return (ts[0].GetStart(),ts[-1].GetEnd()),sum(math.dist(tuple(t.GetStart()),tuple(t.GetEnd()))/1000 for t in ts)/width
ends0,g0=gpu_branch(166,2,220)
ends1,g1=gpu_branch(255,3,400)
par=1/(1/g0+1/g1)
assert ends0==ends1 and all(abs(x-y)<1e-10 for x,y in zip([g0,g1,par],old['gpu_squares'][1:],strict=True))
assert par<old['gpu_squares'][0]
rails={}
for n in ('+1V1_LPDDR4','+3V3_IO','GND','EMMC_IO_1V8','VDD_GPU','VDD_CPU','VDD_NPU_COM','+1V0_PHY','+3V3_PHY','+3V3_PMU','+5V_MAIN','VDDA_0V9','VCCA_1V8','WIFI_BUCK_OUT','WIFI_BUCK_SW'):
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
    minima={k:v['minimum_um'] for k,v in rails[n]['before'].items()}
    assert minima=={k:v['minimum_um'] for k,v in rails[n]['after'].items()}
selector_lengths={}
for n in sorted(signals):
    # The independent assembly adds the common return of R1105. Compare
    # precisely the same absolute change in conductor length in both boards.
    ends=[length(t,n) for t in (prev,orig_items,now,usb)]
    print(n,ends,flush=True)
    before,paired_before,after,paired_after=ends
    assert round(paired_before-before,6)==round(paired_after-after,6)
    if n!='GND':assert paired_after==after
    selector_lengths[n]=ends
assert budget['remaining_growth_um']['+1V1_LPDDR4']>390
assert budget['incremental_spare_um']['GND']>0
assert budget['remaining_growth_um']['EMMC_IO_1V8']>300
assert budget['remaining_growth_um']['+3V3_IO']>640
assert all(widths(now,n)==widths(prev,n) for n in ('GND','+1V1_LPDDR4','EMMC_IO_1V8','+3V3_IO'))
# The previous GND breakout and bridge remain intact in both assemblies.
prior=read(p.parent/'electrical.json')
assert prior['sha256']==sha(p)
ground_ids=prior['ground_vias_retained']
assert len(ground_ids)==2
aux=uid(pick(now,'16a61bc1'))
feed=uid(pick(now,'54a13c8e'))
assert set(ground_ids)=={feed,aux}
assert v_new[feed]==v_old[feed] and v_new[aux][1]==(46563000,12975000)
assert v_old[aux]==v_new[aux]
clients={i for i in ca if ca[i][1] in ground_ids}
for i in clients:
    assert cb[i]==cu[i] and cb[i][1] in ground_ids
    assert cb[i]==ca[i]
assert cb[new_dq0][1]==aux
assert cb[uid(pick(now,'6154642e'))][1]==feed
for i in ground_ids:
    assert i in ga and i in gb and i in gu and cb.get(i) is None
    earlier=via_witness(a,prev,i)
    assert uid(pad(a,'U1.A16')) in earlier['pads']
    assert uid(pad(a,'U1.C24')) in earlier['pads']
    expected=earlier
    assert via_witness(b,now,i)==expected
    assert via_witness(alt,usb,i)==dict(expected,pads=sorted(expected['pads']+[uid(pad(alt,'R1105.1'))]))
fixed={}
for n in ('EMMC_CLK','SOC_EMMC_CLK','LPDDR4_DQ9_B','LPDDR4_DQ7_B','LPDDR4_DQ2_B','LPDDR4_DQ1_B','LPDDR4_A0_B','LPDDR4_A1_B'):
    assert length(now,n)==length(usb,n)<=length(prev,n)
    if n in ('EMMC_CLK','SOC_EMMC_CLK','LPDDR4_DQ7_B'):assert length(now,n)==length(prev,n)
    fixed[n]=dict(length_mm=length(now,n),objects=sum(t.GetNetname()==n for t in now.values()))
# Keep the short PHY source separate from the configuration stub. Follow
# the actual pad and via coordinates including the offset landing at R525.
def receive(br,tab,distances):
    cast=pad(br,'U5.24')
    series_pad=pad(br,'R508.2')
    strap=pad(br,'R525.1')
    branch={i:t for i,t in tab.items() if t.GetNetname()=='PHY_RXD1'}
    remaining=set(branch)
    pt=cast.GetPosition()
    layer=pcb.F_Cu
    parts=[[],[]]
    tail=0
    while remaining:
        i,=[k for k in remaining if (via(tab[k]) and tab[k].GetPosition()==pt)
            or (not via(tab[k]) and tab[k].GetLayer()==layer and tab[k].GetStart()==pt)]
        remaining.remove(i)
        t=tab[i]
        if via(t):
            assert i.startswith('fcdc36d0') and layer==pcb.F_Cu and not tail
            assert set(via_witness(br,tab,i)['contacts'])=={'F.Cu','B.Cu'}
            layer=pcb.B_Cu
            continue
        assert t.GetWidth()==200000
        parts[tail].append(i)
        pt=t.GetEnd()
        if pt==series_pad.GetPosition():
            assert layer==pcb.B_Cu and not tail
            tail=1
    assert parts[1] and strap.HitTest(pt)
    through,stub=[math.fsum(tab[k].GetLength()/1e6 for k in part)for part in parts]
    assert abs(length(tab,'PHY_RXD1')-through-stub)<1e-6
    key=uid(pick(tab,'fcdc36d0'))
    assert distances[key][1].startswith('67067f32') and distances[key][0]<=ca[key][0]
    return dict(source_mm=through,strap_mm=stub,return_mm_uuid=distances[key],source=parts[0],strap=parts[1])
rx0=receive(a,prev,ca)
rx1=receive(b,now,cb)
assert rx1==receive(alt,usb,cu)
assert rx1==rx0
def capacitor(br,common,ref):
    conn=br.GetConnectivity()
    left,right=[pad(br,ref+suffix) for suffix in ('.1','.2')]
    spans={}
    for t in (left,right):
        members=[o for o in conn.GetConnectedItems(t) if isinstance(o,pcb.PAD)]
        assert all(o.GetNetname()==t.GetNetname() for o in members)
        spans[t.GetNumber()]=dict(net=t.GetNetname(),position_mm=xy(t.GetPosition()),
             pads=sorted(uid(o) for o in members if o.GetParentFootprint().GetReference()!='R1105'))
        assert len(spans[t.GetNumber()]['pads'])>=2
    if right.GetNetname()=='GND':
        distance,index=min((math.dist(xy(right.GetPosition()),pt),i) for i,pt in common.items())
        assert distance<1.8 and index in {uid(o) for o in conn.GetConnectedItems(right)}
        spans['nearest_GND_mm_uuid']=[distance,index]
    if left.GetNetname() in ('+1V0_PHY','+3V3_PHY'):
        pins=[o for o in br.FindFootprintByReference('U5').Pads() if o.GetNetname()==left.GetNetname()]
        assert all(uid(o) in spans['1']['pads'] for o in pins)
        spans['nearest_U5_mm_pin']=min((math.dist(xy(left.GetPosition()),xy(o.GetPosition())),o.GetNumber())for o in pins)
    return spans
caps={}
for ref in sorted(row['after']['ref'] for row in m['components'].values() if row['after']['ref'].startswith('C')):
    earlier=capacitor(a,ga,ref)
    current=capacitor(b,gb,ref)
    assert current==capacitor(alt,gu,ref)
    assert all(earlier[j][key]==current[j][key] for j in ('1','2') for key in ('net','pads'))
    caps[ref]=[earlier,current]
save(q.parent/'electrical.json',dict(sha256=sha(q),npu_before=np0,npu_after=np1,vias=witness,
    signals=memory,phy_receive=[rx0,rx1],capacitors=caps,before_dq0=before_dq0,clock=[clk0,clk1],rails=rails,turns_deg=angles,ground_vias_unchanged=ground_ids,ground_vias_retained=ground_ids,clients={i:[ca[i],cb[i]] for i in sorted(clients)},fixed=fixed,selector_lengths=selector_lengths,selector_vias=selector_vias,roundtrip_fab_1nm=fab,selector_records=sorted(baseline),return_limits=len(budget['return_distance_limits_mm'])))
returns={}
for i in sorted(set(path['breaks']+[new_dq0]+memory['LPDDR4_DM0_A']['breaks'])|{k for k in moved if k in ca}):
    limit=budget['return_distance_limits_mm'].get(i[:8])
    assert cb[i]==cu[i]
    if limit is not None:assert cb[i][0]<limit
    if i in ca:assert cb[i][0]<=ca[i][0]
    returns[i]=dict(net=now[i].GetNetname(),ground=cb[i][1],mm=cb[i][0],limit_mm=limit,
                    spare_um=1000*(limit-cb[i][0]) if limit is not None else None,previous=ca.get(i))
save(q.parent/'return.json',dict(sha256=sha(q),parent=r['sha256'],vias=returns))
# The In4 LCD_DC stroke ends inside its barrel. Cross-check the submicron
# offset and both actual contacts on the reloaded native and USB assemblies.
for br,tab in [(b,now),(alt,usb)]:
    dc=pick(tab,'7c8edfd0')
    track=pick(tab,'8033eefb')
    assert track.GetNetname()==dc.GetNetname()=='LCD_DC'
    assert math.dist(tuple(track.GetStart()),tuple(dc.GetPosition()))<500
    assert track.GetLayer()==pcb.In4_Cu and track.GetWidth()==200000
    w=via_witness(br,tab,uid(dc))
    assert set(w['contacts'])=={'F.Cu','In4.Cu'} and uid(track) in w['direct']
