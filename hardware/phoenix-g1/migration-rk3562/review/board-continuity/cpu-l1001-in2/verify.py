"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='cpu-l1001-in2'
src=ROOT/'gpu-banco-l402'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-174-78145b93.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='a2cb5a46fd58c3c092a594d09597656586b9147b0ffbf3c4ced7049696a87195'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
interim=src
mid=a
prefix=[]
step=[['U1.1H6', 'L1001.2']]
join=prefix+step
controls=[['C1601.1', 'U1.1H6'], ['C1607.1', 'U1.1H6'], ['TP8.1', 'U1.1H6'], ['L1001.2', 'R1001.1'], ['C1012.1', 'L1001.2'], ['C1011.1', 'L1001.2'], ['L402.2', 'U1.1F13'], ['C432.1', 'U1.1G11'], ['U1.J25', 'U8001.A3'], ['U1.J25', 'R8001.2'], ['U1.V26', 'U25.13'], ['R502.2', 'U5.17'], ['U1.AC1', 'U5.13'], ['U1.G25', 'J2001.2'], ['U1.F25', 'J2001.2'], ['U1.AB25', 'J2001.2'], ['U1.AD25', 'J2001.2'], ['C1628.2', 'J2001.2'], ['C1639.2', 'J2001.2'], ['C1681.2', 'J2001.2'], ['C1682.2', 'J2001.2'], ['C423.2', 'J2001.2'], ['U25.33', 'J2001.2'], ['U25.34', 'J2001.2'], ['C1638.1', 'U4.55'], ['C1640.1', 'U4.55'], ['C1628.1', 'U4.55'], ['U1.1K3', 'U4.55'], ['U1.1L3', 'U4.55'], ['U1.1L5', 'U4.55'], ['U1.1M4', 'U4.55'], ['U1.1G15', 'U4.55'], ['U1.1H14', 'U4.55'], ['U1.1M14', 'U4.55'], ['R2014.2', 'U4.55'], ['R431.1', 'L403.2'], ['U1.1D6', 'L403.2'], ['U1.1D11', 'L403.2'], ['C1646.1', 'L403.2'], ['C1678.1', 'L403.2'], ['U1.1E10', 'L403.2'], ['C422.1', 'C423.1'], ['U4.10', 'C423.1'], ['U4.22', 'C423.1'], ['C424.1', 'C423.1'], ['L1301.2', 'C423.1']]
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
for labels in [['cpu-west/0'], ['cpu-neck/1'], ['cpu-east/1'], ['supplycpu'], ['front/3'], ['coil/1']]:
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
