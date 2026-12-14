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
assert all(cu[i][0]==old_cu[i][0] and cu[i][3:]==old_cu[i][3:] for i in cu.keys() & old_cu.keys())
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
assert len(old['violations'])==len(result['violations'])==121
assert Counter(map(signature,old['violations']))==Counter(map(signature,result['violations']))
assert not changes['violations']['added'] and not changes['violations']['removed']
assert len(old['unconnected_items'])==parent['remaining_minimum_joins']
assert len(result['unconnected_items'])==parent['remaining_minimum_joins']-len(join)
initial=counts_by_net(markers(old,'unconnected_items'))
counts=counts_by_net(markers(result,'unconnected_items'))
assert counts+closed_nets==initial and len(initial)==parent['open_nets']
assert all(old[k]==result[k] for k in SETTINGS)

overlay=ROOT/'overlay'/NAME
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,dst,overlay)
check_connectivity(load(overlay),checks)
usb=drc(overlay)
same_report(result,usb)
for path in (src,dst,overlay):
    assert sha(path.with_suffix('.kicad_pro'))==parent['project_sha256']
    assert sha(path.with_suffix('.kicad_dru'))==parent['rules_sha256']
    assert sha(path.parent/'fp-lib-table')==sha(src.parent/'fp-lib-table')
v=dict(sha256=sha(dst),parent_sha256=sha(src),opens=sum(counts.values()),open_nets=len(counts),
    layout_pairs=len(pairs),local_controls=local,bank_controls=bank,closed=join,
    only_declared_island_merge=True,violations=changes['violations'],previous_pairs=len(previous),
    checks=len(checks),touched_controls=controls,parent_manifest_sha256=sha(P/parent_name),
    partitions=[len(before),len(after)],pads_checked=len(pad_map(b)),restored_by_cut=cuts,retained_after_single_cut=single,
    immediate_parent_sha256=sha(src),immediate_groups=len(before),immediate_joins=join,
    settings_checked=list(SETTINGS),fp_lib_sha256=sha(dst.parent/'fp-lib-table'),
    openings_by_net_before=initial,openings_by_net_after=counts,
    tracks_and_vias=[len(old_cu),len(cu)],cad_version=pcb.GetBuildVersion())
save(dst.parent/'drc.json',result)
save(dst.parent/'drc-delta.json',dict(changes,preserved=details(markers(old,'violations'))))
save(dst.parent/'verifica.json',v)
save(dst.parent/'selector.json',dict(sha256=sha(overlay),layout_pairs=len(pairs),selector_pairs=4,
    remaining_joins=sum(counts.values()),signatures=len(usb['violations']),local_checks=len(local+bank),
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
save(dst.parent/'manifest.json',m)
print(stage,sha(dst),len(pairs),len(checks),len(before),len(after),sum(counts.values()),len(counts))
