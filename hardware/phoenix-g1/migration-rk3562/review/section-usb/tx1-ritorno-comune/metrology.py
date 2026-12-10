"""Audit the reloaded stages against the adopted board, the A control and actual plots."""
from collections import Counter
import math
import shutil

import pcbnew as pcb

import artwork
import batch
import coupon
import copper_plot as plot
import export_geometry as gerber
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import counts, groups, sig
from package import archive, encode
from planes import REF, shape
from ritorno import (A_HASH, BOX, ELBOW, FAR, INPUT, JOIN, LAND, LAYOUT, PATH, RAIL,
                     ids_for, path_for, ROOT, SITE, TAIL, TRACE, VIA)
from run import load, read, write

def fixed_and_added(folder):
    old,new=load(INPUT),load(folder)
    artwork.verify_strokes(new,folder)
    refs={**REF,pcb.In1_Cu:pcb.In4_Cu,pcb.In4_Cu:pcb.In1_Cu}
    result={}
    objects={key(t):t for t in new.GetTracks()}
    for layer,name in ((pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')):
        a,b=[artwork.plotted_ground(d/'gerber'/f'phy-joint-{name}_Cu.gbr') for d in (INPUT,folder)]
        lost=pcb.SHAPE_POLY_SET(a)
        lost.BooleanSubtract(b)
        hits=[]
        count=0
        # The downstream tail remains physically fixed from JOIN to FAR.
        for t in old.GetTracks():
            uid=key(t)
            if isinstance(t,pcb.PCB_VIA) or uid in ELBOW or refs[t.GetLayer()]!=layer: continue
            if uid==TAIL: t=objects[TAIL]
            count+=1
            if lost.OutlineCount() and lost.BBox().Intersects(t.GetBoundingBox()):
                p=shape(t)
                p.BooleanIntersection(lost)
                if p.Area(): hits.append(dict(uuid=uid,net=t.GetNetname(),loss_um2=p.Area()/1e6))
        missing={}
        if name=='In4':
            for uid in ids_for(folder.name)+([TRACE] if TRACE in objects else []):
                t=shape(objects[uid])
                t.BooleanSubtract(b)
                missing[uid]=t.Area()/1e6
        if VIA in objects:
            land=pcb.SHAPE_POLY_SET()
            objects[VIA].TransformShapeToPolygon(land,layer,0,50,pcb.ERROR_OUTSIDE)
            assert land.Area()>0
            land.BooleanSubtract(b)
            assert land.Area()==0
        result[name]=dict(fixed_tracks=count,losses=sorted(hits,key=lambda r:r['uuid']),
                          new_uncovered_um2=missing,plane_loss_mm2=lost.Area()/1e12)
    return result

def measured(folder,with_ground):
    via_gaps={}
    tracks={}
    for layer in gerber.LAYERS:
        primitives=plot.parse(folder/'gerber'/f'phy-joint-{layer}_Cu.gbr')
        if layer=='B':
            probes=[(u,RAIL,a,b,.25) for u,a,b in zip(ids_for(folder.name),path_for(folder.name),path_for(folder.name)[1:])]
            if with_ground: probes.append((TRACE,'GND',SITE,LAND,.15))
            for u,net,a,b,r in probes:
                # Match a complete D01 operation with the requested aperture, ends and net.
                ab={(x,-y) for x,y in (a,b)}
                assert sum(p.kind=='track' and p.net==net and set(p.vertices)==ab and p.radius==r for p in primitives)==1
                tracks[u]=plot.nearest(primitives,net,a,b,r)
        if with_ground:
            loc=[(SITE[0],-SITE[1])]
            assert sum(p.net=='GND' and p.kind=='ViaPad' and p.vertices==loc and p.radius==.225 for p in primitives)==1
            via_gaps[layer]=dict(copper=plot.nearest(primitives,'GND',SITE,SITE,.225),
                                 land=plot.nearest(primitives,'GND',SITE,SITE,.100,lands=True))
            tx={}
            for pin,net in [('16','MUX_TX1_N'),('17','MUX_TX1_P')]:
                sites=[p.vertices[0] for p in primitives if p.net==net and p.kind=='ViaPad' and p.radius==.225
                       and math.dist(loc[0],p.vertices[0])<1]
                assert len(sites)==1
                tx[pin]=math.dist(loc[0],sites[0])
            assert max(tx.values())<=.810
            via_gaps[layer]['tx1_spacing_mm']=tx
            # The plated barrel removes material even where the GND plane has
            # no antipad. Check all projected tracks except the new terminal.
            terminal={(SITE[0],-SITE[1]),(LAND[0],-LAND[1])}
            others=[p for p in primitives if p.kind=='track' and
                    not (layer=='B' and p.net=='GND' and set(p.vertices)==terminal)]
            via_gaps[layer]['drill_to_other_strokes']=plot.nearest(others,'',SITE,SITE,.100)
            assert via_gaps[layer]['drill_to_other_strokes']['gap_um']>0
    pth=gerber.commands(folder/'drill','PTH')
    if with_ground:
        hit='X19.1Y-17.92'
        assert pth.count(hit)==1 and 'METRIC' in pth
        tool=next(t for t in reversed(pth[:pth.index(hit)]) if t.startswith('T') and 'C' not in t)
        assert tool+'C0.200' in pth
        pth.remove(hit)
    assert pth==gerber.commands(INPUT/'drill','PTH')
    assert gerber.commands(folder/'drill','NPTH')==gerber.commands(INPUT/'drill','NPTH')
    planes=fixed_and_added(folder)
    clear=min([r['gap_um'] for r in tracks.values()]+[r['copper']['gap_um'] for r in via_gaps.values()])
    hole=min((r['land']['gap_um'] for r in via_gaps.values()),default=None)
    ok=clear>=200 and (hole is None or hole>=250) and all(
        not p['losses'] and not any(p['new_uncovered_um2'].values()) for p in planes.values())
    return dict(passes=ok,minimum_gap_um=clear,minimum_drill_land_um=hole,track_clearances=tracks,
                via=via_gaps,reference=planes,excellon_added=['0.200 X19.1Y-17.92'] if with_ground else [])

def baseline_return():
    board=load(INPUT)
    c=board.GetConnectivity()
    cap=board.FindFootprintByReference('C1663').FindPadByNumber('2')
    connected={key(o) for o in c.GetConnectedItems(cap)}
    by_id={key(t):t for t in board.GetTracks()}
    sites=[xy(by_id[new_id(i+'-via')].GetPosition()) for i in ('17','16')]
    rows=[]
    for uid,t in by_id.items():
        if isinstance(t,pcb.PCB_VIA) and uid in connected and t.GetNetname()=='GND' and t.GetViaType()==pcb.VIATYPE_THROUGH:
            pos=xy(t.GetPosition())
            distances=[math.dist(pos,site) for site in sites]
            rows.append((max(distances),uid,pos,distances))
    _,uid,pos,dist=min(rows)
    prim=plot.parse(INPUT/'gerber'/'phy-joint-B_Cu.gbr')
    prior_gap=plot.nearest((p for p in prim if p.net==RAIL),'GND',SITE,SITE,.225)
    assert -94.48 < prior_gap['gap_um'] < -94.47
    return dict(closest_common_through_via=uid,site_mm=pos,spacing_P_N_mm=dist,trial_land_to_unmoved_rail=prior_gap)

def finish(stages,parent):
    artwork.verify_strokes(load(INPUT),INPUT)
    files={}
    pr,ar=(read(d/'drc.json') for d in (parent,INPUT))
    signatures=lambda d: Counter(map(sig,d['violations']))
    ps,asig=signatures(pr),signatures(ar)
    assert len(pr['unconnected_items'])==287 and counts(pr)==counts(ar)
    assert sum(ps.values())==121 and not ps-asig and len(list((asig-ps).elements()))==2
    assert {s[2][0][0] for s in asig-ps}=={new_id('17-via'),new_id('16-via')}
    files['drc-signatures.json']=encode({n:sorted(signatures(read(d/'drc.json')).elements())
                                    for n,d in [('adopted',parent)]+[(s,ROOT/s) for s in stages]})
    for s in stages:
        files[s+'/check.json']=encode(stages[s])
    allnets=set(read(ROOT/'prior-usb.json')['dedicated_pad_groups']) & counts(pr).keys()
    assert len(allnets)==23 and sum(counts(pr)[n] for n in allnets)==34
    batch.WINDOW=BOX
    for name,d in [('adopted',parent),('input',INPUT),('coupon',ROOT/'coupon')]:
        files[name+'/usb-groups.json']=encode(batch.window(load(d),allnets,counts(pr)))
    before,after=groups(load(parent)),groups(load(INPUT))
    for net in before.keys()|after.keys():
        p,a=before.get(net,[]),after.get(net,[])
        shared={u for g in p for u in g}&{u for g in a for u in g}
        assert {frozenset(g)&shared for g in p}-{frozenset()}=={frozenset(g)&shared for g in a}-{frozenset()}
    material={}
    for stage in ('rail','coupon','short-rail','short-coupon'):
        material[stage]=measured(ROOT/stage,stage.endswith('coupon'))
        files[stage+'/fabrication.json']=encode(material[stage])
    for name in ('cut','rail','coupon','undo','short-rail','short-coupon','short-undo'):
        files[name+'/before.json']=(ROOT/name/'before.json').read_bytes()
    archive(ROOT/'checks.zip',files)
    arts={}
    for n in ('input','rail','coupon','short-rail','short-coupon'):
        for sub in ('gerber','drill'):
            for f in (ROOT/n/sub).iterdir():
                if f.suffix not in ('.gbr','.drl'): continue
                arts[str(f.relative_to(ROOT))]=b''.join(line for line in f.read_bytes().splitlines(keepends=True)
                    if not any(t in line for t in (b'TF.CreationDate,',b'G04 Created by KiCad',b'; DRILL file KiCad')))
    assert len(arts)==40
    archive(ROOT/'artwork.zip',arts)
    summary={}
    for n,r in stages.items():
        summary[n]={k:v for k,v in r.items() if k not in ('partition_changes','open_by_net','changed_records')}
        summary[n]['changed_pad_nets']=sorted(r['partition_changes'])
        if n in material:
            path=path_for(n)
            summary[n]['rail_length_mm']=sum(math.dist(a,b) for a,b in zip(path,path[1:]))
            summary[n].update({k:material[n][k] for k in ('passes','minimum_gap_um','minimum_drill_land_um','reference')})
    selected=INPUT
    for name in ('coupon','short-coupon'):
        if material[name]['passes'] and material[name.replace('coupon','rail')]['passes']:
            selected=ROOT/name
            break
    shutil.copytree(selected,ROOT/'selected',ignore=shutil.ignore_patterns('*.json','gerber','drill'))
    write(ROOT/'summary.json',dict(stages=summary,parent_sha256=coupon.PARENT,control_sha256=A_HASH,
          inverse_sha256={n:sha(ROOT/n/NAME) for n in ('undo','short-undo')},selected=selected.name,selected_sha256=sha(selected/NAME),
          prior_ground=baseline_return(),manifest_sha256=sha(LAYOUT/'layout-c1612-r1503.json'),
          evidence={n:sha(ROOT/n) for n in ('artwork.zip','checks.zip')}))
