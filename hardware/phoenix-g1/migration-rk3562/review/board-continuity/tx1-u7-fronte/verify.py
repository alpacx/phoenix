"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='tx1-u7-fronte'
src=ROOT/'pmu-u431-c465'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-167-52856dae.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='1cd095cb781d49e2ed61f5308adfbe3ea40bb505ae3cc56c6ee5938ba776d836'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
interim=src
mid=a
prefix=[]
step=[['J1.A2', 'U7.1'], ['J1.A3', 'U7.2']]
join=prefix+step
controls=[['J1.A1', 'U4.69'], ['J1.A4', 'J1.B9'], ['J1.A4', 'J1.A9'], ['J1.A4', 'J1.B4'], ['J1.A5', 'U9.4'], ['J1.A5', 'U6.2'], ['J1.A6', 'U9.1'], ['J1.B6', 'U9.1'], ['J1.A7', 'U9.2'], ['J1.B7', 'U9.2'], ['J1.B5', 'U9.5'], ['J1.B5', 'U6.1'], ['U7.3', 'U4.69'], ['U7.8', 'U4.69'], ['U9.3', 'U4.69'], ['U9.8', 'U4.69'], ['C1105.2', 'U4.69'], ['C1105.1', 'U14.5'], ['J1.A10', 'U8.5'], ['J1.A11', 'U8.4'], ['J1.B2', 'U8.1'], ['J1.B3', 'U8.2'], ['C604.2', 'U8.2'], ['C603.2', 'U8.1'], ['C601.1', 'U6.17'], ['C602.1', 'U6.16'], ['C605.1', 'C1902.1'], ['C605.1', 'U15.3'], ['C605.1', 'U15.4'], ['C605.1', 'C1101.1'], ['C605.1', 'U24.4'], ['C605.1', 'U24.5'], ['C605.1', 'U24.6'], ['C605.1', 'U24.7'], ['C605.1', 'U24.8'], ['C605.1', 'C1201.1'], ['C605.1', 'U11.1'], ['C605.1', 'U11.3'], ['C605.1', 'U6.30'], ['C605.1', 'R601.1'], ['J1.A4', 'U24.10'], ['J1.A4', 'U24.11'], ['J1.A4', 'U24.12'], ['J1.A4', 'U24.13'], ['J1.A4', 'C1901.1'], ['J1.A4', 'TP2.1'], ['U4.69', 'J1.A12'], ['U4.69', 'J1.B1'], ['U4.69', 'J1.B12'], ['U4.69', 'U8.3'], ['U4.69', 'U8.8'], ['U4.69', 'C605.2'], ['U6.29', 'U13.4'], ['U24.9', 'J1.A4'], ['R1102.1', 'U15.2']]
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
for labels in [['p-pair/0', 'n-pair/0'], ['p-land/0', 'p-land/1', 'n-land/0', 'n-land/1'], ['p-esd/0', 'n-esd/0']]:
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
    key=str(uuid5(NAMESPACE_URL,'phoenix/'+stage+'/'+polarity+'-pair/0'))
    seg,=[t for t in test.GetTracks() if uid(t)==key]
    test.Delete(seg)
    test.BuildConnectivity()
    assert islands(test)==with_joins(prior_islands,mid,[step[1-i]])
    single_cuts.append(dict(uuid=key,reopened=step[i]))
# Isolate the open legs explicitly to avoid claiming full SuperSpeed continuity.
labels=['U7.1','U7.2','U7.4','U7.5','C601.2','C602.2','U9.1','U9.2','U9.4','U9.5']
protections={}
for label in labels:
    ref,num=label.split('.')
    k=uid(b.FindFootprintByReference(ref).FindPadByNumber(num))
    group,=[g for g in after if k in g]
    protections[label]=sorted('.'.join(pads(b)[u][:2]) for u in group)
assert protections['U7.1']==['J1.A2','U7.1'] and protections['U7.2']==['J1.A3','U7.2']
assert all(protections[l]==[l] for l in ['C601.2','C602.2','U7.4','U7.5'])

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
