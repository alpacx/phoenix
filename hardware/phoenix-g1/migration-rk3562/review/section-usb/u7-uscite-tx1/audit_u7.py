"""Measure the reloaded connectivity, Gerber sweeps, return planes and drill move."""
from collections import Counter
import json
import math
import re
from zipfile import ZipFile

import pcbnew as pcb

import artwork
import copper_plot as plot
import coupon
import export_geometry as gerber
import trial
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import counts, groups, sig
from mechanical import immutable
from package import archive, encode
from planes import REF, shape
from run import INPUT, LAYOUT, ROOT, check_connectivity, load, read, records, write
from u7 import BOX, CONTROL, LABELS, MANIFEST, NEW, OLD, PARENT, PATH, SEGMENTS, SITE, VIA

PINS = [('1','USB_TX1_P',10.0), ('2','USB_TX1_N',10.5)]
STAGES = ['input','cut','bridge','restored','inverse']
USB = [('U14.2','R1104.2'), ('U14.2','R1105.2'), ('U6.26','R1104.1'), ('U14.3','R1105.1')]

def signatures(report):
    return Counter(map(sig, report['violations']))

def pad(board, pin):
    ref, num = pin.split('.')
    return board.FindFootprintByReference(ref).FindPadByNumber(num)

def audit_stage(name, fixed, fixed_report, original, pairs):
    folder = ROOT/name
    board = load(folder)
    report = read(folder/'drc.json')
    partition = groups(board)
    object_names = {key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in board.GetPads()}
    island = {u:(net,i) for net, rows in partition.items() for i, row in enumerate(rows) for u in row}
    assert set(island)=={u for rows in fixed.values() for g in rows for u in g}
    expected = {'cut':2,'bridge':1}.get(name,0)
    changed = {n for n in fixed if fixed[n]!=partition[n]}
    assert changed==({'GND'} if expected else set())
    split = {}
    if expected:
        # All original ground pads except the two U7 pads retain their mutual relations.
        affected = {key(pad(board,'U7.3')),key(pad(board,'U7.8'))}
        g = next(set(g) for g in fixed['GND'] if affected<=set(g))
        others = [set(row) for row in fixed['GND'] if set(row)!=g]
        parts = [set(row) for row in partition['GND']]
        remaining = g-affected
        target = others+[remaining]+([{u} for u in affected] if name=='cut' else [affected])
        assert set(map(frozenset,target))==set(map(frozenset,parts))
        split = dict(original_pads=len(g), main_pads=len(remaining),
                     separated=[sorted(object_names[u] for u in row) for row in sorted(map(sorted,parts)) if set(row)<=affected])
    delta = counts(report)-counts(fixed_report)
    assert not counts(fixed_report)-counts(report) and delta==({'GND':expected} if expected else {})
    assert signatures(report)==signatures(fixed_report) and len(report['violations'])==123
    assert all(report[k]==fixed_report[k] for k in ('schematic_parity','ignored_checks'))
    failed = []
    for a,b in pairs:
        u,v = [key(pad(board,'R1104.1' if label=='U14.2' else label)) for label in (a,b)]
        if island[u]!=island[v]:
            failed.append([a,b])
    assert not failed and len(pairs)==921
    assert all(island[key(pad(board,a))]==island[key(pad(board,b))] for a,b in USB)
    check_connectivity(board,pairs)
    rec = records((folder/NAME).read_text())
    diff = {u for u in original.keys()|rec.keys() if original.get(u)!=rec.get(u)}
    altered = set(SEGMENTS)|{VIA}
    allowed = {'input':set(),'cut':altered,'bridge':altered|{new_id(LABELS[0])},
               'restored':altered|NEW,'inverse':set()}[name]
    assert diff==allowed and immutable(folder/NAME)==immutable(INPUT/NAME)
    assert all(sha(folder/f)==sha(INPUT/f) for f in trial.FILES)
    if name=='restored':
        assert rec[VIA]==original[VIA].replace('(at 9.3 20.3)','(at 11.1 21.45)')
    pads = ['U7.8','U7.3','C1663.2']
    attached = {p:{key(u) for u in board.GetConnectivity().GetConnectedItems(pad(board,p))} for p in pads}
    local_ground = {p:VIA in items for p,items in attached.items()}
    assert all(v==(expected==0) for v in local_ground.values())
    if name=='restored':
        assert all(NEW<=v for v in attached.values())
    return dict(pcb_sha256=sha(folder/NAME),opens=sum(counts(report).values()),nets=len(counts(report)),
                signatures=sum(signatures(report).values()),added_signatures=0,removed_signatures=0,
                assigned=len(island),islands=sum(map(len,partition.values())),pairs_passed=len(pairs),usb_passed=len(USB),
                return_via_connected=local_ground,partition_change=split,changed_records=sorted(diff))

def net_inventory(board, nets, opens):
    by_id={key(p):p for p in board.GetPads()}
    coupon.WINDOW=BOX
    local=set(coupon.inventory(board))
    result={}
    for net,rows in groups(board).items():
        if net not in nets: continue
        result[net]=[]
        assert len(rows)==opens[net]+1
        for row in rows:
            members={key(t) for t in board.GetConnectivity().GetConnectedItems(by_id[row[0]])}|set(row)
            result[net].append(dict(pads=[dict(uuid=u, pin=by_id[u].GetParentFootprint().GetReference()+'.'+by_id[u].GetNumber(),
                                                 xy_mm=xy(by_id[u].GetPosition())) for u in row],window_objects=sorted(local & members)))
    return result

def stroke(board,a,b):
    t=pcb.PCB_TRACK(board)
    t.SetLayer(pcb.F_Cu)
    t.SetStart(point(*a))
    t.SetEnd(point(*b))
    t.SetWidth(200000)
    return t

def normalized(data):
    return b''.join(line for line in data.splitlines(keepends=True)
                    if not any(k in line for k in (b'TF.CreationDate,', b'G04 Created by KiCad', b'; DRILL file KiCad')))

def overlays(folder):
    board=load(folder)
    artwork.verify_strokes(board,folder)
    layer=folder/'gerber/phy-joint-F_Cu.gbr'
    copper=plot.parse(layer)
    plane=artwork.plotted_ground(folder/'gerber/phy-joint-In1_Cu.gbr')
    text=layer.read_text()
    aperture=re.search(r'%TA.AperFunction,Conductor\*%\n%ADD(\d+)C,0.200000\*%',text)[1]
    shapes=[]
    results={}
    for pin,net,x in PINS:
        start=(x,20.4)
        end=(x,21.6)
        assert xy(pad(board,'U7.'+pin).GetPosition())==list(start)
        gap=plot.nearest(copper,net,start,end,.1)
        projection=shape(stroke(board,start,end))
        projection.BooleanSubtract(plane)
        missing=projection.Area()/1e6
        results[net]=dict(start_mm=start,end_mm=end,axis_length_mm=round(math.dist(start,end),6),
                          width_mm=.2,nearest=gap,uncovered_In1_um2=missing)
        if folder==INPUT:
            assert gap['gap_um']==-200 and gap['foreign_net']=='GND'
        else:
            assert gap['gap_um']>=200 and missing==0
        shapes.extend([f'%TO.N,{net}*%',f'X{round(x*1e6)}Y-20400000D02*',f'X{round(x*1e6)}Y-21600000D01*'])
    pitch=plot.segment_distance((10,20.4),(10,21.6),(10.5,20.4),(10.5,21.6))
    assert round(pitch-.2,6)==.3
    block='\n'.join(['G04 U7 measurement overlay only - not fabrication*',f'D{aperture}*',*shapes,'%TD*%','M02*'])
    assert text.count('M02*')==1
    overlay=folder/'measurement-overlay.gbr'
    overlay.write_text(text.replace('M02*',block))
    assert plot.parse(overlay)==copper+[
        plot.Primitive(net,'track',[(x,-20.4),(x,-21.6)],.1,False) for _,net,x in PINS]
    # Separate read-only test of lateral clearance near U7.3. Apply the same
    # 25 um dogleg to both probe axes, always beginning at the pad centres.
    lateral = {}
    if folder!=INPUT:
        for offset in (-.025,.025):
            paths=[[(x,20.4),(x+offset,20.425),(x+offset,21.6)] for _,_,x in PINS]
            gaps={}
            for (_,net,_),path in zip(PINS,paths):
                edges=list(zip(path,path[1:]))
                gaps[net]=min((plot.nearest(copper,net,a,b,.1) for a,b in edges),key=lambda p:p['gap_um'])
            edge=min(plot.segment_distance(a,b,c,d) for a,b in zip(paths[0],paths[0][1:])
                     for c,d in zip(paths[1],paths[1][1:]))-.2
            lateral[str(offset)]=dict(paths_mm=paths,foreign_clearances=gaps,edge_spacing_um=round(edge*1000,6))
            assert edge<.300
        assert lateral['0.025']['foreign_clearances']['USB_TX1_N']['gap_um']==175
    return dict(probes=results,edge_spacing_mm=round(pitch-.2,6),lateral_dogleg_screen=lateral)

def fabrication(folder):
    board=load(folder)
    ts=trial.objects(board)
    via=ts[VIA]
    result={}
    fixed_reference={}
    path_gaps=[]
    for layer in gerber.LAYERS:
        file=f'phy-joint-{layer}_Cu.gbr'
        primitives=plot.parse(folder/'gerber'/file)
        flashes=[p for p in primitives if p.kind=='ViaPad' and p.net=='GND' and p.radius==.225]
        assert sum(p.vertices==[(SITE[0],-SITE[1])] for p in flashes)==1
        assert not any(p.vertices==[(OLD[0],-OLD[1])] for p in flashes)
        result[layer]=dict(copper=plot.nearest(primitives,'GND',SITE,SITE,.225),
                           drill_to_land=plot.nearest(primitives,'GND',SITE,SITE,.100,lands=True))
        if layer=='F':
            for label,a,b in zip(LABELS,PATH,PATH[1:]):
                t=ts[new_id(label)]
                assert xy(t.GetStart())==list(a) and xy(t.GetEnd())==list(b) and t.GetWidth()==200000
                vertices={(p[0],-p[1]) for p in (a,b)}
                assert sum(p.net=='GND' and p.kind=='track' and p.radius==.1 and set(p.vertices)==vertices for p in primitives)==1
                path_gaps.append(plot.nearest(primitives,'GND',a,b,.1))
            land=next(p for p in flashes if p.vertices==[(SITE[0],-SITE[1])])
            gap=plot.distance((10.5,-20.4),(10.5,-21.6),land)-.1
            result[layer]['gap_to_N_probe_um']=round(gap*1000,6)
            assert result[layer]['gap_to_N_probe_um']==275
        if layer=='B':
            assert result[layer]['copper']['gap_um']==275 and result[layer]['copper']['foreign_net']=='USB_CC1'
    lengths=[ts[new_id(label)].GetLength()/1e6 for label in LABELS]
    assert sum(lengths[1:])<=1.10 and sum(lengths)<=1.90
    assert min(r['copper']['gap_um'] for r in result.values())>=200 and min(p['gap_um'] for p in path_gaps)>=200
    assert min(r['drill_to_land']['gap_um'] for r in result.values())>=250
    for kind in ('PTH','NPTH'):
        a,b=[gerber.commands(d/'drill',kind) for d in (INPUT,folder)]
        if kind=='PTH':
            for commands,hit in [(a,'X9.3Y-20.3'),(b,'X11.1Y-21.45')]:
                assert commands.count(hit)==1 and 'METRIC' in commands
                tool=next(t for t in reversed(commands[:commands.index(hit)]) if re.fullmatch(r'T\d+',t))
                assert tool+'C0.200' in commands
                commands.remove(hit)
        assert a==b
    reference={**REF, pcb.In1_Cu:pcb.In4_Cu, pcb.In4_Cu:pcb.In1_Cu}
    for ref,layer in [(pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')]:
        file=f'phy-joint-{layer}_Cu.gbr'
        previous,new=[artwork.plotted_ground(d/'gerber'/file) for d in (INPUT,folder)]
        land=pcb.SHAPE_POLY_SET()
        via.TransformShapeToPolygon(land,ref,0,50,pcb.ERROR_OUTSIDE)
        assert land.Area()>0
        land.BooleanSubtract(new)
        assert land.Area()==0
        lost=pcb.SHAPE_POLY_SET(previous)
        lost.BooleanSubtract(new)
        losses={}
        hole_gap=math.inf
        checked=0
        for t in board.GetTracks():
            if isinstance(t,pcb.PCB_VIA) or key(t) in NEW or reference[t.GetLayer()]!=ref: continue
            checked+=1
            # Bound physical reference lost through drilling even in a solid GND region.
            dist=plot.point_segment(SITE,xy(t.GetStart()),xy(t.GetEnd()))-.1-t.GetWidth()/2e6
            hole_gap=min(hole_gap,dist)
            if lost.OutlineCount() and lost.BBox().Intersects(t.GetBoundingBox()):
                p=shape(t)
                p.BooleanIntersection(lost)
                if p.Area(): losses[key(t)]=p.Area()/1e6
        assert not losses and hole_gap>=0
        fixed_reference[layer]=dict(fixed_tracks=checked,plane_loss_mm2=lost.Area()/1e12,losses_um2=losses,
                                    physical_hole_to_fixed_track_um=round(hole_gap*1000,6),
                                    uncovered_via_land_um2=land.Area()/1e6)
        if layer=='In1':
            for uid in NEW:
                p=shape(ts[uid])
                p.BooleanSubtract(new)
                assert p.Area()==0
    return dict(layers=result, return_stroke_clearances=path_gaps,reference=fixed_reference,
                length_from_pad3_mm=sum(lengths[1:]),length_from_pad8_mm=sum(lengths),
                drill_change=dict(removed_mm=OLD,added_mm=SITE,tool_mm=.200,NPTH_changes=0),
                nominal_ring_um=125)

def finish():
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    published=read(ROOT/'archived-drc.json')
    parent=read(PARENT/'drc.json')
    a=read(INPUT/'drc.json')
    assert counts(parent)==counts(published)==counts(a) and signatures(parent)==signatures(published)
    assert sum(counts(a).values())==287 and len(counts(a))==189
    assert sum(signatures(parent).values())==121 and not signatures(parent)-signatures(a)
    extra=list((signatures(a)-signatures(parent)).elements())
    assert len(extra)==2 and all(r[0]=='via_dangling' for r in extra)
    assert {r[2][0][0] for r in extra}=={new_id('16-via'),new_id('17-via')}
    with ZipFile(ROOT/'checks.zip') as prior:
        old=json.loads(prior.read('drc-signatures.json'))['coupon']
    assert json.loads(encode(sorted(signatures(a).elements())))==old
    control_board=load(INPUT)
    fixed=groups(control_board)
    adopted=groups(load(PARENT))
    for net in fixed.keys()|adopted.keys():
        old,new=adopted.get(net,[]),fixed.get(net,[])
        shared={u for row in old for u in row}&{u for row in new for u in row}
        assert {frozenset(row)&shared for row in old}-{frozenset()}=={frozenset(row)&shared for row in new}-{frozenset()}
    original=records((INPUT/NAME).read_text())
    stages={n:audit_stage(n,fixed,a,original,pairs) for n in STAGES}
    stages['adopted']=dict(pcb_sha256=sha(PARENT/NAME),opens=sum(counts(parent).values()),
                            nets=len(counts(parent)),signatures=sum(signatures(parent).values()))
    evidence={}
    nets=counts(parent).keys() & read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    assert len(nets)==23 and sum(counts(parent)[n] for n in nets)==34
    inventories={}
    for name,folder in [('adopted',PARENT),('input',INPUT),('restored',ROOT/'restored')]:
        inv=net_inventory(load(folder),nets,counts(parent))
        inventories[name]=inv
        evidence[name+'/usb-islands.json']=encode(inv)
    assert inventories['adopted']==inventories['input']==inventories['restored']
    windows={net:[row['pads'] for row in rows if row['window_objects']] for net,rows in inventories['restored'].items()}
    assert all(len(rows)<=1 for rows in windows.values())
    for name in STAGES:
        folder=ROOT/name
        report=read(folder/'drc.json')
        evidence[name+'/drc.json']=encode(dict(violations=sorted(signatures(report).elements()),opens_by_net=counts(report)))
        if name!='input': evidence[name+'/before.json']=(folder/'before.json').read_bytes()
    evidence['adopted/drc.json']=encode(dict(violations=sorted(signatures(parent).elements()),opens_by_net=counts(parent)))
    evidence['restored/partitions.json']=encode(fixed)
    evidence['restored/verified-pairs.json']=encode(dict(historical=pairs,selector=USB))
    material=fabrication(ROOT/'restored')
    arts={}
    silhouettes={}
    for n in ('input','restored'):
        folder=ROOT/n
        silhouettes[n]=overlays(folder)
        arts[n+'/measurement-overlay.gbr']=normalized((folder/'measurement-overlay.gbr').read_bytes())
        for sub in ('gerber','drill'):
            for f in (folder/sub).iterdir():
                if f.suffix in ('.gbr','.drl'):
                    arts[str(f.relative_to(ROOT))]=normalized(f.read_bytes())
    assert len(arts)==18
    archive(ROOT/'artwork.zip',arts)
    archive(ROOT/'evidence.zip',evidence)
    write(ROOT/'summary.json',dict(stages=stages,window_mm=BOX,manifest_sha256=MANIFEST,control_sha256=CONTROL,
          fabrication=material,TX1=silhouettes,open_islands_in_window={k:v for k,v in windows.items() if v},
          checks_sha256=sha(ROOT/'evidence.zip'),artwork_sha256=sha(ROOT/'artwork.zip')))
