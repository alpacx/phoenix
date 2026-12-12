"""Check the sole pad-group merge, differential DRC, selector overlay and geometry."""
from check_c1643_banco import *

stage='sdio-cmd-soc'
src=ROOT/'sdio-d3-est'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-193-1a960f81.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='2164679dcd7bff7b55644441ee9881f93331deb0cb29fc1560143f6330f9b7f7'
assert parent['sha256']==sha(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
join=[['U1.T27', 'R2014.1']]
assert islands(b)==with_joins(islands(a),a,join)
pairs=parent['verified_pairs']+join
bank=prior['bank_controls'][:]
controls=[['R2014.2', 'U4.55'],
 ['Y2001.4', 'U4.55'],
 ['Y2001.1', 'U4.55'],
 ['Y2001.2', 'U4.69'],
 ['Y2001.3', 'R2003.1'],
 ['C2007.1', 'U4.55'],
 ['C2007.2', 'U4.69'],
 ['R530.1', 'U4.55'],
 ['R530.2', 'U5.29'],
 ['FB2001.1', 'L2201.2'],
 ['FB2001.2', 'U25.9'],
 ['FB2001.2', 'C2001.1'],
 ['U1.M27', 'U4.69'],
 ['U1.P26', 'U4.69'],
 ['J2001.2', 'U4.69'],
 ['C1614.2', 'U4.69'],
 ['U2.A4', 'L403.2'],
 ['U1.M25', 'R8004.1'],
 ['U1.V26', 'U25.13'],
 ['R2011.1', 'U25.19']]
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
assert counts+Counter({'WIFI_CMD': 1})==counts_by_net(markers(old,"unconnected_items"))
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
