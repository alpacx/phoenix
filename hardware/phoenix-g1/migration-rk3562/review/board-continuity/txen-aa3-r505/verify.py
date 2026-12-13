"""Reopen both designs, compare pad partitions, DRC, and the USB selector overlay."""
from check_c1643_banco import *
from drc_objects import details
from check_board import signature

stage='txen-aa3-r505'
src=ROOT/'txd1-r502-phy'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-182-c510a797.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='cc5131de7a5386a6d22b17b466f621fe0fb5007bc113856478f25c187a8a0db6'
assert parent['sha256']==sha(src)
assert str((P/parent['board']).resolve())==str(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
assert prior['sha256']==sha(src)
join=[['U1.AA3','R505.1']]
net='ETH_TXEN'
controls=[['C1644.1','U4.3'], ['C1644.1','U1.1G1'],['C1644.2','U4.69'],['C1617.1','L402.2'],
          ['C1617.2','U4.69'],['C1622.2','C1617.2'],['U1.1N1','C1644.2'],['U1.1N1','U1.1P1'],
          ['U1.L3','J3.28'],['U1.L3','U8101.6'],['U1.L3','R8102.1'],['TP8.1','C1603.1'],
          ['TP8.1','U1.1H6'],['U1.N3','U21.3'],['U1.N3','R1812.1'],['U1.AB3','R503.1']]
def pads(br):
    return {uid(o):(o.GetParentFootprint().GetReference(),o.GetNumber(),o.GetNetname()) for o in br.GetPads()}
assert pads(a)==pads(b)
before,after=islands(a),islands(b)
assert after==with_joins(before,a,join)
bank=prior['bank_controls'][:]
for pair in controls:
    if pair not in bank:bank.append(pair)
previous=parent['verified_pairs']
pairs=previous+join
local=prior['local_controls']
assert native_pairs(a,previous+local+bank)==len(previous+local+bank)
checks=pairs+local+bank
assert native_pairs(b,checks)==len(checks)
# Removing the through via in memory must restore all original partitions.
test=load(dst)
cut,=[t for t in test.GetTracks() if t.GetNetname()==net and isinstance(t,pcb.PCB_VIA)]
cut_id=uid(cut)
test.Delete(cut)
test.BuildConnectivity()
assert islands(test)==before
old=read(src.parent/'drc.json')
result=drc(dst)
changes=delta(old,result)['violations']
assert len(old['violations'])==len(result['violations'])==121
assert Counter(map(signature,old['violations']))==Counter(map(signature,result['violations']))
assert not changes['added'] and not changes['removed']
assert len(old['unconnected_items'])==parent['remaining_minimum_joins'] and len(result['unconnected_items'])==parent['remaining_minimum_joins']-len(join)
counts=counts_by_net(markers(result,'unconnected_items'))
assert counts+Counter({net:1})==counts_by_net(markers(old,'unconnected_items'))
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
    only_declared_island_merge=True,violations=changes,previous_pairs=len(previous),
    checks=len(checks),touched_controls=controls,parent_manifest_sha256=sha(P/parent_name),
    partitions=[len(before),len(after)],pads_checked=len(pads(b)),restored_by_cut=cut_id,
    settings_checked=list(SETTINGS),fp_lib_sha256=sha(dst.parent/'fp-lib-table'))
for nm,value in [('drc',result),('drc-delta',dict(delta(old,result),preserved=details(markers(old,'violations')))),('verifica',v)]:
    save(dst.parent/(nm+'.json'),value)
save(dst.parent/'selector.json',dict(sha256=sha(overlay),layout_pairs=len(pairs),selector_pairs=4,
    remaining_joins=sum(counts.values()),signatures=len(usb['violations']),local_checks=len(local+bank),
    entries=[['U14.2','R1104.2'],['U14.2','R1105.2'],['U6.26','R1104.1'],['U14.3','R1105.1']]))
base='../../review/board-continuity/'+stage+'/'
m=dict(parent,board=base+NAME,drc=base+'drc.json',verification=base+'verifica.json',usb_verification=base+'selector.json',sha256=sha(dst),parent_checkpoint=parent_name,parent_sha256=sha(src),immediate_parent_sha256=sha(src),parent_remaining_minimum_joins=parent['remaining_minimum_joins'],closed_joins=join,verified_pairs=pairs,remaining_minimum_joins=sum(counts.values()),open_nets=len(counts))
m['drc_counts']=dict(Counter(i['type'] for i in result['violations']))
m.pop('replay_bundle',None)
save(dst.parent/'manifest.json',m)
print(stage,sha(dst),len(pairs),len(checks),len(before),len(after),sum(counts.values()),len(counts))
