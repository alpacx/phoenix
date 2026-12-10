"""Measure the reloaded boards, their exact pad partitions and plotted copper."""
from collections import Counter, defaultdict, deque
import json
import math
import re
from zipfile import ZipFile

import pcbnew as pcb

import artwork
import audit_u7
import copper_plot as plot
import export_geometry as gerber
import misure
import trial
from audit_u7 import USB, normalized, pad, signatures
from coupon import NAME, key, point, sha, xy
from coupon_verify import counts, groups
from junction import BOX, CONTROL, END, GEOMETRY, HOLE, INPUT, KEPT, KNEE, MANIFEST, NET, NEW, OLD, PARENT, START, VIA
from mechanical import immutable
from package import archive, encode
from planes import REF, shape, terminal
from run import LAYOUT, ROOT, check_connectivity, load, read, records, write

FINAL = ROOT/'final'

def stage(folder, base, old_records, pairs, evidence):
    board=load(folder)
    part=groups(board)
    name=folder.name
    pins={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in board.GetPads()}
    island={u:frozenset(row) for rows in part.values() for row in rows for u in row}
    changed={n for n in base.keys()|part.keys() if base.get(n)!=part.get(n)}
    assert changed==({NET} if name=='cut' else set())
    cc=sorted(sorted(pins[u] for u in row) for row in part[NET])
    expected=[['J1.B5','U9.5'],['U6.1']] if name=='cut' else [['J1.B5','U6.1','U9.5']]
    assert cc==expected
    def joined(a,b):
        return key(pad(board,b)) in island[key(pad(board,a))]
    failed=[pair for pair in pairs if not joined(*['R1104.1' if p=='U14.2' else p for p in pair])]
    assert all(joined(a,b) for a,b in USB)
    if name!='cut': check_connectivity(board,pairs)
    report=read(folder/'drc.json')
    ref=read(INPUT/'drc.json')
    opens=counts(report)
    assert opens==counts(ref)+Counter([NET] if name=='cut' else [])
    assert all(report[k]==ref[k] for k in ('schematic_parity','ignored_checks'))
    before,after=signatures(ref),signatures(report)
    added=sorted((after-before).elements())
    assert not before-after and (name=='cut' or not added)
    rec=records((folder/NAME).read_text())
    diff={u for u in rec.keys()|old_records.keys() if rec.get(u)!=old_records.get(u)}
    expected=set(OLD)|{VIA} if name in ('cut','final') else set()
    if name=='final': expected.update(NEW)
    assert diff==expected and immutable(folder/NAME)==immutable(INPUT/NAME)
    assert all(sha(folder/f)==sha(INPUT/f) for f in trial.FILES)
    if name!='input': evidence[name+'/before.json']=(folder/'before.json').read_bytes()
    evidence[name+'/drc.json']=encode(misure.summary_drc(report))
    evidence[name+'/cc2-partitions.json']=encode(part[NET])
    return dict(pcb_sha256=sha(folder/NAME),opens=sum(opens.values()),nets=len(opens),islands=sum(map(len,part.values())),
                CC2_groups=cc,signatures=sum(after.values()),added_signatures=added,removed_signatures=[],
                failed_pairs=failed,passed_pairs=len(pairs)-len(failed),usb_passed=len(USB),changed_uuids=sorted(diff))

def front_path(board):
    graph=defaultdict(list)
    for t in board.GetTracks():
        if isinstance(t,pcb.PCB_VIA) or t.GetLayer()!=pcb.F_Cu or t.GetNetname()!=NET: continue
        a,b=tuple(xy(t.GetStart())),tuple(xy(t.GetEnd()))
        graph[a].append((b,key(t)))
        graph[b].append((a,key(t)))
    a,b=[tuple(xy(pad(board,p).GetPosition())) for p in ('U9.5','U6.1')]
    prev={a:None}
    todo=deque([a])
    while todo:
        pos=todo.popleft()
        for other,uid in graph[pos]:
            if other not in prev:
                prev[other]=(pos,uid)
                todo.append(other)
    if b not in prev: return []
    path=[]
    while prev[b]:
        a,uid=prev[b]
        path.append(dict(uuid=uid,start_mm=a,end_mm=b))
        b=a
    return path[::-1]

def disk_margin(poly, centre):
    # Signed distance to the closest contour edge; tests the complete Euclidean disk.
    pos=point(*centre)
    inside=False
    nearest=math.inf
    for i in range(poly.OutlineCount()):
        outline=poly.COutline(i)
        holes=[poly.CHole(i,j) for j in range(poly.HoleCount(i))]
        if outline.PointInside(pos) and not any(h.PointInside(pos) for h in holes): inside=True
        for ring in [outline,*holes]:
            bb=ring.BBox()
            if math.isfinite(nearest):
                bb.Inflate(math.ceil(nearest*1e6)+1)
                if not bb.Contains(pos): continue
            vertices=[xy(ring.CPoint(k)) for k in range(ring.PointCount())]
            nearest=min(nearest,min(plot.point_segment(centre,a,b) for a,b in zip(vertices,vertices[1:]+vertices[:1])))
    return round(nearest if inside else -nearest,9)

def planes(board):
    refs={**REF,pcb.In1_Cu:pcb.In4_Cu,pcb.In4_Cu:pcb.In1_Cu}
    result={}
    for layer,name in ((pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')):
        a,b=[artwork.plotted_ground(d/f'gerber/phy-joint-{name}_Cu.gbr') for d in (INPUT,FINAL)]
        lost=pcb.SHAPE_POLY_SET(a)
        lost.BooleanSubtract(b)
        missing={}
        count=0
        for t in board.GetTracks():
            if isinstance(t,pcb.PCB_VIA) or key(t) in NEW or refs[t.GetLayer()]!=layer: continue
            count+=1
            if lost.OutlineCount() and t.GetBoundingBox().Intersects(lost.BBox()):
                p=shape(t)
                p.BooleanIntersection(lost)
                if p.Area(): missing[key(t)]=p.Area()/1e6
        radii=[disk_margin(poly,HOLE) for poly in (a,b)]
        result[name]=dict(fixed_tracks=count,additional_fixed_reference_loss_um2=missing,
                          signed_ground_radius_before_after_mm=radii)
        assert not missing and radii[0]<=-.2 and radii[1]>=.2,(name,missing,radii)
        if name=='In1':
            # The retained opening joins a neighbouring void on its east side.
            # Register an isolated plotted antipad of the same PTH size to START.
            # Compare both directions within each actual trace polygon.
            ref_uid='446a7166-edbd-411f-8f1e-616d48cbd785'
            reference=trial.objects(board)[ref_uid]
            kept=trial.objects(board)[KEPT]
            assert reference.GetWidth(layer)==kept.GetWidth(layer)==450000
            assert reference.GetDrillValue()==kept.GetDrillValue()==200000
            assert reference.GetViaType()==kept.GetViaType()==pcb.VIATYPE_THROUGH
            centre=xy(reference.GetPosition())
            antipad,radius=terminal(b,centre)
            antipad.Move(kept.GetPosition()-reference.GetPosition())
            outside={}
            for uid in NEW:
                p=shape(trial.objects(board)[uid])
                p.BooleanSubtract(b)
                template=shape(trial.objects(board)[uid])
                template.BooleanIntersection(antipad)
                template.BooleanSubtract(p)
                assert template.Area()==0
                p.BooleanSubtract(antipad)
                outside[uid]=p.Area()/1e6
            assert not any(outside.values()),outside
            result[name].update(isolated_template_uuid=ref_uid,template_centre_mm=centre,retained_antipad_max_radius_mm=radius,route_uncovered_outside_antipad_um2=outside)
    return result

def drill():
    a,b=[gerber.commands(d/'drill','PTH') for d in (INPUT,FINAL)]
    hit='X14.1Y-19.2'
    assert a.count(hit)==1
    i=a.index(hit)
    tool=next(t for t in reversed(a[:i]) if re.fullmatch(r'T\d+',t))
    assert tool+'C0.200' in a and 'METRIC' in a and a[:i]+a[i+1:]==b
    assert gerber.commands(INPUT/'drill','NPTH')==gerber.commands(FINAL/'drill','NPTH')
    return dict(removed_PTH_xy_mm=HOLE,tool_mm=.2,added_PTH=0,changed_NPTH=0)

def fabrication():
    board=load(FINAL)
    tracks=trial.objects(board)
    original=load(INPUT)
    artwork.verify_strokes(original,INPUT)
    artwork.verify_strokes(board,FINAL)
    path=front_path(board)
    assert not front_path(original) and set(NEW)<={row['uuid'] for row in path}
    legs=[(key(t),t.GetLayerName()) for t in board.GetTracks() if not isinstance(t,pcb.PCB_VIA)
          and t.GetNetname()==NET and point(*START) in (t.GetStart(),t.GetEnd())]
    assert len(legs)==3 and sorted(l for _,l in legs)==['B.Cu','F.Cu','F.Cu']
    old=trial.objects(original)
    lengths=[sum(math.dist(xy(ts[u].GetStart()),xy(ts[u].GetEnd())) for u in ids) for ts,ids in [(old,OLD),(tracks,NEW)]]
    assert round(lengths[0],6)==2.067767 and round(lengths[1],6)==1.819239 and lengths[1]<=1.820
    front=plot.parse(FINAL/'gerber/phy-joint-F_Cu.gbr')
    gaps={u:plot.nearest(front,NET,a,b,.1) for u,(_,a,b) in NEW.items()}
    assert min(row['gap_um'] for row in gaps.values())>=200,gaps
    # Compare the opposite 45-degree bend and the direct segment on fixed Gerber copper.
    alternatives={}
    for label,route in [('diagonal-first',[START,(END[0],19.25),END]),('direct',[START,END])]:
        alternatives[label]=dict(route_mm=route,length_mm=sum(math.dist(a,b) for a,b in zip(route,route[1:])),
            minimum_clearance=min((plot.nearest(front,NET,a,b,.1) for a,b in zip(route,route[1:])),key=lambda g:g['gap_um']))
    prior=misure.material('final')
    returns=prior['returns']
    assert [returns[p]['length_to_centre_mm'] for p in ('U7.8','U7.3')]==[.65,1.091421]
    assert prior['shared_return_mm']==0 and prior['TX1_edge_spacing_mm']==.3
    assert all(v['length_mm']==1.2 and v['gap']['gap_um']>=200 and v['uncovered_In1_um2']==0 for v in prior['TX1'].values())
    assert all(v==0 for r in prior['reference'].values() for v in r['ground_lands_uncovered_um2'].values())
    return dict(CC2_path_F_Cu=path,three_legs=sorted(legs),junction_to_joint_mm=lengths,junction_uuid=KEPT,
        gaps=gaps,fixed_artwork_screens=alternatives,planes=planes(board),drill=drill(),U7_returns=returns,
        TX1=prior['TX1'],TX1_edge_spacing_mm=prior['TX1_edge_spacing_mm'],U7_shared_return_mm=prior['shared_return_mm'])

def main():
    before=load(INPUT)
    base=groups(before)
    original=records((INPUT/NAME).read_text())
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    parent=read(PARENT/'drc.json')
    baseline=read(INPUT/'drc.json')
    assert len(pairs)==921 and sum(map(len,base.values()))==573
    with ZipFile(ROOT/'control.zip') as previous:
        for report,where in [(parent,'adopted'),(baseline,'final')]:
            assert json.loads(encode(misure.summary_drc(report)))==json.loads(previous.read(where+'/drc.json'))
        assert base==json.loads(previous.read('final/partitions.json'))
    assert signatures(parent)==signatures(read(ROOT/'archived-drc.json')) and counts(parent)==counts(baseline)
    parent_board=load(PARENT)
    common=groups(parent_board)
    for net in common.keys()|base.keys():
        a,b=common.get(net,[]),base.get(net,[])
        shared={u for row in a for u in row}&{u for row in b for u in row}
        assert {frozenset(row)&shared for row in a}-{frozenset()}=={frozenset(row)&shared for row in b}-{frozenset()}
    evidence={'adopted/drc.json':encode(misure.summary_drc(parent)),'final/partitions.json':encode(base),
              'final/pairs.json':encode(dict(historical=pairs,usb=USB))}
    stages={d.name:stage(d,base,original,pairs,evidence) for d in (INPUT,ROOT/'cut',FINAL,ROOT/'inverse')}
    assert stages['inverse']['pcb_sha256']==CONTROL
    nets=counts(parent).keys() & read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    assert len(nets)==23 and sum(counts(parent)[n] for n in nets)==34
    audit_u7.BOX=BOX
    occupancy={}
    for label,board in [('adopted',parent_board),('input',before),('final',load(FINAL))]:
        inventory=audit_u7.net_inventory(board,nets,counts(parent))
        evidence[label+'/usb-islands.json']=encode(inventory)
        occupancy[label]={n:sum(bool(row['window_objects']) for row in rows) for n,rows in inventory.items()}
    material=fabrication()
    arts={}
    with ZipFile(ROOT/'control-artwork.zip') as previous:
        for folder in (INPUT,FINAL):
            for sub in ('gerber','drill'):
                for path in (folder/sub).iterdir():
                    if path.suffix not in ('.gbr','.drl'): continue
                    data=normalized(path.read_bytes())
                    rel=str(path.relative_to(folder))
                    if folder==INPUT: assert previous.read('final/'+rel)==data
                    arts[folder.name+'/'+rel]=data
    assert len(arts)==16
    archive(ROOT/'artwork.zip',arts)
    archive(ROOT/'evidence.zip',evidence)
    write(ROOT/'summary.json',dict(control_sha256=CONTROL,adopted_sha256=sha(PARENT/NAME),manifest_sha256=MANIFEST,
          window_mm=BOX,stages=stages,adopted_signatures=sum(signatures(parent).values()),
          DRC_delta_control_vs_adopted=sorted((signatures(baseline)-signatures(parent)).elements()),
          sections_open_islands_touching_window=occupancy,material=material,
          evidence_sha256=sha(ROOT/'evidence.zip'),artwork_sha256=sha(ROOT/'artwork.zip')))

if __name__=='__main__': main()
