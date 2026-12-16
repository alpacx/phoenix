"""Reopen the copper and USB overlay and verify every declared change and join."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

recipe=read(W/'route.json')
stage=recipe['stage']
src=ROOT/recipe['source']/NAME
dst=ROOT/stage/NAME
parent_name=recipe['checkpoint']
parent=read(P/parent_name)
assert sha(P/parent_name)==recipe['checkpoint_sha256']
assert parent['sha256']==sha(src)==recipe['sha256']
assert (P/parent['board']).resolve()==src
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
join=recipe['joins']
a,b=load(src),load(dst)

def pad_map(br):
    return {uid(o):(o.GetParentFootprint().GetReference(),o.GetNumber(),o.GetNetname()) for o in br.GetPads()}
def item(br,s):
    ref,num=s.split('.')
    return br.FindFootprintByReference(ref).FindPadByNumber(num)
def net(s):
    return item(b,s).GetNetname()
def conductors(br):
    return {uid(t):(t.GetNetname(),tuple(t.GetStart()),tuple(t.GetEnd()),t.GetLayer(),
            t.GetWidth(pcb.F_Cu) if isinstance(t,pcb.PCB_VIA) else t.GetWidth(),
            t.GetDrillValue() if isinstance(t,pcb.PCB_VIA) else None) for t in br.GetTracks()}

assert pad_map(a)==pad_map(b)
old_cu,cu=conductors(a),conductors(b)
changed={i for i in old_cu if old_cu[i]!=cu.get(i)}
assert all(not t.IsLocked() for t in a.GetTracks() if uid(t) in changed)
assert all(not a.FindFootprintByReference(row[1]).IsLocked() for row in read(W/'actions.json') if row[0]=='place')
assert all(t.GetLength()>0 for t in b.GetTracks() if not isinstance(t,pcb.PCB_VIA) and old_cu.get(uid(t))!=cu[uid(t)])
assert all(cu[i][0]==old_cu[i][0] and (cu[i][3:]==old_cu[i][3:] or ((i[:8],cu[i][0]) in [('4ec7bfb5','EXP_GPIO0'),('d522eecc','GND'),('29610abf','GND')] and cu[i][4:]==(450000,200000) and old_cu[i][4:]==(600000,300000))) for i in cu.keys() & old_cu.keys())
before,after=islands(a),islands(b)
assert after==with_joins(before,a,join) and len(before)-len(after)==len(join)
assert all(net(l)==net(r) for l,r in join)
closed_nets=Counter(net(l) for l,r in join)
previous=parent['verified_pairs']
pairs=previous+join
assert len({tuple(pair) for pair in pairs})==len(pairs)
local=prior['local_controls']
bank=prior['bank_controls'][:]
controls=recipe['controls']
for pair in controls:
    if pair not in bank:bank.append(pair)
inherited=previous+local+bank
assert native_pairs(a,inherited)==len(inherited)
checks=pairs+local+bank
assert native_pairs(b,checks)==len(checks)
cuts=[]
single=[]
# Test each new connection independently before testing the combined cut.
test=load(dst)
objs={uid(t):t for t in test.GetTracks()}
def test_cut(keys, expected):
    for key in keys:
        assert key in cu and key not in old_cu
        test.Remove(objs[key])
    test.BuildConnectivity()
    assert islands(test)==expected
    for key in keys:test.Add(objs[key])
    assert islands(test)==after
for cut_ids in recipe['cuts']:
    if len(cut_ids)>1:
        assert len(cut_ids)==len(join)
        for i,k in enumerate(cut_ids):
            assert cu[k][0]==net(join[i][0])
            keep=join[:i]+join[i+1:]
            test_cut([k],with_joins(before,a,keep))
            single.append(dict(interrupted=k,kept=keep))
    test_cut(cut_ids,before)
    cuts.append(cut_ids)
assert cuts
test.BuildConnectivity()
assert islands(test)==after and conductors(test)==cu

old=read(src.parent/'drc.json')
result=drc(dst)
changes=delta(old,result)
# Delta per oggetto dal padre, inclusa la posizione e la molteplicità.
prior_markers, actual_markers=[Counter(map(signature,d['violations'])) for d in (old,result)]
assert not actual_markers-prior_markers
assert not changes['violations']['added']
assert not any(v['severity']=='error' for v in result['violations'])
removed=changes['violations']['removed']
assert all((v['type'],v['severity'],len(v['items']))==('via_dangling','warning',1) for v in removed)
assert len(removed)==sum((prior_markers-actual_markers).values())==len(recipe['resolutions'])
assert {v['items'][0]['uuid'] for v in removed}==recipe['resolutions'].keys()
layers=list(b.GetEnabledLayers().CuStack())
def via_geom(v):
    assert isinstance(v,pcb.PCB_VIA)
    return dict(uuid=uid(v),net=v.GetNetname(),position_nm=list(v.GetPosition()),span=[v.TopLayer(),v.BottomLayer()],
                drill_nm=v.GetDrillValue(),width_nm=[v.GetWidth(l) for l in layers],type=int(v.GetViaType()),
                mode=int(v.Padstack().UnconnectedLayerMode()),flashed=[b.GetLayerName(l) for l in layers if v.FlashLayer(l)])
def witness(board,v):
    c=board.GetConnectivity()
    pads={uid(x):x.GetParentFootprint().GetReference()+'.'+x.GetNumber() for x in c.GetConnectedItems(v) if isinstance(x,pcb.PAD)}
    direct={uid(t):board.GetLayerName(t.GetLayer()) for t in c.GetConnectedTracks(v) if not isinstance(t,pcb.PCB_VIA)}
    contacts=[board.GetLayerName(l) for l in layers if c.IsConnectedOnLayer(v,l)]
    assert set(direct.values())==set(contacts)
    return dict(pads=pads,direct_tracks=direct,connected_layers=contacts)
def resolutions(br):
    lookup=[{uid(t):t for t in obj.GetTracks() if isinstance(t,pcb.PCB_VIA)} for obj in (a,br)]
    proof={}
    for v in removed:
        mark,=v['items']
        key=mark['uuid']
        x,y=[t[key] for t in lookup]
        assert via_geom(x)==via_geom(y) and x.GetNetname()==recipe['resolutions'][key]
        assert tuple(v['nets'])==(x.GetNetname(),)
        assert all(abs(q-z)<=0.00005 for q,z in zip(xy(x.GetPosition()),(mark['x'],mark['y'])))
        old_state=witness(a,x)
        new_state=witness(br,y)
        assert len(new_state['pads'])>=2 and len(new_state['connected_layers'])>=2
        assert set(old_state['pads'])<set(new_state['pads'])
        assert set(old_state['connected_layers'])<set(new_state['connected_layers'])
        assert any({l,r}<=set(new_state['pads'].values()) for l,r in join)
        proof[key]=dict(marker=mark,unchanged=via_geom(x),before=old_state,after=new_state)
    return proof
resolved=resolutions(b)
assert len(old['unconnected_items'])==parent['remaining_minimum_joins']
assert len(result['unconnected_items'])==parent['remaining_minimum_joins']-len(join)
initial=counts_by_net(markers(old,'unconnected_items'))
counts=counts_by_net(markers(result,'unconnected_items'))
assert counts+closed_nets==initial and len(initial)==parent['open_nets']
assert all(old[k]==result[k] for k in SETTINGS)

overlay=ROOT/'overlay'/NAME
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,dst,overlay)
combo=load(overlay)
check_connectivity(combo,checks)
assert resolutions(combo)==resolved
usb=drc(overlay)
same_report(result,usb)
assert Counter(map(signature,usb['violations']))==actual_markers
for path in (src,dst,overlay):
    assert sha(path.with_suffix('.kicad_pro'))==parent['project_sha256']
    assert sha(path.with_suffix('.kicad_dru'))==parent['rules_sha256']
    assert sha(path.parent/'fp-lib-table')==sha(src.parent/'fp-lib-table')
v=dict(sha256=sha(dst),parent_sha256=sha(src),opens=sum(counts.values()),open_nets=len(counts),
    layout_pairs=len(pairs),local_controls=local,bank_controls=bank,closed=join,
    only_declared_island_merge=True,violations=changes['violations'],resolved_vias=resolved,previous_pairs=len(previous),
    checks=len(checks),touched_controls=controls,parent_manifest_sha256=sha(P/parent_name),
    partitions=[len(before),len(after)],pads_checked=len(pad_map(b)),restored_by_cut=cuts,retained_after_single_cut=single,
    immediate_parent_sha256=sha(src),immediate_groups=len(before),immediate_joins=join,
    settings_checked=list(SETTINGS),fp_lib_sha256=sha(dst.parent/'fp-lib-table'),
    openings_by_net_before=initial,openings_by_net_after=counts,
    tracks_and_vias=[len(old_cu),len(cu)],cad_version=pcb.GetBuildVersion())
save(dst.parent/'drc.json',result)
save(dst.parent/'drc-delta.json',dict(changes,preserved=details(markers(old,'violations') & markers(result,'violations')),resolved=resolved))
save(dst.parent/'verifica.json',v)
save(dst.parent/'selector.json',dict(sha256=sha(overlay),layout_pairs=len(pairs),selector_pairs=4,
    remaining_joins=sum(counts.values()),signatures=len(usb['violations']),local_checks=len(local+bank),resolved_vias_identical=sorted(resolved),
    violations_delta=delta(result,usb)['violations'],same_open_counts_per_net=True,
    entries=[['U14.2','R1104.2'],['U14.2','R1105.2'],['U6.26','R1104.1'],['U14.3','R1105.1']]))
base='../../review/board-continuity/'+stage+'/'
m=dict(parent,board=base+NAME,drc=base+'drc.json',verification=base+'verifica.json',
       usb_verification=base+'selector.json',sha256=sha(dst),parent_checkpoint=parent_name,
       parent_sha256=sha(src),immediate_parent_sha256=sha(src),
       parent_remaining_minimum_joins=parent['remaining_minimum_joins'],closed_joins=join,verified_pairs=pairs,
       remaining_minimum_joins=sum(counts.values()),open_nets=len(counts),assembly_ready=False)
m['drc_counts']=dict(Counter(i['type'] for i in result['violations']))
m.pop('replay_bundle',None)
m['resolved_dangling_vias']=sorted(resolved)
save(dst.parent/'manifest.json',m)
print(stage,sha(dst),len(pairs),len(checks),len(before),len(after),sum(counts.values()),len(counts))
