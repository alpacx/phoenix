"""Check the sole pad-group merge, differential DRC, selector overlay and geometry."""
from check_c1643_banco import *

stage='sdio-clk-u25'
src=ROOT/'sdio-d3-t26'/NAME
dst=ROOT/stage/NAME
parent_name='layout-auto-185-97b6459b.json'
parent=read(P/parent_name)
assert sha(P/parent_name)=='c8dad1a9aa25ac24bd73878c9930389d2e43f894bf767de0c87eecffcbd686d4'
assert parent['sha256']==sha(src)
a,b=load(src),load(dst)
prior=read(src.parent/'verifica.json')
join=[['U1.U25', 'U25.17']]
assert islands(b)==with_joins(islands(a),a,join)
pairs=parent['verified_pairs']+join
bank=prior['bank_controls'][:]
controls=[['U1.T27', 'R2014.1'],
 ['U1.T27', 'U25.16'],
 ['U1.V25', 'U25.19'],
 ['U1.V26', 'U25.13'],
 ['U25.18', 'R2010.1'],
 ['R2010.2', 'U4.55'],
 ['R2011.1', 'U25.19'],
 ['R2011.2', 'U4.55'],
 ['R2014.2', 'U4.55'],
 ['U25.14', 'R2012.1'],
 ['U25.15', 'R2013.1'],
 ['U25.20', 'U4.69'],
 ['U25.21', 'L2001.1'],
 ['U25.22', 'U4.55'],
 ['U25.23', 'L2001.2'],
 ['C2003.1', 'U25.23'],
 ['C2006.1', 'U4.55'],
 ['C2006.2', 'U4.69'],
 ['Y2001.2', 'U4.69'],
 ['Y2001.3', 'R2003.1'],
 ['C1639.1', 'U4.55'],
 ['C1639.2', 'U4.69'],
 ['C1681.1', 'U1.1M15'],
 ['C1681.2', 'U4.69'],
 ['U1.AF16', 'J3.24'],
 ['U1.AF16', 'R2102.1'],
 ['U1.AE16', 'J3.31'],
 ['U1.AG17', 'J3.34'],
 ['FB2001.1', 'U26.14'],
 ['L2201.2', 'FB2001.1'],
 ['C2204.1', 'FB2001.1'],
 ['FB2001.2', 'U25.9'],
 ['C2001.1', 'U25.9'],
 ['C2002.1', 'U25.9'],
 ['U10.C4', 'U4.69'],
 ['C1001.1', 'U26.11'],
 ['C1001.1', 'U10.E1'],
 ['C1001.2', 'U4.69'],
 ['R530.1', 'U4.55'],
 ['R530.2', 'U5.28'],
 ['R530.2', 'U5.29'],
 ['C515.1', 'U5.28'],
 ['C515.2', 'U4.69'],
 ['C517.1', 'U5.28'],
 ['C517.2', 'U4.69'],
 ['C519.1', 'U5.28'],
 ['U5.30', 'L501.1'],
 ['U5.32', 'R527.1'],
 ['U5.23', 'R524.1'],
 ['U5.27', 'R512.2'],
 ['U5.26', 'R511.2'],
 ['U5.25', 'R507.2'],
 ['Y2001.4', 'U4.55'],
 ['Y2001.1', 'U4.55'],
 ['R2003.2', 'U25.24'],
 ['C1612.1', 'C1614.1'],
 ['C1612.1', 'C1610.1'],
 ['C1612.1', 'C1611.1'],
 ['C1612.2', 'U4.69'],
 ['U25.26', 'U4.69'],
 ['C1001.1', 'U10.E2'],
 ['C515.1', 'U5.29'],
 ['C519.1', 'U5.29'],
 ['R516.1', 'U5.12'],
 ['R524.2', 'U4.69'],
 ['R509.2', 'U5.23'],
 ['R510.2', 'U5.22'],
 ['R508.2', 'U5.24'],
 ['U1.U26', 'U25.18'],
 ['U1.U26', 'R2010.1'],
 ['C2005.1', 'U4.55'],
 ['C2005.2', 'U4.69'],
 ['C1628.1', 'U4.55'],
 ['C1628.2', 'U4.69'],
 ['C1614.2', 'U4.69'],
 ['J2001.2', 'U4.69'],
 ['J2001.3', 'U4.69'],
 ['U25.27', 'U4.69'],
 ['U25.28', 'U4.69'],
 ['U25.29', 'U4.69'],
 ['U10.B1', 'R415.1'],
 ['U10.B1', 'R417.2'],
 ['C1002.1', 'U10.E1'],
 ['C1002.2', 'U4.69'],
 ['R516.1', 'C501.1'],
 ['R516.1', 'R515.2'],
 ['R516.2', 'U4.69'],
 ['U5.12', 'R515.2'],
 ['U1.T26', 'U25.15'],
 ['U1.T26', 'R2013.1'],
 ['U1.V25', 'R2011.1'],
 ['R1602.2', 'U1.1M15'],
 ['R1602.2', 'C1682.1'],
 ['C1682.2', 'U4.69'],
 ['R1602.1', 'U1.1K15'],
 ['U1.AG19', 'J3.32'],
 ['C1606.1', 'U1.1G8'],
 ['C1606.2', 'U4.69'],
 ['C1625.1', 'R1002.1'],
 ['C1625.2', 'U4.69'],
 ['R1002.1', 'R417.1'],
 ['R1002.2', 'U10.A2'],
 ['U10.A4', 'R1001.2'],
 ['C1020.2', 'U10.A4'],
 ['C1020.1', 'R1001.1'],
 ['C1020.1', 'L1001.2'],
 ['C1012.1', 'R1001.1'],
 ['C1011.1', 'C1012.1'],
 ['C411.1', 'U16.2'],
 ['R1103.1', 'TP9.1'],
 ['R412.2', 'TP9.1'],
 ['L403.2', 'R1503.2'],
 ['L403.2', 'U4.26'],
 ['TP7.1', 'C1662.1'],
 ['U1.AG17', 'R2103.1']]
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
assert counts+Counter({'WIFI_CLK': 1})==counts_by_net(markers(old,"unconnected_items"))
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
