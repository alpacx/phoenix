"""Replay P10 and the C2008 bypass on PHY_CFG_EXT with no PWR/VBUS changes."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

from make_join_checkpoint import copper, pad_of
from pcb_preservation import verify_preservation
from rebuild_eth_rxd2_local import CLI, identifier, open_counts, verify_pairs
from rebuild_eth_rxd2_strap import ground, linked, polygon

checkpoint,evidence,dest=(Path(p).resolve() for p in sys.argv[1:4])
parent=json.loads(checkpoint.read_text())
source=checkpoint.parent/parent['board']
sha=lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(source)==parent['sha256']=='dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0'
route=json.loads(evidence.read_text())['route_trials']['B-.225-east']
assert route['result']=='path' and route['vias']==[] and route['width']==.2
dest.mkdir(parents=True,exist_ok=True)
target=dest/source.name
assert not target.exists()
for path in (source,source.with_suffix('.kicad_pro'),source.with_suffix('.kicad_dru')):
    shutil.copyfile(path,dest/path.name)
(dest/'fp-lib-table').write_text((source.parent/'fp-lib-table').read_text()
                                    .replace('${KIPRJMOD}',str(source.parent)))
old=pcb.LoadBoard(str(source))
board=pcb.LoadBoard(str(target))
groups={}
def add_chain(name,layer,width,ends,ids):
    group=set()
    for (a,b),uid in zip(ends,ids):
        t=pcb.PCB_TRACK(board)
        t.SetLayer(layer)
        t.SetWidth(pcb.FromMM(width))
        t.SetStart(a)
        t.SetEnd(b)
        t.SetNetCode(board.GetNetcodeFromNetname('CHASSIS'))
        t.SetUuid(pcb.KIID(uid))
        group.add(identifier(t))
        board.Add(t)
    groups[name]=group

def vec(xy):
    return pcb.VECTOR2I(*(pcb.FromMM(value) for value in xy))
def point(ref):
    return pad_of(board,'J2.'+ref).GetPosition()
add_chain('SHIELD0',pcb.F_Cu,.4,[(point('P10'),point('SHIELD0'))],
          ['6bc68fe4-e283-54a9-b34f-20f3f3868d60'])
steps=[(vec(a),vec(b)) for _,a,b in route['segments']]
steps=[(point('P10'),steps[0][0]),*steps,(steps[-1][1],point('SHIELD1'))]
add_chain('SHIELD1',pcb.B_Cu,.2,steps,
          [str(uuid.uuid5(uuid.NAMESPACE_URL,f'phoenix-shield1-center-{i}')) for i in range(len(steps))])
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(target),board)
combined=pcb.LoadBoard(str(target))
before,after=map(copper,(old,combined))
assert set(after)-set(before)==groups['SHIELD0']|groups['SHIELD1']
assert all(after[uid]==value for uid,value in before.items())
preservation=verify_preservation(old,combined)
pairs=[*parent['verified_pairs'],*([f'J2.{pad}','J2.P10'] for pad in groups)]
verify_pairs(combined,pairs)
drc=dest/'drc.json'
subprocess.run([CLI,'pcb','drc','--format','json','-o',str(drc),str(target)],check=True,capture_output=True)
native=json.loads(drc.read_text())
baseline=json.loads((checkpoint.parent/parent['drc']).read_text())
def signatures(data):
    return Counter((v['type'],v['severity'],tuple(sorted(
        (i['uuid'],i['pos']['x'],i['pos']['y']) for i in v['items']))) for v in data['violations'])
assert signatures(native)==signatures(baseline)
assert open_counts(baseline)-open_counts(native)=={'CHASSIS':2}
assert not open_counts(native)-open_counts(baseline)
planes={}
for plane in (pcb.In1_Cu,pcb.In4_Cu):
    a,b=ground(old,plane),ground(combined,plane)
    loss,gain=pcb.SHAPE_POLY_SET(a),pcb.SHAPE_POLY_SET(b)
    loss.BooleanSubtract(b)
    gain.BooleanSubtract(a)
    assert not loss.Area() and not gain.Area()
    data={}
    for name,ids in groups.items():
        foil=pcb.SHAPE_POLY_SET()
        for t in combined.GetTracks():
            if identifier(t) in ids:
                foil.BooleanAdd(polygon(t,t.GetLayer(),pcb.ERROR_OUTSIDE))
        foil.BooleanIntersection(b)
        data[name]=foil.Area()/1e12
    planes[combined.GetLayerName(plane)]=dict(delta_mm2=0,projections_mm2=data)
cuts={}
for endpoint,ids in groups.items():
    trial=pcb.LoadBoard(str(target))
    removed=[t for t in trial.GetTracks() if identifier(t) in ids]
    for t in removed:
        trial.Remove(t)
    assert not linked(trial,'J2.P10',f'J2.{endpoint}')
    other=next(name for name in groups if name!=endpoint)
    assert linked(trial,'J2.P10',f'J2.{other}')
    verify_pairs(trial,parent['verified_pairs'])
    cuts[endpoint]=dict(removed=len(ids),branch_reopened=True,other_branch_preserved=True,
                        inherited_pairs_preserved=len(parent['verified_pairs']))
result=dict(source_sha256=parent['sha256'],sha256=sha(target),native_drc_per_signature=True,
            drc_counts=Counter(v['type'] for v in native['violations']),
            open_joins=len(native['unconnected_items']),open_nets=len(open_counts(native)),
            retained_copper=len(before),added_copper={n:len(v) for n,v in groups.items()},
            pairs=len(pairs),preservation=preservation,planes=planes,cuts=cuts)
(dest/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
(dest/'checkpoint.json').write_text(json.dumps(dict(board=str(target),sha256=sha(target),
    remaining_minimum_joins=len(native['unconnected_items']),verified_pairs=pairs),indent=2)+'\n')
