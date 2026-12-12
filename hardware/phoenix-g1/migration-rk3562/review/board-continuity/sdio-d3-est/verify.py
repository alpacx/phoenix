"""Check the sole pad-group merge, differential DRC, selector overlay and geometry."""
from check_c1643_banco import *

stage='sdio-d3-est'
src=ROOT/'mdi1-in3'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-194-0fc70b50.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='e17722fcebac50d69c82609cbfe332e896b47cc62445eb8990c580279f06fd0d'
assert parent['sha256']==sha(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
join=[["U25.15","R2013.1"]]
assert islands(b)==with_joins(islands(a),a,join)
pairs=parent['verified_pairs']+join
bank=prior['bank_controls'][:]
controls=[
 ['R2010.2','U4.55'],['R2012.2','U4.55'],['R2013.2','U4.55'],['U25.14','R2012.1'],
 ['R511.2','U5.26'],['R523.1','U5.26'],['R508.2','U5.24'],['R525.1','U5.24'],
 ['R525.2','U5.29'],['R512.2','U5.27'],['R522.1','U5.27'],['R522.2','U4.69'],
 ['C514.1','U5.21'],['C514.1','L501.2'],['C514.2','U4.69'],['C517.2','U4.69'],['R524.2','U4.69']
]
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
assert len(old["unconnected_items"])==194 and len(result["unconnected_items"])==193
counts=counts_by_net(markers(result,'unconnected_items'))
assert counts+Counter({"WIFI_D3":1})==counts_by_net(markers(old,"unconnected_items"))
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
