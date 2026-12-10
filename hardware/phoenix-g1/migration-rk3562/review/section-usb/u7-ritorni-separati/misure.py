"""Audit reloaded stages and dimension the plated coupon on its plotted artwork."""
from collections import Counter
import json
import math
import re
from zipfile import ZipFile

import pcbnew as pcb

import artwork
import audit_u7
import copper_plot as plot
import coupon
import export_geometry as gerber
import trial
from audit_u7 import USB, normalized, pad, signatures
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import counts, groups
from mechanical import immutable
from package import archive, encode
from planes import REF, shape
from prova import (BOX, BRIDGE, CC, CONTROL, GND, INPUT, LAYOUT, MANIFEST, OLD_PTH,
                   PARENT, PATH, ROOT, SITE, STAGES, STEPS, VIA, cc_ids, geometry)
from run import check_connectivity, load, read, records, write

def summary_drc(report):
    return dict(violations=sorted(signatures(report).elements()),opens_by_net=counts(report))

def union_shapes(board,ids):
    result=pcb.SHAPE_POLY_SET()
    tracks=trial.objects(board)
    for uid in ids:
        t=tracks[uid]
        if isinstance(t,pcb.PCB_VIA):
            land=pcb.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(land,pcb.F_Cu,0,50,pcb.ERROR_OUTSIDE)
            result.BooleanAdd(land)
        else:
            result.BooleanAdd(shape(t))
    return result

def perimeter(previous,board,remove,insert):
    results={}
    for layer in ('F.Cu','B.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu'):
        def on_layer(uid):
            return uid==VIA or geometry[uid].get('layer')==layer
        a=union_shapes(previous,[u for u in remove if on_layer(u)])
        b=union_shapes(board,[u for u in insert if on_layer(u)])
        diff=pcb.SHAPE_POLY_SET(a)
        diff.BooleanSubtract(b)
        other=pcb.SHAPE_POLY_SET(b)
        other.BooleanSubtract(a)
        diff.BooleanAdd(other)
        if diff.OutlineCount():
            bb=diff.BBox()
            coords=[*xy(bb.GetOrigin()),*xy(bb.GetEnd())]
            assert coords[0]>=BOX[0] and coords[1]>=BOX[1] and coords[2]<=BOX[2] and coords[3]<=BOX[3],coords
            results[layer]=coords
    return results

def stage_info(name,base,original,baseline,pairs,evidence):
    folder=ROOT/name
    board=load(folder)
    part=groups(board)
    pads={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in board.GetPads()}
    island={u:frozenset(row) for rows in part.values() for row in rows for u in row}
    assert set(island)=={u for rows in base.values() for row in rows for u in row}
    changed={net for net in base if base[net]!=part[net]}
    cut_net={'cut-cc':'USB_CC2','cut-gnd':'GND'}.get(name)
    assert changed==({cut_net} if cut_net else set())
    split=[]
    if cut_net:
        old_only=[row for row in base[cut_net] if row not in part[cut_net]]
        new_only=[row for row in part[cut_net] if row not in base[cut_net]]
        assert len(old_only)==1 and len(new_only)==2 and set(old_only[0])=={u for row in new_only for u in row}
        split=[sorted(pads[u] for u in row) for row in sorted(new_only,key=len)]
        evidence[name+'/split.json']=encode(dict(net=cut_net,pad_uuids=new_only,pins=split))
    def joined(a,b):
        return key(pad(board,b)) in island[key(pad(board,a))]
    failed=[pair for pair in pairs if not joined(*['R1104.1' if p=='U14.2' else p for p in pair])]
    assert all(joined(a,b) for a,b in USB)
    if not cut_net:
        check_connectivity(board,pairs)
        assert not failed
    report=read(folder/'drc.json')
    assert counts(report)==counts(baseline)+Counter([cut_net] if cut_net else [])
    assert all(report[k]==baseline[k] for k in ('schematic_parity','ignored_checks'))
    before,after=signatures(baseline),signatures(report)
    added=list(sorted((after-before).elements()))
    assert not before-after and (cut_net or not added)
    evidence[name+'/drc.json']=encode(summary_drc(report))
    rec=records((folder/NAME).read_text())
    altered={u for u in rec.keys()|original.keys() if rec.get(u)!=original.get(u)}
    expected=set()
    for _,remove,insert in STEPS[:STAGES.index(name)]:
        expected.symmetric_difference_update(remove+insert)
    assert expected==altered
    assert immutable(folder/NAME)==immutable(INPUT/NAME)
    assert all(sha(folder/f)==sha(INPUT/f) for f in trial.FILES)
    bounds={}
    if name!='input':
        i=STAGES.index(name)-1
        bounds=perimeter(load(ROOT/STAGES[i]),board,*STEPS[i][1:])
        evidence[name+'/before.json']=(folder/'before.json').read_bytes()
    cc=[joined('J1.B5','U9.5'),joined('U9.5','U6.1')]
    assert all(cc)==(name!='cut-cc')
    assert joined('U7.8','U7.3')==(name!='cut-gnd')
    return dict(sha256=sha(folder/NAME),opens=sum(counts(report).values()),nets=len(counts(report)),
                islands=sum(map(len,part.values())),signatures=sum(after.values()),added=added,removed=[],
                failed_historical_pairs=failed,passed_historical=len(pairs)-len(failed),usb_passed=4,
                CC2_J1_U9_U6=cc,GND_U7_8_to_3=joined('U7.8','U7.3'),
                split_sizes=list(map(len,split)),changed_uuids=sorted(altered),changed_copper_bounds_mm=bounds)

def reference(folder,board):
    refs={**REF,pcb.In1_Cu:pcb.In4_Cu,pcb.In4_Cu:pcb.In1_Cu}
    tracks=trial.objects(board)
    result={}
    for ref,layer in [(pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')]:
        filename=f'gerber/phy-joint-{layer}_Cu.gbr'
        a,b=[artwork.plotted_ground(d/filename) for d in (INPUT,folder)]
        lost=pcb.SHAPE_POLY_SET(a)
        lost.BooleanSubtract(b)
        count=0
        hits={}
        nearest_hole=math.inf
        for uid,t in tracks.items():
            if isinstance(t,pcb.PCB_VIA) or uid in cc_ids+[new_id(GND)] or refs[t.GetLayer()]!=ref: continue
            count+=1
            nearest_hole=min(nearest_hole,plot.point_segment(SITE,xy(t.GetStart()),xy(t.GetEnd()))-.1-t.GetWidth()/2e6)
            if lost.OutlineCount() and lost.BBox().Intersects(t.GetBoundingBox()):
                p=shape(t)
                p.BooleanIntersection(lost)
                if p.Area(): hits[uid]=p.Area()/1e6
        projections={}
        for uid in (cc_ids if layer=='In4' else [new_id(GND)]):
            if uid in tracks:
                p=shape(tracks[uid])
                p.BooleanSubtract(b)
                projections[uid]=p.Area()/1e6
        lands={}
        for uid in (VIA,OLD_PTH):
            if uid in tracks:
                p=pcb.SHAPE_POLY_SET()
                tracks[uid].TransformShapeToPolygon(p,ref,0,50,pcb.ERROR_OUTSIDE)
                p.BooleanSubtract(b)
                lands[uid]=p.Area()/1e6
        result[layer]=dict(fixed_tracks=count,additional_losses_um2=hits,
                           physical_new_hole_to_fixed_tracks_um=round(nearest_hole*1000,6),
                           new_route_uncovered_um2=projections,ground_lands_uncovered_um2=lands)
    return result

def via_ground(board,pin,uid):
    attached={key(t) for t in board.GetConnectivity().GetConnectedItems(pad(board,pin))}
    assert uid in attached
    return uid

def material(name):
    folder=ROOT/name
    board=load(folder)
    tracks=trial.objects(board)
    artwork.verify_strokes(board,folder)
    layers={}
    for layer in gerber.LAYERS:
        primitives=plot.parse(folder/f'gerber/phy-joint-{layer}_Cu.gbr')
        if name=='final':
            for site in [SITE,(11.1,21.45)]:
                assert sum(p.kind=='ViaPad' and p.net=='GND' and p.radius==.225 and p.vertices==[(site[0],-site[1])] for p in primitives)==1
        layers[layer]=dict(corona=plot.nearest(primitives,'GND',SITE,SITE,.225),
                           hole_to_foreign_land=plot.nearest(primitives,'GND',SITE,SITE,.1,lands=True))
        if layer=='F': front=primitives
        if layer=='B': back=primitives
    plane=artwork.plotted_ground(folder/'gerber/phy-joint-In1_Cu.gbr')
    probes={}
    for pin,net,x in audit_u7.PINS:
        start=(x,20.4)
        end=(x,21.6)
        assert xy(pad(board,'U7.'+pin).GetPosition())==list(start)
        p=shape(audit_u7.stroke(board,start,end))
        p.BooleanSubtract(plane)
        probes[net]=dict(length_mm=round(math.dist(start,end),6),width_mm=.2,
                         gap=plot.nearest(front,net,start,end,.1),uncovered_In1_um2=p.Area()/1e6)
    spacing=plot.segment_distance((10,20.4),(10,21.6),(10.5,20.4),(10.5,21.6))-.2
    cc_path=[PATH[0],PATH[-1]] if name=='input' else PATH
    cc_clear=[plot.nearest(back,'USB_CC2',a,b,.1) for a,b in zip(cc_path,cc_path[1:])]
    pad604=pad(board,'C604.2')
    cx,cy=xy(pad604.GetPosition())
    lands604=[p for p in back if p.net==pad604.GetNetname() and 'Pad' in p.kind and
              plot.distance((cx,-cy),(cx,-cy),p)<=0]
    assert len(lands604)==1
    diag=[round((plot.distance((a[0],-a[1]),(b[0],-b[1]),lands604[0])-.1)*1000,6)
          for a,b in zip(cc_path,cc_path[1:])]
    paths={'U7.3':[(11,20.4),(11,21.35),(11.1,21.45)]}
    paths['U7.8']=([(11,19.6),SITE] if name=='final' else [(11,19.6)]+paths['U7.3'])
    return_info={}
    edge_sets=[]
    for pin,coords in paths.items():
        edges=list(zip(coords,coords[1:]))
        edge_sets.append({frozenset(edge) for edge in edges})
        length=0
        for a,b in edges:
            vs={(a[0],-a[1]),(b[0],-b[1])}
            t,=[p for p in front if p.kind=='track' and p.net=='GND' and p.radius==.1 and set(p.vertices)==vs]
            length+=math.dist(*t.vertices)
        return_info[pin]=dict(length_to_centre_mm=round(length,6),path_mm=coords,
                              via=via_ground(board,pin,VIA if pin=='U7.8' and name=='final' else OLD_PTH),
                              gaps=[plot.nearest(front,'GND',a,b,.1) for a,b in edges])
    cc_len=sum(math.dist(a,b) for a,b in zip(cc_path,cc_path[1:]))
    # Centre offsets are measurements against fixed artwork, without moving any PCB object.
    sensitivity={}
    if name=='final':
        for offset in (-.025,0,.025):
            centre=(SITE[0],SITE[1]+offset)
            sensitivity[str(offset)]=dict(
                front_um=plot.nearest(front,'GND',centre,centre,.225)['gap_um'],
                back_um=plot.nearest(back,'GND',centre,centre,.225)['gap_um'],
                straight_length_to_pad8_mm=round(math.dist(centre,(11,19.6)),6))
    return dict(layers=layers,virtual_Y_offsets_mm=sensitivity,CC2_length_mm=round(cc_len,6),CC2_increase_mm=round(cc_len-3.65,6),
                CC2_clearances=cc_clear,CC2_to_C604_pad2_um=diag,returns=return_info,
                shared_return_mm=round(sum(math.dist(*edge) for edge in set.intersection(*edge_sets)),6),
                TX1=probes,TX1_edge_spacing_mm=spacing,reference=reference(folder,board))

def drills(name):
    result={}
    for kind in ('PTH','NPTH'):
        a,b=[gerber.commands(d/'drill',kind) for d in (INPUT,ROOT/name)]
        extra=Counter(b)-Counter(a)
        expected=['X11.Y-18.95'] if kind=='PTH' and name=='final' else []
        # KiCad decimal formatting can omit the decimal point on integer axes.
        if expected:
            hit,=extra
            match=re.fullmatch(r'X([\d.]+)Y(-[\d.]+)',hit)
            assert match and (float(match[1]),float(match[2]))==(SITE[0],-SITE[1])
            i=b.index(hit)
            tool=next(t for t in reversed(b[:i]) if re.fullmatch(r'T\d+',t))
            assert 'METRIC' in b and tool+'C0.200' in b
            b.remove(hit)
        assert a==b
        result[kind]=list(extra.elements())
    return result

def main():
    before=load(INPUT)
    base=groups(before)
    original=records((INPUT/NAME).read_text())
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    assert len(pairs)==921
    parent=read(PARENT/'drc.json')
    baseline=read(INPUT/'drc.json')
    with ZipFile(ROOT/'control.zip') as archive_a:
        assert json.loads(encode(summary_drc(baseline)))==json.loads(archive_a.read('restored/drc.json'))
        assert base==json.loads(archive_a.read('restored/partitions.json'))
        assert json.loads(encode(summary_drc(parent)))==json.loads(archive_a.read('adopted/drc.json'))
    assert signatures(parent)==signatures(read(ROOT/'archived-drc.json')) and counts(parent)==counts(baseline)
    adopted=groups(load(PARENT))
    for net in base.keys()|adopted.keys():
        a,b=adopted.get(net,[]),base.get(net,[])
        shared=set(u for g in a for u in g)&set(u for g in b for u in g)
        assert {frozenset(g)&shared for g in a}-{frozenset()}=={frozenset(g)&shared for g in b}-{frozenset()}
    evidence={'adopted/drc.json':encode(summary_drc(parent)), 'final/partitions.json':encode(base),
              'final/pairs.json':encode(dict(historical=pairs,usb=USB))}
    stages={n:stage_info(n,base,original,baseline,pairs,evidence) for n in STAGES}
    assert stages['inverse']['sha256']==CONTROL and stages['cc']['sha256']==stages['inverse-gnd']['sha256']
    nets=counts(parent).keys() & read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    assert len(nets)==23 and sum(counts(parent)[n] for n in nets)==34
    audit_u7.BOX=BOX
    occupancy={}
    for n,folder in [('adopted',PARENT),('input',INPUT),('final',ROOT/'final')]:
        inventory=audit_u7.net_inventory(load(folder),nets,counts(parent))
        evidence[n+'/usb-islands.json']=encode(inventory)
        occupancy[n]={net:[row for row in rows if row['window_objects']] for net,rows in inventory.items()}
    material_data={}
    arts={}
    for name in ('input','cc','final'):
        material_data[name]=material(name)
        material_data[name]['extra_drills']=drills(name)
        for sub in ('gerber','drill'):
            for f in (ROOT/name/sub).iterdir():
                if f.suffix in ('.gbr','.drl'):
                    arts[str(f.relative_to(ROOT))]=normalized(f.read_bytes())
    # No DRC gate substitutes for measurement of the actual images.
    b=material_data['final']
    assert material_data['input']['layers']['B']['corona']['gap_um']==-125
    for name in ('cc','final'):
        assert material_data[name]['CC2_increase_mm']<=.332
    gates=dict(
        independent_returns=b['shared_return_mm']==0 and b['returns']['U7.8']['length_to_centre_mm']<=.651
                and b['returns']['U7.3']['length_to_centre_mm']<=1.092,
        front_back_nominal_gaps=all(b['layers'][l]['corona']['gap_um']==g and b['layers'][l]['corona']['foreign_net']=='USB_CC2'
                                    for l,g in [('F',225),('B',275)]),
        six_layer_clearance=min(v['corona']['gap_um'] for v in b['layers'].values())>=200,
        return_clearance=all(r['gap_um']>=200 for v in b['returns'].values() for r in v['gaps']),
        cc_clearance=all(v['gap_um']>=200 for v in b['CC2_clearances']),
        hole_to_land=min(v['hole_to_foreign_land']['gap_um'] for v in b['layers'].values())>=250,
        ground_lands=all(v==0 for p in b['reference'].values() for v in p['ground_lands_uncovered_um2'].values()),
        full_width_reference=all(v==0 for p in b['reference'].values() for v in p['new_route_uncovered_um2'].values()),
        fixed_reference=all(not p['additional_losses_um2'] and p['physical_new_hole_to_fixed_tracks_um']>=0 for p in b['reference'].values()),
        TX1=b['TX1_edge_spacing_mm']>=.300 and all(v['length_mm']==1.2 and v['gap']['gap_um']>=200 and v['uncovered_In1_um2']==0 for v in b['TX1'].values()))
    assert all(gates.values()),gates
    assert all(len(rows)<=1 for rec in occupancy.values() for rows in rec.values())
    assert len(arts)==24
    with ZipFile(ROOT/'control-artwork.zip') as previous:
        for path,data in arts.items():
            if path.startswith('input/'):
                assert previous.read(path.replace('input/','restored/',1))==data
    archive(ROOT/'artwork.zip',arts)
    archive(ROOT/'evidence.zip',evidence)
    write(ROOT/'summary.json',dict(control_sha256=CONTROL,adopted_sha256=sha(PARENT/NAME),manifest_sha256=MANIFEST,
          window_mm=BOX,gates=gates,stages=stages,adopted_signatures=121,artwork=material_data,
          open_islands_reaching_window={n:{k:len(v) for k,v in nets.items() if v} for n,nets in occupancy.items()},
          evidence_sha256=sha(ROOT/'evidence.zip'),artwork_sha256=sha(ROOT/'artwork.zip')))

if __name__=='__main__': main()
