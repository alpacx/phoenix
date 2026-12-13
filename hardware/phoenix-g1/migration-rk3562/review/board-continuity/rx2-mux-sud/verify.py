"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='rx2-mux-sud'
src=ROOT/'rx1-u6-corridoio'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-159-af301d3e.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='9f4098381b06819a23d7642766b83753fc55bc2cb66ab5566779f1ce6b0178cd'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
interim=src
mid=a
prefix=[]
step=[['U8.4', 'U6.19'], ['U8.5', 'U6.18']]
join=prefix+step
controls=[['J1.A11', 'U8.4'], ['J1.A10', 'U8.5'], ['J1.B2', 'U8.1'], ['J1.B3', 'U8.2'], ['U8.1', 'C603.2'], ['U8.2', 'C604.2'], ['J1.B2', 'C603.2'], ['J1.B3', 'C604.2'], ['U6.20', 'C604.1'], ['U6.21', 'C603.1'], ['J1.B11', 'U6.15'], ['J1.B10', 'U6.14'], ['J1.A2', 'C601.2'], ['J1.A3', 'C602.2'], ['U6.17', 'C601.1'], ['U6.16', 'C602.1'], ['U6.25', 'U14.1'], ['U6.26', 'U14.2'], ['U6.25', 'R603.2'], ['U6.1', 'U9.5'], ['U6.2', 'U9.4'], ['J1.B5', 'U6.1'], ['J1.A5', 'U6.2'], ['U6.8', 'C606.1'], ['U6.8', 'C1104.1'], ['U6.8', 'R602.1'], ['C1107.1', 'C1104.1'], ['U6.30', 'C605.1'], ['U6.30', 'R601.1'], ['U6.30', 'C1902.1'], ['U6.30', 'U24.8'], ['C1902.1', 'U11.1'], ['C1902.1', 'U15.4'], ['U6.30', 'U15.3'], ['U6.30', 'C1201.1'], ['U6.30', 'C1101.1'], ['U19.4', 'U15.2'], ['R1102.1', 'U15.2'], ['U6.11', 'R602.2'], ['U6.12', 'U16.4'], ['U6.29', 'U13.4'], ['U6.3', 'U6.31'], ['U6.4', 'U6.31'], ['U6.13', 'U6.31'], ['U6.28', 'U6.31'], ['U6.31', 'C1104.2'], ['U6.31', 'C605.2'], ['U6.31', 'C606.2'], ['U6.31', 'U8.3'], ['U6.31', 'U8.8'], ['U6.31', 'U7.3'], ['U6.31', 'C1663.2'], ['U6.31', 'C1107.2'], ['U6.31', 'C1105.2'], ['U6.31', 'J2001.2'], ['U6.31', 'C1648.2'], ['C1663.1', 'C1648.1'], ['C1663.1', 'C1646.1'], ['C1663.1', 'C1668.1'], ['U6.5', 'R606.2']]
def pads(br):
    return {uid(o):(o.GetParentFootprint().GetReference(),o.GetNumber(),o.GetNetname()) for o in br.GetPads()}
assert pads(a)==pads(mid)==pads(b)
before,after=islands(a),islands(b)
prior_islands=islands(mid)
assert prior_islands==with_joins(before,a,prefix)
assert after==with_joins(prior_islands,mid,step)==with_joins(before,a,join)
def net_of(label):
    r,num=label.split('.')
    return b.FindFootprintByReference(r).FindPadByNumber(num).GetNetname()
assert all(net_of(l)==net_of(r) for l,r in join)
closed_nets=Counter(net_of(l) for l,r in join)
bank=prior['bank_controls'][:]
for pair in controls:
    if pair not in bank:bank.append(pair)
previous=parent['verified_pairs']
pairs=previous+join
local=prior['local_controls']
inherited=previous+prefix+local+bank
assert native_pairs(mid,inherited)==len(inherited)
checks=pairs+local+bank
assert native_pairs(b,checks)==len(checks)
# Independently open each chosen junction on another native reload.
cut_id=[]
for labels in [['rx2p-h/8', 'rx2n-h/0'], ['rx2p-h/10', 'rx2n-h/2'], ['p-mux', 'n-mux'], ['rx2p/0', 'rx2n/0']]:
    test=load(dst)
    removed=[]
    for label in labels:
        key=label[1:] if label.startswith('@') else str(uuid5(NAMESPACE_URL,'phoenix/'+stage+'/'+label))
        cut,=[t for t in test.GetTracks() if uid(t).startswith(key)]
        removed.append(uid(cut))
        test.Delete(cut)
    test.BuildConnectivity()
    assert islands(test)==prior_islands
    cut_id.append(removed)
# Remove one polarity at a time and check the whole pad partition.
single_cuts=[]
for i,polarity in enumerate(('p','n')):
    test=load(dst)
    key=str(uuid5(NAMESPACE_URL,'phoenix/'+stage+'/'+'rx2'+polarity+'-h/'+str(8 if i==0 else 0)))
    seg,=[t for t in test.GetTracks() if uid(t)==key]
    test.Delete(seg)
    test.BuildConnectivity()
    assert islands(test)==with_joins(prior_islands,mid,[step[1-i]])
    single_cuts.append(dict(uuid=key,reopened=step[i]))
# Check the endpoints independently of pair membership.
labels=['U8.1','U8.2','U8.4','U8.5','C603.2','C604.2','U7.1','U7.2','U7.4','U7.5','C601.2','C602.2','U9.1','U9.2','U9.4','U9.5']
protections={}
for label in labels:
    ref,num=label.split('.')
    k=uid(b.FindFootprintByReference(ref).FindPadByNumber(num))
    group,=[g for g in after if k in g]
    protections[label]=sorted('.'.join(pads(b)[u][:2]) for u in group)
assert protections['U7.1']==['C601.2','J1.A2','U7.1']==protections['C601.2']
assert protections['U7.2']==['C602.2','J1.A3','U7.2']==protections['C602.2']
assert protections['U7.4']==['J1.B11','U6.15','U7.4']
assert protections['U7.5']==['J1.B10','U6.14','U7.5']

assert protections['U8.1']==['C603.2','J1.B2','U8.1']==protections['C603.2']
assert protections['U8.2']==['C604.2','J1.B3','U8.2']==protections['C604.2']
assert protections['U8.4']==['J1.A11','U6.19','U8.4']
assert protections['U8.5']==['J1.A10','U6.18','U8.5']

old=read(src.parent/'drc.json')
result=drc(dst)
changes=delta(old,result)['violations']
assert len(old['violations'])==len(result['violations'])==121
assert Counter(map(signature,old['violations']))==Counter(map(signature,result['violations']))
assert not changes['added'] and not changes['removed']
assert len(old['unconnected_items'])==parent['remaining_minimum_joins'] and len(result['unconnected_items'])==parent['remaining_minimum_joins']-len(join)
counts=counts_by_net(markers(result,'unconnected_items'))
assert counts+closed_nets==counts_by_net(markers(old,'unconnected_items'))
assert all(old[k]==result[k] for k in SETTINGS)
assert len(before)-len(after)==len(join)
assert sum(counts.values())==parent['remaining_minimum_joins']-len(join)
assert len({tuple(pair) for pair in pairs})==len(pairs)
assert len(counts_by_net(markers(old,'unconnected_items')))==parent['open_nets']
overlay=ROOT/'overlay'/NAME
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,dst,overlay)
check_connectivity(load(overlay),checks)
usb=drc(overlay)
same_report(result,usb)
immediate=read(interim.parent/'drc.json')
assert Counter(map(signature,immediate['violations']))==Counter(map(signature,result['violations']))
assert counts+Counter(net_of(l) for l,r in step)==counts_by_net(markers(immediate,'unconnected_items'))
assert all(immediate[k]==result[k] for k in SETTINGS)
for path in (src,interim,dst,overlay):
    assert sha(path.with_suffix('.kicad_pro'))==parent['project_sha256']
    assert sha(path.with_suffix('.kicad_dru'))==parent['rules_sha256']
    assert sha(path.parent/'fp-lib-table')==sha(src.parent/'fp-lib-table')
v=dict(sha256=sha(dst),parent_sha256=sha(src),opens=sum(counts.values()),open_nets=len(counts),
    layout_pairs=len(pairs),local_controls=local,bank_controls=bank,closed=join,
    only_declared_island_merge=True,violations=changes,previous_pairs=len(previous),
    checks=len(checks),touched_controls=controls,parent_manifest_sha256=sha(P/parent_name),
    partitions=[len(before),len(after)],pads_checked=len(pads(b)),single_cuts=single_cuts,preserved_protections=protections,restored_by_cut=cut_id,immediate_parent_sha256=sha(interim),
    immediate_groups=len(prior_islands),immediate_joins=step,
    settings_checked=list(SETTINGS),fp_lib_sha256=sha(dst.parent/'fp-lib-table'))
for nm,value in [('drc',result),('drc-delta',dict(delta(old,result),preserved=details(markers(old,'violations')))),('verifica',v)]:
    save(dst.parent/(nm+'.json'),value)
save(dst.parent/'selector.json',dict(sha256=sha(overlay),layout_pairs=len(pairs),selector_pairs=4,
    remaining_joins=sum(counts.values()),signatures=len(usb['violations']),local_checks=len(local+bank),
    entries=[['U14.2','R1104.2'],['U14.2','R1105.2'],['U6.26','R1104.1'],['U14.3','R1105.1']]))
base='../../review/board-continuity/'+stage+'/'
m=dict(parent,board=base+NAME,drc=base+'drc.json',verification=base+'verifica.json',usb_verification=base+'selector.json',sha256=sha(dst),parent_checkpoint=parent_name,parent_sha256=sha(src),immediate_parent_sha256=sha(interim),parent_remaining_minimum_joins=parent['remaining_minimum_joins'],closed_joins=join,verified_pairs=pairs,remaining_minimum_joins=sum(counts.values()),open_nets=len(counts))
m['drc_counts']=dict(Counter(i['type'] for i in result['violations']))
m.pop('replay_bundle',None)
save(dst.parent/'manifest.json',m)
print(stage,sha(dst),len(pairs),len(checks),len(before),len(after),sum(counts.values()),len(counts))
