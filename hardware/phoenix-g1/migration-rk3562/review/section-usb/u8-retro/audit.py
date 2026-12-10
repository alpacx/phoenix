"""Measure exported artwork and validate every partition of each reloaded variant."""
from collections import Counter
import shutil

import pcbnew as pcb

import artwork
import audit_u7
import copper_plot as plot
import export_geometry as gerber
import trial
import verify_tx2
from audit_u7 import USB, normalized, pad, signatures
from back import BOX, CONTROL, CUT, FINAL, GND8, difference, ids, paths
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import counts, groups
from misure import summary_drc
from package import archive, encode
from planes import REF, shape
from run import LAYOUT, ROOT, cli, drc, check_connectivity, load, read, write
from tx2 import GND_VIA, PARENT

def expected(board,base,branches,cut):
    part={n:set(map(frozenset,rows)) for n,rows in base.items()}
    for label,contact,cap in [('p','U8.1','C603.2'),('n','U8.2','C604.2')]:
        if label not in branches: continue
        net=pad(board,contact).GetNetname()
        rows=part[net]
        a,b=[next(row for row in rows if key(pad(board,k)) in row) for k in (contact,cap)]
        assert a!=b
        rows.difference_update((a,b))
        rows.add(a|b)
    if cut:
        rows=part['GND']
        for k in ('U8.3','U8.8'):
            uid=key(pad(board,k))
            group=next(row for row in rows if uid in row)
            assert len(group)>1
            rows.remove(group)
            rows.update([group-{uid},frozenset([uid])])
    return part

def in_box(bounds):
    return all(BOX[0]<=x<=BOX[2] and BOX[1]<=y<=BOX[3] for x,y in bounds)

def plane_screen(b,folder,baseline,name,layer,added,via_ids):
    def fill(d): return artwork.plotted_ground(d/'gerber'/f'phy-joint-{name}_Cu.gbr')
    plane=fill(folder)
    lost=fill(baseline)
    lost.BooleanSubtract(plane)
    fixed=0
    hits={}
    exposed={}
    refs={**REF,pcb.In1_Cu:pcb.In4_Cu,pcb.In4_Cu:pcb.In1_Cu}
    for t in b.GetTracks():
        if isinstance(t,pcb.PCB_VIA) or refs[t.GetLayer()]!=layer: continue
        uid=key(t)
        if uid in added:
            trace=shape(t)
            trace.BooleanSubtract(plane)
            exposed[uid]=trace.Area()/1e6
        else:
            fixed+=1
            if lost.OutlineCount() and t.GetBoundingBox().Intersects(lost.BBox()):
                trace=shape(t)
                trace.BooleanIntersection(lost)
                if trace.Area(): hits[uid]=trace.Area()/1e6
    lands={}
    tracks=trial.objects(b)
    for uid in via_ids:
        poly=pcb.SHAPE_POLY_SET()
        tracks[uid].TransformShapeToPolygon(poly,layer,0,50,pcb.ERROR_OUTSIDE)
        poly.BooleanSubtract(plane)
        lands[uid]=poly.Area()/1e6
    return dict(fixed_tracks=fixed,loss_under_fixed_um2=hits,new_uncovered_um2=exposed,ground_land_uncovered_um2=lands)

def artwork_checks(folder,branches,offset):
    b=load(folder)
    artwork.verify_strokes(b,folder)
    vias={'g3':GND8,'g8':GND_VIA}
    tracks=trial.objects(b)
    geom=paths(offset)
    traces={}
    gaps={}
    trace_holes={}
    lengths={}
    primitives=plot.parse(folder/'gerber/phy-joint-B_Cu.gbr')
    holes=verify_tx2.drill_shapes(folder)
    lands={}
    courts={}
    for label in [*branches,*vias]:
        net,points=geom[label]
        chain=[]
        for i,(a,z) in enumerate(zip(points,points[1:])):
            u=new_id('back-u8-'+label+str(i))
            t=tracks[u]
            assert t.GetLayer()==pcb.B_Cu and t.GetNetname()==net and t.GetWidth()==200000 and trial.bounds(t,BOX)
            assert [tuple(xy(t.GetStart())),tuple(xy(t.GetEnd()))]==[a,z]
            gaps[u]=plot.nearest(primitives,net,a,z,.1)
            start,end=(a[0],-a[1]),(z[0],-z[1])
            gap,centre1,centre2=min((plot.segment_distance(start,end,h,j)-r-.1,h,j)
                                    for h,j,r,kind in holes if not (label in vias and h==j==end))
            trace_holes[u]=dict(gap_um=round(1000*gap,6),axis_gerber_mm=[centre1,centre2])
            chain.append(u)
        lengths[label]=sum(tracks[u].GetLength()/1e6 for u in chain)
        traces[label]=chain
        if label in vias:
            pin='U8.'+label[1:]
            assert tuple(xy(pad(b,pin).GetPosition()))==points[0]
            assert tuple(xy(tracks[vias[label]].GetPosition()))==points[-1]
            assert vias[label] in {key(t) for t in b.GetConnectivity().GetConnectedItems(pad(b,pin))}
    for ref in ['U8',*['C603' if s=='p' else 'C604' for s in branches]]:
        f=b.FindFootprintByReference(ref)
        assert f.GetLayer()==pcb.B_Cu
        if ref!='U8':
            assert f.GetOrientationDegrees()==-90
            polarity='P' if ref=='C603' else 'N'
            assert [f.FindPadByNumber(i).GetNetname() for i in ('1','2')]==['MUX_TX2_'+polarity,'USB_TX2_'+polarity]
        poly=f.GetCourtyard(pcb.B_Cu)
        bb=poly.BBox()
        # The footprint bbox also includes graphic stroke widths.
        body=f.GetBoundingBox(False,False)
        bounds=[xy(body.GetOrigin()),xy(body.GetEnd())]
        distances=[]
        missing=[]
        for other in b.GetFootprints():
            if key(other)==key(f): continue
            c=other.GetCourtyard(pcb.B_Cu)
            if c.OutlineCount(): distances.append((poly.GetClearance(c)/1e6,other.GetReference()))
            elif other.GetLayer()==pcb.B_Cu: missing.append(other.GetReference())
        courts[ref]=dict(bounds_mm=bounds,inside=in_box(bounds),polygon_bbox_mm=[xy(bb.GetOrigin()),xy(bb.GetEnd())],
                         nearest_mm=min(distances),missing_back_courtyards=sorted(missing))
        for p in f.Pads():
            x,y=xy(p.GetPosition())
            at=(x,-y)
            net=p.GetNetname() or 'N/C'
            feat,=[v for v in primitives if v.net==net and v.kind!='track' and plot.distance(at,at,v)<=0 and v.closed]
            edges=list(zip(feat.vertices,feat.vertices[1:]+feat.vertices[:1]))
            # N/C lands must be compared even with other unassigned lands.
            others=[v for v in primitives if v is not feat and (net=='N/C' or v.net!=net)]
            def edge_gap(a,z):
                return min((plot.distance(a,z,v)-feat.radius for v in others))
            gap=min(edge_gap(a,z) for a,z in edges)
            ignored={(11.2,-24.8),(11.27,-27.14)} if net=='GND' else set()
            lands[ref+'.'+p.GetNumber()]=dict(uuid=key(p),net=net,xy_mm=(x,y),gap_um=round(1000*gap,6),
                                              hole=verify_tx2.hole_gap(feat,holes,ignored))
    original=trial.drills(CONTROL)
    final=trial.drills(folder)
    assert original-final==Counter({('0.200','X9.91Y-27.15'):1,('0.200','X10.59Y-27.15'):1}) and not final-original
    commands=gerber.commands(CONTROL/'drill','PTH')
    assert [s for s in commands if s not in ('X9.91Y-27.15','X10.59Y-27.15')]==gerber.commands(folder/'drill','PTH')
    assert gerber.commands(CONTROL/'drill','NPTH')==gerber.commands(folder/'drill','NPTH')
    # No new copper off B.Cu. Entire non-plane inner plots differ only by removed via flashes.
    for layer in ('F','In1','In2','In3','In4'):
        def features(d):
            return Counter((v.net,v.kind,tuple(v.vertices),v.radius,v.closed) for v in plot.parse(d/'gerber'/f'phy-joint-{layer}_Cu.gbr'))
        assert not features(folder)-features(CONTROL),layer
    screens={}
    for source in (CONTROL,PARENT):
        changed=difference(ids(source),ids(folder))
        screens[source.name]={n:plane_screen(b,folder,source,n,l,changed,vias.values()) for n,l in [('In1',pcb.In1_Cu),('In4',pcb.In4_Cu)]}
    gap=min([v['gap_um'] for v in lands.values()]+[v['gap_um'] for v in gaps.values()])
    hole=min(v['hole']['gap_um'] for v in lands.values())
    skew=max(lengths[s] for s in branches)-min(lengths[s] for s in branches)
    return dict(length_mm=lengths,skew_mm=skew,clearance_um=gap,hole_land_um=hole,trace_holes=trace_holes,tracks=traces,land_checks=lands,track_clearances=gaps,
                removed_PTH=sorted(original-final),unchanged_NPTH=True,courtyards=courts,planes=screens,
                passes=(gap>=200 and hole>=250 and min(h['gap_um'] for h in trace_holes.values())>=250 and skew<=.020 and all(lengths[s]<=2.010 for s in branches)
                    and all(lengths[s]<=.820 for s in vias) and all(c['inside'] and c['nearest_mm'][0]>0 for c in courts.values())
                    and all(not pl['loss_under_fixed_um2'] and not any(pl['new_uncovered_um2'].values())
                            and not any(pl['ground_land_uncovered_um2'].values()) for both in screens.values() for pl in both.values())))

def selector_check(folder,previous):
    from verify_layout_delta import write_combined_layout
    selector=LAYOUT.parent/'usb-current-selector'
    common=LAYOUT/'runs/pmic-image-ldo-c468'/NAME
    config=read(selector/'verification.json')
    assert sha(common)==config['parent'] and sha(selector/NAME)==config['pcb_sha256']
    scratch=ROOT/'selector-check'
    scratch.mkdir(exist_ok=True)
    for f in trial.FILES: shutil.copyfile(folder/f,scratch/f)
    write_combined_layout(common,folder/NAME,selector/NAME,scratch/NAME)
    drc(scratch)
    check_connectivity(load(scratch),previous)
    a,z=(read(d/'drc.json') for d in (folder,scratch))
    assert signatures(a)==signatures(z) and counts(a)==counts(z)
    return dict(pairs=USB,previous=len(previous),sha256=sha(scratch/NAME))

def verify():
    baseline=groups(load(PARENT))
    previous=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    reference=signatures(read(ROOT/'archived-drc.json'))
    assert sum(reference.values())==121 and len(previous)==921
    nets=counts(read(PARENT/'drc.json')).keys() & read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    assert len(nets)==23
    audit_u7.BOX=BOX
    evidence={}
    arts={}
    stages={}
    for folder,labels in [(PARENT,''),(CONTROL,'pn'),(CUT,''),(ROOT/'nominal','pn'),(FINAL,'pn'),(ROOT/'inverse','pn'),(ROOT/'p','p'),(ROOT/'n','n')]:
        name=folder.name
        b=load(folder)
        part=groups(b)
        exp=expected(b,baseline,labels,folder==CUT)
        assert exp=={n:set(map(frozenset,rows)) for n,rows in part.items()},name
        membership={u:(net,i) for net,rows in part.items() for i,row in enumerate(rows) for u in row}
        assert all(membership[key(pad(b,a))]==membership[key(pad(b,z))] for a,z in previous)
        assert not b.FindFootprintByReference('R1104') and not b.FindFootprintByReference('R1105')
        report=read(folder/'drc.json')
        cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
        reloaded=read(folder/'reload.json')
        assert signatures(report)==signatures(reloaded) and counts(report)==counts(reloaded)
        assert all(report[k]==reloaded[k] for k in ('schematic_parity','ignored_checks'))
        assert signatures(report)==reference,name
        c=counts(report)
        assert len(c)==189 and sum(c.values())==287-len(labels)+2*(folder==CUT)
        stages[name]=dict(sha256=sha(folder/NAME),open=sum(c.values()),nets=len(c),islands=sum(map(len,part.values())),
                          drc=sum(reference.values()),previous=len(previous),selector=selector_check(folder,previous))
        for fname,data in [('partitions',part),('drc',summary_drc(report))]:
            evidence[name+'/'+fname+'.json']=encode(data)
        if folder in (PARENT,CONTROL,FINAL):
            evidence[name+'/usb-islands.json']=encode(audit_u7.net_inventory(b,nets,c))
        if (folder/'before.json').exists(): evidence[name+'/before.json']=(folder/'before.json').read_bytes()
        if name in ('nominal','combined','p','n'):
            cam=artwork_checks(folder,labels,0 if name=='nominal' else .030)
            assert cam['passes']==(name!='nominal'),name
            stages[name]['cam']=cam
        if (folder/'gerber').exists():
            for sub,ext in [('gerber','*.gbr'),('drill','*.drl')]:
                for f in (folder/sub).glob(ext): arts[name+'/'+sub+'/'+f.name]=normalized(f.read_bytes())
        write(ROOT/'summary.json',stages)
    original,merged=ids(PARENT),ids(FINAL)
    branches=[ids(ROOT/s) for s in ('p','n')]
    deltas=[difference(original,branch) for branch in branches]
    assert set.union(*deltas)==difference(original,merged)
    for branch,delta in zip(branches,deltas):
        assert all(branch.get(u)==merged.get(u) for u in delta)
    evidence['pairs.json']=encode(dict(adopted=previous,selector=USB))
    archive(ROOT/'evidence.zip',evidence)
    archive(ROOT/'artwork.zip',arts)
