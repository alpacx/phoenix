"""Compose only the P10 segment into a private copy of the PWR checkpoint."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import shutil

import pcbnew as pcb

from drc_regression import signatures
from make_join_checkpoint import copper
from rebuild_eth_rxd2_local import CLI, identifier, open_counts, verify_pairs
from rebuild_eth_rxd2_strap import linked, ground, polygon

checkpoint, adopted, scratch = map(lambda value: Path(value).resolve(),sys.argv[1:4])
parent = json.loads(checkpoint.read_text())
baseline = json.loads(adopted.read_text())
source = checkpoint.parent / parent['board']
original = adopted.parent / baseline['board']
source_sha = '1afb68a2c683cd364cc7046079fc671257d8911779725a60b1c1ac4c3c24de1b'
uid = '6bc68fe4-e283-54a9-b34f-20f3f3868d60'
p10 = ['J2.P10','J2.SHIELD0']
bypass = ['U4.44','C414.1']

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

assert digest(source)==parent['sha256']==source_sha
assert digest(original)==baseline['sha256']==parent['parent_sha256']
assert set(map(tuple,parent['verified_pairs']))=={*map(tuple,baseline['verified_pairs']),tuple(bypass)}
scratch.mkdir(parents=True,exist_ok=True)
target=scratch/source.name
assert not target.exists()
for sidecar in (source,source.with_suffix('.kicad_pro'),source.with_suffix('.kicad_dru')):
    shutil.copyfile(sidecar,scratch/sidecar.name)
(scratch/'fp-lib-table').write_text((source.parent/'fp-lib-table').read_text()
                                    .replace('${KIPRJMOD}',str(source.parent)))
board=pcb.LoadBoard(str(target))
unchanged=copper(board)
assert uid not in unchanged
track=pcb.PCB_TRACK(board)
track.SetUuid(pcb.KIID(uid))
track.SetLayer(pcb.F_Cu)
track.SetWidth(400000)
track.SetStart(pcb.VECTOR2I(72350000,14280000))
track.SetEnd(pcb.VECTOR2I(75640000,12260000))
track.SetNetCode(board.GetNetcodeFromNetname('CHASSIS'))
assert track.GetNetCode()>0
board.Add(track)
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(target),board)
combined=pcb.LoadBoard(str(target))
pwr=pcb.LoadBoard(str(source))
head=pcb.LoadBoard(str(original))
new_copper=copper(combined)
assert new_copper.pop(uid)==('track','CHASSIS',pcb.F_Cu,(72350000,14280000),(75640000,12260000),400000)
assert new_copper==unchanged
pairs=[*parent['verified_pairs'],p10]
verify_pairs(combined,pairs)
local=json.loads((checkpoint.parent/parent['verification']).read_text())['local_pairs']
verify_pairs(combined,local)
assert not linked(combined,'J2.P10','J2.SHIELD1')
drc=scratch/'drc.json'
subprocess.run([CLI,'pcb','drc','--format','json','-o',str(drc),str(target)],check=True,capture_output=True)
checks=json.loads(drc.read_text())
old_drc=json.loads((checkpoint.parent/parent['drc']).read_text())
head_drc=json.loads((adopted.parent/baseline['drc']).read_text())
assert signatures(checks)==signatures(old_drc)==signatures(head_drc)
assert open_counts(old_drc)-open_counts(checks)=={'CHASSIS':1}
assert not open_counts(checks)-open_counts(old_drc)
assert open_counts(head_drc)-open_counts(checks)=={'CHASSIS':1,'PMIC_1V8A':1}
assert not open_counts(checks)-open_counts(head_drc)
assert len(checks['unconnected_items'])==287

def delta(before,after):
    loss,gain=pcb.SHAPE_POLY_SET(before),pcb.SHAPE_POLY_SET(after)
    loss.BooleanSubtract(after)
    gain.BooleanSubtract(before)
    return dict(loss_mm2=loss.Area()/1e12,gain_mm2=gain.Area()/1e12)

planes={}
for layer in (pcb.In1_Cu,pcb.In4_Cu):
    reference=ground(combined,layer)
    pwr_delta=delta(ground(pwr,layer),reference)
    baseline_delta=delta(ground(head,layer),reference)
    assert not any(pwr_delta.values()) and not any(baseline_delta.values())
    foil=polygon(track,pcb.F_Cu,pcb.ERROR_OUTSIDE)
    foil.BooleanIntersection(reference)
    planes[board.GetLayerName(layer)]=dict(delta_pwr=pwr_delta,delta_adopted=baseline_delta,
                                           chassis_projection_mm2=foil.Area()/1e12)
saved_track=next(t for t in combined.GetTracks() if identifier(t)==uid)
combined.Remove(saved_track)
assert not linked(combined,*p10)
verify_pairs(combined,parent['verified_pairs']+local)
sha=digest(target)
verify=dict(board=str(target),sha256=sha,remaining_minimum_joins=287,verified_pairs=pairs)
(scratch/'checkpoint.json').write_text(json.dumps(verify,indent=2)+'\n')
result=dict(adopted_sha256=baseline['sha256'],pwr_sha256=source_sha,composition_sha256=sha,
            source_pairs=918,composition_pairs=len(pairs),local_pairs=local,open_joins=287,
            open_nets=len(open_counts(checks)),drc_signatures_unchanged=True,
            drc_counts=Counter(item['type'] for item in checks['violations']),
            plane_audit=planes,cut_preserves_pwr=True,p10_shield1_open=True,
            changed_copper=[uid])
(scratch/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
