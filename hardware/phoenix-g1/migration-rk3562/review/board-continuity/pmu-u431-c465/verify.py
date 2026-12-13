"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='pmu-u431-c465'
src=ROOT/'sd-c469-uscita'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-168-a0e88779.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='a775dc21a0d30b40b627e2e67c979125f5ad1850b36d08b83364efec266e6000'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
interim=src
mid=a
prefix=[]
step=[['U4.31', 'C465.1']]
join=prefix+step
controls=[['C465.1', 'TP5.1'], ['C465.2', 'U4.69'], ['C482.2', 'U4.69'], ['C482.1', 'U4.30'], ['C482.1', 'U4.33'], ['C463.2', 'U4.69'], ['C463.1', 'U4.28'], ['C467.2', 'U4.69'], ['U25.36', 'U4.69'], ['U4.24', 'U4.30'], ['U4.26', 'L403.2'], ['C465.1', 'C1625.1'], ['C465.1', 'C1626.1'], ['C465.1', 'U1.1L11'], ['C465.1', 'U1.1L12'], ['C465.1', 'R413.1'], ['C465.1', 'R2104.2'], ['C465.1', 'R1002.1'], ['C465.1', 'R416.1'], ['C465.1', 'R412.1'], ['C465.1', 'R417.1'], ['C465.1', 'R2103.2'], ['U4.55', 'TP6.1'], ['U4.55', 'U25.22'], ['U4.55', 'C470.1'], ['U4.55', 'J3.36'], ['U4.55', 'C1627.1'], ['U4.55', 'C1639.1'], ['U4.30', 'U4.22'], ['U4.30', 'U4.45'], ['U4.30', 'U4.66'], ['U4.30', 'L1301.2'], ['U4.30', 'C485.1'], ['U4.30', 'C483.1'], ['L403.2', 'C433.1'], ['L403.2', 'C443.1'], ['L403.2', 'TP7.1'], ['L403.2', 'U2.AB4'], ['U4.69', 'C460.2'], ['U4.69', 'C462.2'], ['U4.69', 'C1011.2'], ['U4.69', 'C1639.2'], ['U4.69', 'U25.34'], ['U4.69', 'C485.2'], ['U4.69', 'C483.2']]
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
for labels in [['src/0'], ['src/2']]:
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
# Check that a cut further downstream isolates just the pin and its local bypass.
def two_terminals(left,right):
    return frozenset(uid(b.FindFootprintByReference(label.split('.')[0]).FindPadByNumber(label.split('.')[1])) for label in (left,right))
local_load=two_terminals('U4.31','C465.1')
pmu_all,=[g for g in after if g>=local_load]
assert len(pmu_all)==14
additional_cuts=[]
for lbl,removed_group in (('trunk/1',local_load),('crossing',local_load),('east/0',local_load),('cap-end/0',two_terminals('C465.1','C465.1'))):
    test=load(dst)
    key=str(uuid5(NAMESPACE_URL,'phoenix/'+stage+'/'+lbl))
    hit,=[t for t in test.GetTracks() if uid(t)==key]
    test.Delete(hit)
    test.BuildConnectivity()
    assert islands(test)==(after-{pmu_all})|{pmu_all-removed_group,removed_group},lbl
    additional_cuts.append(dict(item=key,label=lbl,isolated=sorted(removed_group)))
# The reinforcement at the toe is supplementary.
test=load(dst)
blend,=[x for x in test.GetDrawings() if uid(x)==str(uuid5(NAMESPACE_URL,'phoenix/'+stage+'/fillet'))]
test.Delete(blend)
test.BuildConnectivity()
assert islands(test)==after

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
    partitions=[len(before),len(after)],pads_checked=len(pads(b)),additional_cuts=additional_cuts,works_without_fillet=True,restored_by_cut=cut_id,immediate_parent_sha256=sha(interim),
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
