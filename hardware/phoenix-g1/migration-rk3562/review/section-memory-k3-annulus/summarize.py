"""Package deterministic CAD evidence, normalization of Gerber/Excellon affects dates only."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import zipfile

root=Path(sys.argv[1])
here=Path(__file__).resolve().parent
review=here.parent
dest=root/'delivery'
dest.mkdir(exist_ok=True)
def read(p):
    return json.loads(p.read_bytes())
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,data):
    p.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')

def inventory(path):
    groups=read(path)['groups']
    return {name:Counter((r['net'],tuple(sorted(tuple(sorted(e['physical_pads'])) for e in r['endpoints']))) for r in rows) for name,rows in groups.items()}

actual=inventory(root/'inventory.json')
assert actual==inventory(review/'section-memory-f3-margin/evidence/parent-inventory.json')
parent=root/'phy-joint.kicad_pcb'
group_nets={}
for name,rows in read(root/'inventory.json')['groups'].items():
    group_nets[name]=dict(Counter(r['net'] for r in rows))
assert sum(sum(counts.values()) for counts in group_nets.values())==95
save(dest/'groups.json',group_nets)

f3=read(root/'verification.json')
assert f3==read(review/'section-memory-f3/verification.json')
save(dest/'f3.json',f3)
processed={}
for v in ('control','k3-470','k3-500'):
    folder=root/v
    data=read(folder/'cam.json')
    archive=dest/(v+'-fabrication.zip')
    with zipfile.ZipFile(archive,'w') as bundle:
        for path in sorted([*(folder/'gerber').glob('*.gbr'),*(folder/'drill').glob('*.drl')]):
            lines=path.read_text().splitlines()
            export='\n'.join(line for line in lines if not line.startswith(('%TF.CreationDate,','G04 Created by KiCad','; DRILL file KiCad','; #@! TF.CreationDate,')))+'\n'
            info=zipfile.ZipInfo(path.name)
            info.compress_type=zipfile.ZIP_DEFLATED
            bundle.writestr(info,export)
    assert len(zipfile.ZipFile(archive).namelist())==8
    processed[v]=dict(board_sha256=digest(folder/'phy-joint.kicad_pcb'),fabrication_zip_sha256=digest(archive),cam=data)
    processed[v]['planes']=read(folder/'planes.json')
    if v=='control':
        continue
    for f in ('delta','reference','topology'):
        processed[v][f]=read(folder/(f+'.json'))
    assert processed[v]['topology']['identical_drc_signatures']==121
    assert processed[v]['topology']['open_joins']==286 and processed[v]['topology']['open_nets']==189
    assert processed[v]['topology']['closed_to_L403_2']==['U2.K3']
    packaged=read(folder/'packaged.json')
    native=read(folder/'drc.json')
    def signature(report):
        return sorted((r['type'],r['severity'],sorted((i['uuid'],i['pos']['x'],i['pos']['y']) for i in r['items'])) for r in report['violations'])
    def open_nets(report):
        return Counter(re.search(r'\[([^]]+)\]',r['items'][0]['description'])[1] for r in report['unconnected_items'])
    assert signature(packaged)==signature(native) and open_nets(packaged)==open_nets(native)
    processed[v]['packaged_reload']=dict(drc=len(signature(packaged)),open_nets=len(open_nets(packaged)),joins=len(packaged['unconnected_items']))
    dif=processed[v]['reference']['isolated_K3_25um']
    surviving=processed[v]['reference']['adopted_25um']['worst_surviving_adopted_um2']
    assert surviving<=1
    assert len([r for r in dif['affected_or_K4'] if r['loss_um2']>1])==4
    assert all(r['net']=='+1V1_LPDDR4' for r in dif['affected_or_K4'] if r['loss_um2']>1)
    assert all(r['loss_um2']<=1 for r in dif['affected_or_K4'] if r['net']=='GND')
    assert all(l['foreign_min']['land_to_copper_um']>=200 for l in data['layers'].values())
    assert digest(folder/'phy-joint.kicad_pcb')==digest(root/(v+'-repeat')/'phy-joint.kicad_pcb')
    assert read(folder/'delta.json')==read(root/(v+'-repeat')/'delta.json')
save(dest/'k3.json',processed)

follow={}
for v in ('f8-rail','f8-ground','f8-ground-E','f8-ground-W','f8-rail-restore','f8-ground-restore',
          'cam-control','f3-k3-control','south-control','trunk','trunk-rev','trunk-restore','trunk-rev-restore'):
    folder=root/v
    follow[v]=dict(board_sha256=digest(folder/'phy-joint.kicad_pcb'),verification=read(folder/'checked.json'))
    for f in ['f8.json','cut-plan.json','rail-plan.json','trunk.json','trunk-cut.json','g8-plan.json','U2.H8-rail-plan.json','restore-plan.json','U2.G8-repair-plan.json','U2.F8-repair-plan.json']:
        if (folder/f).exists():
            follow[v][f]=read(folder/f)
    if v.endswith('-restore'):
        assert follow[v]['board_sha256']==digest(parent)
for v,joins in [('cam-control',285),('f3-k3-control',285),('south-control',284)]:
    result=follow[v]['verification']
    assert result['open_joins']==joins and result['nets']==189 and result['retained_drc']==121
    assert not any(result[k] for k in ['failed_pairs','failed_adjacent','split_original_groups','added_drc','lost_drc'])
save(dest/'followup.json',follow)
for f in ('north','south','wide','back','f8-paths','rail-window','trunk-search','tips'):
    shutil.copyfile(root/(f+'.json'),dest/(f+'.json'))
# Preserve the coordinates used to identify the archived signatures. Opening
# markers can use different endpoints in an unchanged physical island.
sig=sorted((r['type'],r['severity'],sorted((i['uuid'],i['pos']['x'],i['pos']['y']) for i in r['items']))
           for r in read(root/'baseline-fresh.json')['violations'])
save(dest/'drc-signatures.json',sig)
save(dest/'board-hashes.json', {v:digest(root/v/'phy-joint.kicad_pcb') for v in
    ['.','F3','F3-repeat','F3-fine','control','k3-registered','k3-470','k3-500','k3-470-repeat','k3-500-repeat',*follow]})
