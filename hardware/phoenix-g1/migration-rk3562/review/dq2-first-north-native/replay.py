"""Replay the three DDR launch variants against the adopted PCB in a private folder."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import uuid

import pcbnew as pcb

from check_changed_via_returns import compare
from drc_regression import signatures
from make_join_checkpoint import copper, pad_of
from rebuild_eth_rxd2_local import CLI, identifier, open_counts
from rebuild_eth_rxd2_strap import ground, polygon

checkpoint, source, directory = (Path(arg).resolve() for arg in sys.argv[1:4])
parent = json.loads(checkpoint.read_text())
seed = checkpoint.parent / parent['board']
search = json.loads((source / 'dq2-first-north.json').read_text())
prior = json.loads((source / 'dq1-u1-fanout-restore.json').read_text())
assert hashlib.sha256(seed.read_bytes()).hexdigest() == search['board_sha256'] == parent['sha256']
assert hashlib.sha256((source / 'dq1-u1-fanout-restore.json').read_bytes()).hexdigest() == search['source_report_sha256']
old = pcb.LoadBoard(str(seed))
baseline = json.loads((checkpoint.parent / parent['drc']).read_text())
landings = prior['dq2_and_dm_existing_front_fanouts']
exp_uuid = search['exp_uuid']
removed_ids = {exp_uuid, *(row['stub_uuid'] for row in landings.values()),
               *(row['via_uuid'] for row in landings.values())}
nets = {'LPDDR4_DQ2_A': 'A8', 'LPDDR4_DQ1_A': 'B8', 'LPDDR4_DM0_A': 'B7'}
refs = {pcb.F_Cu: pcb.In1_Cu, pcb.B_Cu: pcb.In4_Cu, pcb.In2_Cu: pcb.In1_Cu, pcb.In3_Cu: pcb.In4_Cu}

def vector(point):
    return pcb.VECTOR2I(*(pcb.FromMM(value) for value in point))

def with_uuid(item, key):
    item.SetUuid(pcb.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, key))))

def pairs_missing(board, pairs):
    board.BuildConnectivity()
    missing = []
    islands = {}
    for first, second in pairs:
        if first not in islands:
            islands[first] = {identifier(item) for item in
                board.GetConnectivity().GetConnectedItems(pad_of(board, first))}
        if identifier(pad_of(board, second)) not in islands[first]:
            missing.append([first,second])
    return missing

def replay(trial, dm):
    name = trial['name']
    run = directory / name
    run.mkdir(parents=True, exist_ok=True)
    for ext in ('.kicad_pro', '.kicad_dru'):
        (run/(seed.stem+ext)).write_bytes(seed.with_suffix(ext).read_bytes())
    (run/'fp-lib-table').write_text((seed.parent/'fp-lib-table').read_text()
                                    .replace('${KIPRJMOD}', str(seed.parent)))
    target = run / seed.name
    target.write_bytes(seed.read_bytes())
    board = pcb.LoadBoard(str(target))
    removed = [item for item in board.GetTracks() if identifier(item) in removed_ids]
    assert len(removed) == len(removed_ids)
    for item in removed:
        board.Remove(item)
    added = set()
    launch_ids = {}

    def add(item, net, key, preserve=None):
        item.SetNetCode(board.GetNetcodeFromNetname(net))
        if preserve:
            item.SetUuid(pcb.KIID(preserve))
        else:
            with_uuid(item, f'{name}/{net}/{key}')
        added.add(identifier(item))
        board.Add(item)

    def tracks(net, route, layer, width):
        for index, (a, b) in enumerate(zip(route, route[1:])):
            segment = pcb.PCB_TRACK(board)
            segment.SetLayer(layer)
            segment.SetStart(vector(a))
            segment.SetEnd(vector(b))
            segment.SetWidth(pcb.FromMM(width))
            add(segment, net, f'track/{layer}/{index}')

    for net, fanout in trial['selected_front_fanouts'].items():
        via = pcb.PCB_VIA(board)
        via.SetViaType(pcb.VIATYPE_THROUGH)
        via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
        via.SetPosition(vector(fanout['via_xy_mm']))
        via.SetWidth(pcb.FromMM(.45))
        via.SetDrill(pcb.FromMM(.20))
        add(via, net, 'via', landings.get(nets[net],{}).get('via_uuid'))
        launch_ids[net] = identifier(via)
        tracks(net, fanout['path_mm'], pcb.F_Cu, .0762)
    tracks('EXP_GPIO1', trial['restoration']['north']['route']['xy_mm'], pcb.In2_Cu, .20)
    tracks('LPDDR4_DM0_A', dm['xy_mm'], pcb.In3_Cu, .20)
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    pcb.SaveBoard(str(target), board)
    new = pcb.LoadBoard(str(target))
    new.BuildConnectivity()
    connected_vias = {
        net: uid in {identifier(x) for x in new.GetConnectivity().GetConnectedItems(pad_of(new,'U1.'+nets[net]))}
        for net, uid in launch_ids.items()
    }
    missing = pairs_missing(new, parent['verified_pairs'])
    old.BuildConnectivity()
    original_exp = next(item for item in old.GetTracks() if identifier(item)==exp_uuid)
    original_exp_group = {identifier(item) for item in old.GetConnectivity().GetConnectedItems(original_exp)}
    new_exp = next(item for item in new.GetTracks() if identifier(item) in added and
                   item.GetNetname()=='EXP_GPIO1')
    new_exp_group = {identifier(item) for item in new.GetConnectivity().GetConnectedItems(new_exp)} | {identifier(new_exp)}
    disconnected_exp = sorted((original_exp_group-removed_ids)-new_exp_group)
    new_exp_tracks = {identifier(item) for item in new.GetTracks()
                      if identifier(item) in added and item.GetNetname()=='EXP_GPIO1'}
    exp_replay = dict(inherited_group_items=len(original_exp_group-removed_ids),
                      disconnected_inherited_items=disconnected_exp,
                      all_new_tracks_connected=new_exp_tracks<=new_exp_group)
    before, after = copper(old), copper(new)
    assert all(after.get(key) == value for key,value in before.items() if key not in removed_ids)
    assert set(after)-set(before) == added-set(before)
    assert len(list(old.GetFootprints())) == len(list(new.GetFootprints()))
    drc_path = run/'drc.json'
    subprocess.run([CLI,'pcb','drc','--format','json','-o',str(drc_path),str(target)],check=True,capture_output=True)
    drc = json.loads(drc_path.read_text())
    baseline_signatures = signatures(baseline)
    introduced = signatures(drc)-baseline_signatures
    lost = {}
    planes = {}
    plane_delta = {}
    for layer in (pcb.In1_Cu,pcb.In4_Cu):
        old_ground, new_ground = ground(old,layer), ground(new,layer)
        loss,gain = pcb.SHAPE_POLY_SET(old_ground),pcb.SHAPE_POLY_SET(new_ground)
        loss.BooleanSubtract(new_ground)
        gain.BooleanSubtract(old_ground)
        lost[layer],planes[layer] = loss,new_ground
        plane_delta[new.GetLayerName(layer)]={'lost_mm2':loss.Area()/1e12,'gained_mm2':gain.Area()/1e12}
    losses = []
    new_refs = []
    for layer, ref in refs.items():
        track_loss = lost[ref]
        box = track_loss.BBox()
        changed_tracks = [t for t in new.GetTracks() if identifier(t) in added and t.GetLayer()==layer
                          and not isinstance(t,pcb.PCB_VIA)]
        for net in sorted({t.GetNetname() for t in changed_tracks}):
            foil = pcb.SHAPE_POLY_SET()
            for item in changed_tracks:
                if item.GetNetname()==net:
                    foil.BooleanAdd(polygon(item,layer,pcb.ERROR_OUTSIDE))
            projected = foil.Area()
            foil.BooleanSubtract(planes[ref])
            new_refs.append(dict(net=net,layer=new.GetLayerName(layer),uncovered_mm2=foil.Area()/1e12,
                                 copper_mm2=projected/1e12))
        objects = [(t,t.GetNetname()) for t in new.GetTracks() if t.GetLayer()==layer
                   and t.GetNetname()!='GND' and identifier(t) not in added and not isinstance(t,pcb.PCB_VIA)]
        if layer in (pcb.F_Cu,pcb.B_Cu):
            objects.extend((p,f.GetReference()+'.'+p.GetNumber()) for f in new.GetFootprints() for p in f.Pads()
                           if p.IsOnLayer(layer) and not p.HasHole() and p.GetNetname() not in ('','GND'))
        for item, label in objects:
            if box.Intersects(item.GetBoundingBox()):
                shape = polygon(item,layer,pcb.ERROR_OUTSIDE)
                shape.BooleanIntersection(track_loss)
                if shape.Area():
                    losses.append(dict(label=label,net=item.GetNetname(),uuid=identifier(item),
                                       layer=new.GetLayerName(layer),lost_mm2=shape.Area()/1e12))
    report = dict(trial=name, parent_sha256=parent['sha256'], reloaded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                  local_pad_via=connected_vias, inherited_pairs=len(parent['verified_pairs']), missing_pairs=missing,
                  preserved_tracks_vias=len(before)-len(removed_ids), removed_or_replaced=sorted(removed_ids),
                  open=len(drc['unconnected_items']),open_added=dict(open_counts(drc)-open_counts(baseline)),
                  open_removed=dict(open_counts(baseline)-open_counts(drc)),
                  drc_counts=Counter(v['type'] for v in drc['violations']),
                  introduced_drc=sorted(str(x) for x in introduced), exp_continuity=exp_replay,
                  diagnostic_details=[dict(type=v['type'],description=v['description'],
                                           items=[i['description'] for i in v['items']])
                                      for v in drc['violations'] if v['type']!='via_dangling'],
                  removed_drc=sorted(str(x) for x in baseline_signatures-signatures(drc)),
                  ground_delta=plane_delta, retained_reference_losses=losses,
                  new_reference=new_refs, sampled_returns=compare(old,new))
    (run/'verification.json').write_text(json.dumps(report,indent=2)+'\n')

selected = {t['trial']:t['dm0_to_published_west_mouth'] for t in search['restored_triples_with_dm_and_exp_margins']['checked']}
trial_name = sys.argv[4]
trial = next(t for t in search['attempts_to_restore_exp'] if t['name']==trial_name)
replay(trial, selected[trial_name])
