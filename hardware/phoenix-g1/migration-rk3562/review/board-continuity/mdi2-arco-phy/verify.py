"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='mdi2-arco-phy'
src=ROOT/'mdi3-lancio-phy'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-154-378c5754.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='79e74396d071a90e6c1c12015015a6a9c5d7f193d8e67e80e84f928b65d6dd5c'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
interim=src
mid=a
prefix=[]
step=[['U5.6', 'U23.1'], ['U5.7', 'U23.2']]
join=prefix+step
controls=[['J2.P8', 'U5.9'], ['J2.P9', 'U5.10'], ['J2.P8', 'U23.4'], ['J2.P9', 'U23.5'], ['J2.P5', 'U23.1'], ['J2.P6', 'U23.2'], ['U5.3', 'C512.1'], ['U5.3', 'C522.1'], ['U5.8', 'U5.3'], ['U5.8', 'C513.1'], ['U5.41', 'C512.2'], ['U5.41', 'C522.2'], ['U4.2', 'R415.2'], ['U1.AF22', 'R413.2'], ['U1.V26', 'U25.13'], ['U25.12', 'R2002.1'], ['U5.34', 'R529.1'], ['J3.23', 'R2101.1'], ['J3.23', 'U1.AE15'], ['U1.AG23', 'R414.1'], ['U1.AG23', 'R416.2'], ['U1.AG23', 'U10.A3'], ['U1.AE23', 'R415.1'], ['U1.AE23', 'R417.2'], ['U1.AE23', 'U10.B1'], ['U5.11', 'U5.28'], ['U5.11', 'U5.29'], ['U5.11', 'U5.40'], ['U5.11', 'C515.1'], ['U5.11', 'C516.1'], ['U5.11', 'C517.1'], ['U5.11', 'C518.1'], ['U5.11', 'C519.1'], ['U5.11', 'R514.2'], ['U5.11', 'R521.2'], ['U5.11', 'R525.2'], ['U5.11', 'R526.2'], ['U5.11', 'R527.2'], ['U5.11', 'R530.2'], ['U5.3', 'L501.2'], ['U5.3', 'C511.1'], ['U5.3', 'C514.1'], ['U5.3', 'U5.38'], ['U5.3', 'U5.21'], ['U5.41', 'R529.2'], ['U5.41', 'C501.2'], ['U5.41', 'C513.2'], ['U5.41', 'C516.2'], ['U5.41', 'C531.2'], ['U5.41', 'U23.3'], ['U5.41', 'U23.8'], ['U5.41', 'U22.3'], ['U5.41', 'U22.8'], ['U5.41', 'J2001.2'], ['U4.31', 'R417.1'], ['U4.31', 'R416.1'], ['U4.31', 'R413.1']]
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
for labels in [['p-launch/2', 'n-launch/2'], ['p-arc/12', 'n-arc/3'], ['phy-p', 'phy-n'], ['jack-p', 'jack-n']]:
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
    key=str(uuid5(NAMESPACE_URL,'phoenix/'+stage+'/'+polarity+'-arc/'+str(12 if i==0 else 3)))
    seg,=[t for t in test.GetTracks() if uid(t)==key]
    test.Delete(seg)
    test.BuildConnectivity()
    assert islands(test)==with_joins(prior_islands,mid,[step[1-i]])
    single_cuts.append(dict(uuid=key,reopened=step[i]))
    for label in [*step[i],'J2.P'+str(i+5)]:
        ref,num=label.split('.')
        k=uid(b.FindFootprintByReference(ref).FindPadByNumber(num))
        group,=[g for g in after if k in g]
        protections[label]=sorted('.'.join(pads(b)[u][:2]) for u in group)
        assert protections[label]==sorted(step[i]+['J2.P'+str(i+5)])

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
