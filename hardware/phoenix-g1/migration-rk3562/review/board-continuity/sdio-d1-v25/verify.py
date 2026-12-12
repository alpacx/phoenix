"""Check the sole pad-group merge, differential DRC, selector overlay and geometry."""
from check_c1643_banco import *

stage='sdio-d1-v25'
src=ROOT/'phy-rxd0-dual'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-189-2fcdfda2.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='e539e60f9fd63c607e88f6df7221ffd416e773e5c8c4715ccfbbfb947c201071'
assert parent['sha256']==sha(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
join=[['U1.V25', 'R2011.1']]
assert islands(b)==with_joins(islands(a),a,join)
pairs=parent['verified_pairs']+join
bank=prior['bank_controls'][:]
controls=[['R2011.1', 'U25.19'],
 ['R2011.2', 'U4.55'],
 ['U1.V26', 'U25.13'],
 ['C1639.1', 'U4.55'],
 ['C1639.2', 'U4.69'],
 ['C1628.1', 'U4.55'],
 ['C1628.2', 'U4.69'],
 ['U1.1M14', 'U4.55'],
 ['U1.1M15', 'C1681.1'],
 ['U1.1M15', 'C1682.1'],
 ['U1.1M15', 'R1602.2'],
 ['C1681.2', 'U4.69'],
 ['C1682.2', 'U4.69'],
 ['U1.1K14', 'U1.1M10'],
 ['U1.1K14', 'C1643.1'],
 ['U1.1K14', 'C1634.1'],
 ['U1.1K14', 'R1601.1'],
 ['U1.AF16', 'J3.24'],
 ['U1.AF16', 'R2102.1'],
 ['U1.AE16', 'J3.31'],
 ['U1.AG17', 'J3.34'],
 ['U1.AG17', 'R2103.1'],
 ['U1.T27', 'R2014.1'],
 ['U25.18', 'R2010.1'],
 ['R2012.1', 'U25.14'],
 ['R2013.1', 'U25.15'],
 ['C514.1', 'U5.21'],
 ['C514.1', 'L501.2'],
 ['C514.2', 'U4.69'],
 ['U2.K3', 'U2.B5'],
 ['U2.K3', 'U2.N3'],
 ['U2.K3', 'R201.2']]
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
assert counts+Counter({'WIFI_D1': 1})==counts_by_net(markers(old,"unconnected_items"))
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
