"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='sda-ae23-uscita'
src=ROOT/'scl-u10-r414'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-171-e0b3e2c9.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='affe51e6b652761b89ea3fdd76ae02da748ebd4350d893c2b27411c6af27a485'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
interim=src
mid=a
prefix=[]
step=[['U1.AE23', 'R415.1']]
join=prefix+step
controls=[['R415.1', 'U10.B1'], ['R417.2', 'U10.B1'], ['R414.1', 'U10.A3'], ['R416.2', 'U10.A3'], ['U1.AG23', 'U10.A3'], ['R1001.2', 'U10.A4'], ['C1020.2', 'U10.A4'], ['J3.23', 'U1.AE15'], ['R2101.1', 'U1.AE15'], ['J3.24', 'U1.AF16'], ['R2102.1', 'U1.AF16'], ['J3.31', 'U1.AE16'], ['U1.AG15', 'J2001.2'], ['U1.AE14', 'J2001.2'], ['C2004.2', 'J2001.2'], ['C2007.2', 'J2001.2'], ['Y2001.2', 'J2001.2'], ['C2006.2', 'J2001.2'], ['U10.B4', 'J2001.2'], ['U5.13', 'U1.AC1'], ['R502.2', 'U5.17'], ['U5.11', 'R530.2'], ['U5.28', 'R530.2'], ['U5.29', 'R530.2'], ['U5.40', 'R530.2'], ['C515.1', 'R530.2'], ['C516.1', 'R530.2'], ['C517.1', 'R530.2'], ['C518.1', 'R530.2'], ['C519.1', 'R530.2'], ['R514.2', 'R530.2'], ['R521.2', 'R530.2'], ['R525.2', 'R530.2'], ['R526.2', 'R530.2'], ['R527.2', 'R530.2'], ['U1.1J7', 'R1001.1'], ['L1001.2', 'R1001.1'], ['TP8.1', 'R1001.1'], ['C1020.1', 'R1001.1'], ['C2006.1', 'C2004.1'], ['C2007.1', 'C2004.1'], ['U25.22', 'C2004.1'], ['U4.55', 'C2004.1'], ['Y2001.1', 'C2004.1'], ['Y2001.4', 'C2004.1'], ['U25.17', 'U1.U25'], ['Y2001.3', 'R2003.1'], ['U25.24', 'R2003.2']]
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
for labels in [['ae23/0'], ['fuga'], ['ponte/2'], ['salita'], ['y-alto/4']]:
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
