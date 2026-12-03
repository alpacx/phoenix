"""Transplant the exact VBUS shoulder copper delta onto the PWR/P10 replay."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pcbnew as pcb

from drc_regression import signatures
from make_join_checkpoint import copper, pad_of
from pcb_preservation import verify_preservation
from rebuild_eth_rxd2_local import CLI, identifier, open_counts, verify_pairs
from rebuild_eth_rxd2_strap import ground, polygon

base_dir, reference, variant, dest = (Path(s).resolve() for s in sys.argv[1:5])
baseline=json.loads(reference.read_text())
usb=json.loads(variant.read_text())
board_path=base_dir/'phy-joint.kicad_pcb'
source=reference.parent/baseline['board']
usb_source=variant.parent/usb['board']

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

assert digest(board_path)=='bc82ae7c8a7e1eaf1f3f5a8aaf45696667bc45ef45b171aa716316d860db6e78'
assert digest(source)==baseline['sha256']==usb['parent_sha256']
assert digest(usb_source)==usb['sha256']=='94de18ae1486a50e8cc37344a18ae46bf847712bbb700d60c3c44b952598f6d9'
dest.mkdir(exist_ok=True,parents=True)
target=dest/board_path.name
assert not target.exists()
for sidecar in ('phy-joint.kicad_pcb','phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table'):
    shutil.copyfile(base_dir/sidecar,dest/sidecar)
prior, donor, board = map(lambda path: pcb.LoadBoard(str(path)),(source,usb_source,target))
canonical, widened, before = map(copper,(prior,donor,board))
removed={uid for uid,value in canonical.items() if widened.get(uid)!=value}
added={uid for uid,value in widened.items() if canonical.get(uid)!=value}
assert len(removed)==3 and len(added)==4
assert all(before[uid]==canonical[uid] for uid in removed)
assert not ((added-removed)&before.keys())
stash=[t for t in board.GetTracks() if identifier(t) in removed]
for track in stash:
    board.Remove(track)
for uid in sorted(added):
    kind,net,layer,start,end,width=widened[uid]
    assert kind=='track' and layer==pcb.F_Cu and net in ('VBUS_RAW','VBUS_PROTECTED')
    track=pcb.PCB_TRACK(board)
    track.SetNetCode(board.GetNetcodeFromNetname(net))
    track.SetLayer(layer)
    track.SetStart(pcb.VECTOR2I(*start))
    track.SetEnd(pcb.VECTOR2I(*end))
    track.SetWidth(width)
    track.SetUuid(pcb.KIID(uid))
    board.Add(track)
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(target),board)
combined=pcb.LoadBoard(str(target))
pre=pcb.LoadBoard(str(board_path))
snapshot=copper(combined)
assert snapshot=={**{uid:v for uid,v in before.items() if uid not in removed},
                  **{uid:widened[uid] for uid in added}}
preservation=verify_preservation(pre,combined,replaced_copper=removed)
base_checkpoint=json.loads((base_dir/'checkpoint.json').read_text())
pairs=base_checkpoint['verified_pairs']
assert len(pairs)==919
verify_pairs(combined,pairs)
rebuilt=dest/'drc.json'
subprocess.run([CLI,'pcb','drc','--format','json','-o',str(rebuilt),str(target)],check=True,capture_output=True)
native=json.loads(rebuilt.read_text())
base_drc=json.loads((base_dir/'drc.json').read_text())
assert signatures(native)==signatures(base_drc) and open_counts(native)==open_counts(base_drc)
plane={}
for layer in (pcb.In1_Cu,pcb.In4_Cu):
    old,new=ground(pre,layer),ground(combined,layer)
    lost,gained=pcb.SHAPE_POLY_SET(old),pcb.SHAPE_POLY_SET(new)
    lost.BooleanSubtract(new)
    gained.BooleanSubtract(old)
    assert not (lost.Area() or gained.Area())
    plane[board.GetLayerName(layer)]={'lost_mm2':0,'gained_mm2':0}

def missing(board,pads):
    board.BuildConnectivity()
    group={identifier(item) for item in board.GetConnectivity().GetConnectedItems(pad_of(board,pads[0]))}
    return sorted(p for p in pads[1:] if identifier(pad_of(board,p)) not in group)

shoulder=json.loads((variant.parent/usb['verification']).read_text())
cut_out=[]
core=[['U4.44','C414.1'],['J2.P10','J2.SHIELD0']]
for item in shoulder['segments']:
    uuid=item['uuid']
    net=item['net']
    cut_results={}
    tests={'primary_segment_cut':{uuid}}
    if item.get('u15_neck_width_mm'):
        tests['detached_from_source']={uid for uid in added if uid not in removed}|{uuid}
    for key,ids in tests.items():
        trial=pcb.LoadBoard(str(target))
        objects=[t for t in trial.GetTracks() if identifier(t) in ids]
        assert len(objects)==len(ids)
        for t in objects:
            trial.Remove(t)
        expected=item['cut'][key]
        cut_missing=missing(trial,expected['pads'])
        assert cut_missing==expected['missing']
        assert not missing(trial,item['cut']['retained_target_bank']['pads'])
        verify_pairs(trial,core)
        cut_results[key]=dict(removed=sorted(ids),missing_targets=cut_missing,
                              intact_local_power_and_chassis=True)
    cut_out.append(dict(net=net,uuid=uuid,results=cut_results))
foil=pcb.SHAPE_POLY_SET()
for t in combined.GetTracks():
    if identifier(t) in added and t.GetNetname()=='VBUS_PROTECTED' and (
            t.GetStart().x<6000000 and t.GetEnd().x<6000000):
        foil.BooleanAdd(polygon(t,pcb.F_Cu,pcb.ERROR_OUTSIDE))
area=foil.Area()
foil.BooleanSubtract(ground(combined,pcb.In1_Cu))
hash_value=digest(target)
result=dict(hash_base=digest(board_path),hash_vbus=digest(usb_source),hash_composition=hash_value,
            removed_and_replaced=sorted(removed),added_or_replaced=sorted(added),preservation=preservation,
            drc_counts=Counter(item['type'] for item in native['violations']),
            open_joins=len(native['unconnected_items']),open_nets=len(open_counts(native)),pairs=len(pairs),
            plane_delta=plane,shoulder_copper_mm2=area/1e12,shoulder_without_in1_mm2=foil.Area()/1e12,
            cuts=cut_out)
(dest/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
(dest/'checkpoint.json').write_text(json.dumps(dict(board=str(target),sha256=hash_value,
                    verified_pairs=pairs,remaining_minimum_joins=len(native['unconnected_items'])),indent=2)+'\n')
