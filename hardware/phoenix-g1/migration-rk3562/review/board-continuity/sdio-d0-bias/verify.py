"""Check the sole pad-group merge, differential DRC, selector overlay and geometry."""
from check_c1643_banco import *

stage='sdio-d0-bias'
src=ROOT/'sdio-cmd-soc'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-192-d5a4d2eb.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='e1634c19964b35ef629e2fb7328844e0ef1a96cb6b06a4877c635a9816593856'
assert parent['sha256']==sha(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
join=[['U25.18', 'R2010.1']]
assert islands(b)==with_joins(islands(a),a,join)
pairs=parent['verified_pairs']+join
bank=prior['bank_controls'][:]
controls=[['R2010.2', 'U4.55'],
 ['R2012.2', 'U4.55'],
 ['R2013.2', 'U4.55'],
 ['TP6.1', 'U4.55'],
 ['R2011.1', 'U25.19'],
 ['R512.2', 'U5.27'],
 ['R522.1', 'U5.27'],
 ['R522.2', 'U4.69'],
 ['R523.2', 'U4.69'],
 ['R511.2', 'U5.26'],
 ['R523.1', 'U5.26'],
 ['C519.2', 'U4.69'],
 ['U25.20', 'U4.69'],
 ['U25.21', 'L2001.1'],
 ['U25.23', 'L2001.2'],
 ['L2001.2', 'C2003.1'],
 ['C2003.2', 'U4.69'],
 ['U5.28', 'C517.1'],
 ['U5.29', 'C519.1'],
 ['U5.21', 'L501.2'],
 ['C522.1', 'L501.2'],
 ['TP3.1', 'U26.11'],
 ['R1507.2', 'C411.1']]
for pair in controls:
    if pair not in bank:bank.append(pair)
assert native_pairs(a,controls)==len(controls)
checks=pairs+prior['local_controls']+bank
assert native_pairs(b,checks)==len(checks)
old=read(src.parent/'drc.json')
result=drc(dst)
changes=delta(old,result)['violations']
assert len(old["violations"])==len(result["violations"])==121
assert not changes["added"] and not changes["removed"]
assert len(old["unconnected_items"])==parent["remaining_minimum_joins"] and len(result["unconnected_items"])==parent["remaining_minimum_joins"]-len(join)
counts=counts_by_net(markers(result,'unconnected_items'))
assert counts+Counter({'WIFI_D0': 1})==counts_by_net(markers(old,"unconnected_items"))
assert all(old[k]==result[k] for k in SETTINGS)
overlay=ROOT/'overlay'/NAME
write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,S/NAME,dst,overlay)
check_connectivity(load(overlay),checks)
same_report(result,drc(overlay))
for path in (src,dst,overlay):
 assert sha(path.with_suffix('.kicad_pro'))==parent['project_sha256']
 assert sha(path.with_suffix('.kicad_dru'))==parent['rules_sha256']
 assert sha(path.parent/'fp-lib-table')==sha(src.parent/'fp-lib-table')
v=dict(sha256=sha(dst),parent_sha256=sha(src),opens=sum(counts.values()),open_nets=len(counts),
    layout_pairs=len(pairs),local_controls=prior['local_controls'],bank_controls=bank,
    closed=join,only_declared_island_merge=True,violations=changes,previous_pairs=len(parent['verified_pairs']), checks=len(checks),touched_controls=controls,parent_manifest_sha256=sha(P/parent_name))
for nm,value in [('drc',result),('drc-delta',delta(old,result)),('verifica',v)]:
 save(dst.parent/(nm+'.json'),value)
save(dst.parent/'selector.json',dict(sha256=sha(overlay),layout_pairs=len(pairs),selector_pairs=4,remaining_joins=sum(counts.values()),signatures=len(result['violations'])))
base='../../review/board-continuity/'+stage+'/'
m=dict(parent,board=base+NAME,drc=base+'drc.json',verification=base+'verifica.json',usb_verification=base+'selector.json',sha256=sha(dst),parent_checkpoint=parent_name,parent_sha256=sha(src),immediate_parent_sha256=sha(src),parent_remaining_minimum_joins=parent['remaining_minimum_joins'],closed_joins=join,verified_pairs=pairs,remaining_minimum_joins=sum(counts.values()),open_nets=len(counts))
m["drc_counts"]=dict(Counter(i["type"] for i in result["violations"]))
m.pop('replay_bundle',None)
save(dst.parent/'manifest.json',m)
