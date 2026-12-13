"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='mdi3-lancio-phy'
src=ROOT/'partitore-ddr-nord'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-156-946af05f.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='5cd7923a4845c87ffc2bcc441c3ef123ef3385a75a0ed115a803dcbb5bc3b0f4'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
interim=src
mid=a
prefix=[]
step=[['U5.9', 'U23.4'], ['U5.10', 'U23.5']]
join=prefix+step
controls=[['J2.P2', 'U22.1'], ['J2.P3', 'U22.2'], ['J2.P4', 'U22.4'], ['J2.P7', 'U22.5'], ['J2.P5', 'U23.1'], ['J2.P6', 'U23.2'], ['J2.P8', 'U23.4'], ['J2.P9', 'U23.5'], ['C511.1', 'C512.1'], ['C511.1', 'C513.1'], ['C511.1', 'C514.1'], ['C511.1', 'C522.1'], ['C511.1', 'L501.2'], ['C511.1', 'U5.21'], ['C511.1', 'U5.3'], ['C511.1', 'U5.38'], ['C511.1', 'U5.8'], ['U5.11', 'U5.28'], ['U5.11', 'U5.29'], ['U5.11', 'U5.40'], ['U5.11', 'C515.1'], ['U5.11', 'C516.1'], ['U5.11', 'C517.1'], ['U5.11', 'C518.1'], ['U5.11', 'C519.1'], ['U5.11', 'R514.2'], ['U5.11', 'R521.2'], ['U5.11', 'R525.2'], ['U5.11', 'R526.2'], ['U5.11', 'R527.2'], ['U5.11', 'R530.2'], ['U5.12', 'C501.1'], ['U5.12', 'R515.2'], ['U5.12', 'R516.1'], ['U5.34', 'R529.1'], ['J2.P1', 'C531.1'], ['J2.SHIELD0', 'J2.SHIELD1'], ['J2.SHIELD0', 'J2.P10'], ['U1.AG23', 'R414.1'], ['U1.AG23', 'R416.2'], ['U1.AG23', 'U10.A3'], ['U1.AE23', 'R415.1'], ['U1.AE23', 'R417.2'], ['U1.AE23', 'U10.B1'], ['U5.41', 'R529.2'], ['U5.41', 'C501.2'], ['U5.41', 'C513.2'], ['U5.41', 'C522.2'], ['U5.41', 'C512.2'], ['U5.41', 'C516.2'], ['U5.41', 'C531.2'], ['U5.41', 'U23.3'], ['U5.41', 'U23.8'], ['U5.41', 'U22.3'], ['U5.41', 'U22.8'], ['U5.41', 'R432.2'], ['U5.41', 'R516.2'], ['U5.41', 'J2001.2'], ['U5.8', 'C513.1'], ['U5.3', 'C512.1'], ['L501.2', 'C522.1'], ['C501.1', 'R515.2']]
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
for labels in [['mdip/1', 'mdin/1'], ['mdip/12', 'mdin/4'], ['mdip/16', 'mdin/8'], ['tp', 'tn']]:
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
single_cuts=[]
protections={}
for i,polarity in enumerate(('p','n')):
    test=load(dst)
    key=str(uuid5(NAMESPACE_URL,'phoenix/'+stage+'/mdi'+polarity+'/'+str(16 if i==0 else 8)))
    seg,=[t for t in test.GetTracks() if uid(t)==key]
    test.Delete(seg)
    test.BuildConnectivity()
    assert islands(test)==with_joins(prior_islands,mid,[step[1-i]])
    single_cuts.append(dict(uuid=key,reopened=step[i]))
    for label in [*step[i],'J2.P'+str(i+8)]:
        ref,num=label.split('.')
        k=uid(b.FindFootprintByReference(ref).FindPadByNumber(num))
        group,=[g for g in after if k in g]
        protections[label]=sorted('.'.join(pads(b)[u][:2]) for u in group)
        assert protections[label]==sorted(step[i]+['J2.P'+str(i+8)])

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
