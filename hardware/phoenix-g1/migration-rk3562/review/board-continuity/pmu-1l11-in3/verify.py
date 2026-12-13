"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='pmu-1l11-in3'
src=ROOT/'cpu-l1001-in2'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-173-b8d1e09d.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='6f15ee670c186f1d4cd663603edc4f6918894943966ef7a6a0f8a21fbb6d6299'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
interim=src
mid=a
prefix=[]
step=[['U1.1L11', 'C1626.1']]
join=prefix+step
controls=[['U1.1L11', 'U1.1L12'], ['C1625.1', 'C1626.1'], ['C1625.1', 'R2103.2'], ['C465.1', 'R1002.1'], ['R415.2', 'U4.2'], ['C1625.2', 'J2001.2'], ['C1626.2', 'J2001.2'], ['C1629.2', 'J2001.2'], ['C1630.2', 'J2001.2'], ['C1634.2', 'J2001.2'], ['C1643.2', 'J2001.2'], ['C1606.2', 'J2001.2'], ['C1629.1', 'U1.1M11'], ['C1630.1', 'U1.1M11'], ['U1.1M13', 'U1.1M11'], ['C1633.1', 'U1.1M10'], ['C1634.1', 'U1.1M10'], ['C1642.1', 'U1.1M10'], ['C1643.1', 'U1.1M10'], ['R1601.1', 'U1.1M10'], ['U1.1K14', 'U1.1M10'], ['R431.1', 'L403.2'], ['U1.1D6', 'L403.2'], ['U1.1D11', 'L403.2'], ['C1646.1', 'L403.2'], ['C1678.1', 'L403.2'], ['U1.1E10', 'L403.2']]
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
for labels in [['soc'], ['pmu/2'], ['banco'], ['pmu/0']]:
    test=load(dst)
    removed=[]
    for label in labels:
        key=label[1:] if label.startswith('@') else str(uuid5(NAMESPACE_URL,'phoenix/'+stage+'/'+label))
        cut,=[t for t in test.GetTracks() if uid(t).startswith(key)]
        removed.append(uid(cut))
        test.Delete(cut)
    test.BuildConnectivity()
    assert islands(test)==prior_islands,labels
    cut_id.append(removed)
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
    partitions=[len(before),len(after)],pads_checked=len(pads(b)),restored_by_cut=cut_id,immediate_parent_sha256=sha(interim),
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
