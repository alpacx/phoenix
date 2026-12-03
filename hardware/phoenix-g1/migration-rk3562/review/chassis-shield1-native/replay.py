"""Replay the privately studied SHIELD1 trace with optional centered launches."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb
from drc_regression import signatures
from make_join_checkpoint import copper, pad_of
from rebuild_eth_rxd2_local import CLI, identifier, open_counts, verify_pairs
from rebuild_eth_rxd2_strap import ground, polygon, linked

base,search,dest=(Path(p).resolve() for p in sys.argv[1:4])
mode=sys.argv[4]
assert mode in ('edge','center')
source=base/'phy-joint.kicad_pcb'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='caa47a4070fc4df3a657b366643086547f7de85ae94e68b13e292a3d28040ffc'
route=json.loads(search.read_text())['shield1_read_only_study']['screen']['shield-fine-.2']
assert route['result']=='path' and route['vias']==[] and route['width']==.2
dest.mkdir(parents=True,exist_ok=True)
target=dest/source.name
assert not target.exists()
for sidecar in ('phy-joint.kicad_pcb','phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table'):
    shutil.copyfile(base/sidecar,dest/sidecar)
old=pcb.LoadBoard(str(source))
board=pcb.LoadBoard(str(target))
assert not linked(old,'J2.P10','J2.SHIELD1')
layer=pcb.B_Cu
def vector(xy):
    return pcb.VECTOR2I(*(pcb.FromMM(value) for value in xy))
segments=[(vector(a),vector(b)) for _,a,b in route['segments']]
ends=('J2.P10','J2.SHIELD1')
if mode=='center':
    segments=[(pad_of(board,ends[0]).GetPosition(),segments[0][0]),*segments,
              (segments[-1][1],pad_of(board,ends[1]).GetPosition())]
ids=set()
for i,(a,b) in enumerate(segments):
    line=pcb.PCB_TRACK(board)
    line.SetLayer(layer)
    line.SetWidth(200000)
    line.SetStart(a)
    line.SetEnd(b)
    line.SetNetCode(board.GetNetcodeFromNetname('CHASSIS'))
    line.SetUuid(pcb.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,f'phoenix-shield1-{mode}-{i}'))))
    ids.add(identifier(line))
    board.Add(line)
pcb.ZONE_FILLER(board).Fill(board.Zones())
pcb.SaveBoard(str(target),board)
new=pcb.LoadBoard(str(target))
original,modified=map(copper,(old,new))
assert set(modified)-set(original)==ids
assert all(modified.get(k)==v for k,v in original.items())
pair_data=json.loads((base/'checkpoint.json').read_text())
verify_pairs(new,pair_data['verified_pairs']+[ends])
drc=dest/'drc.json'
subprocess.run([CLI,'pcb','drc','--format','json','-o',str(drc),str(target)],check=True,capture_output=True)
before=json.loads((base/'drc.json').read_text())
after=json.loads(drc.read_text())
introduced=signatures(after)-signatures(before)
foil=pcb.SHAPE_POLY_SET()
new_tracks=[t for t in new.GetTracks() if identifier(t) in ids]
for item in new_tracks:
    foil.BooleanAdd(polygon(item,layer,pcb.ERROR_OUTSIDE))
planes={}
for plane in (pcb.In1_Cu,pcb.In4_Cu):
    a,b=ground(old,plane),ground(new,plane)
    loss,gain=pcb.SHAPE_POLY_SET(a),pcb.SHAPE_POLY_SET(b)
    loss.BooleanSubtract(b)
    gain.BooleanSubtract(a)
    shadow=pcb.SHAPE_POLY_SET(foil)
    shadow.BooleanIntersection(b)
    planes[new.GetLayerName(plane)]=dict(lost_mm2=loss.Area()/1e12,gained_mm2=gain.Area()/1e12,
                                       projection_mm2=shadow.Area()/1e12)
def margin(item):
    other=item.GetEffectiveShape(layer)
    shapes=[t.GetEffectiveShape(layer) for t in new_tracks]
    if not any(shape.Collide(other,400000) for shape in shapes):
        return None
    low,high=0,400000
    while low<high:
        limit=(low+high)//2
        if any(shape.Collide(other,limit) for shape in shapes):
            high=limit
        else:
            low=limit+1
    return low/1e6
contacts={}
for ref in ends:
    pad=pad_of(new,ref)
    contact=polygon(pad,layer,pcb.ERROR_INSIDE)
    drill=pcb.PCB_VIA(new)
    drill.SetWidth(pad.GetDrillSizeX())
    drill.SetDrill(0)
    drill.SetPosition(pad.GetPosition())
    contact.BooleanSubtract(polygon(drill,layer,pcb.ERROR_OUTSIDE))
    contact.BooleanIntersection(foil)
    contacts[ref]=contact.Area()/1e12
closest=[]
near=foil.BBox()
near.Inflate(400000)
for item in [*new.GetTracks(),*(p for f in new.GetFootprints() for p in f.Pads())]:
    if item.GetNetname()=='CHASSIS' or not item.IsOnLayer(layer) or not item.GetBoundingBox().Intersects(near):
        continue
    if isinstance(item,pcb.PAD) and not item.FlashLayer(layer):
        continue
    d=margin(item)
    if d is not None:
        closest.append(dict(net=item.GetNetname(),uuid=identifier(item),gap_mm=d))
for item in new_tracks:
    new.Remove(item)
assert not linked(new,*ends)
verify_pairs(new,pair_data['verified_pairs'])
sha=hashlib.sha256(target.read_bytes()).hexdigest()
result=dict(mode=mode,parent_sha256=pair_data['sha256'],sha256=sha,open=len(after['unconnected_items']),
            preserved_pairs=len(pair_data['verified_pairs']),new_pair=list(ends),cut_opens_new_pair=True,
            new_track_count=len(ids),length_mm=sum(pcb.ToMM(t.GetLength()) for t in new_tracks),
            open_removed=dict(open_counts(before)-open_counts(after)),open_added=dict(open_counts(after)-open_counts(before)),
            drc_counts=Counter(v['type'] for v in after['violations']),
            new_drc=[dict(type=v['type'],description=v['description'],items=[i['description'] for i in v['items']])
                     for v in after['violations'] if v['type']!='via_dangling'],
            exact_signatures_unchanged=not introduced and signatures(after)==signatures(before),
            planes=planes,annular_contacts_mm2=contacts,
            closest_copper=sorted(closest,key=lambda x:x['gap_mm'])[:10])
(dest/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
(dest/'checkpoint.json').write_text(json.dumps(dict(board=str(target),sha256=sha,
    remaining_minimum_joins=len(after['unconnected_items']),verified_pairs=pair_data['verified_pairs']+[ends]),indent=2)+'\n')
