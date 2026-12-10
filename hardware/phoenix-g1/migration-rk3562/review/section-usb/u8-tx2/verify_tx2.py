"""Audit topological deltas, all changed copper and both plotted reference planes."""
from collections import Counter
import json
import math
import re
from zipfile import ZipFile

import pcbnew as pcb

import artwork
import audit_u7
import copper_plot as plot
import export_geometry as gerber
import trial
from audit_u7 import USB, normalized, pad, signatures
from coupon import NAME, key, point, sha, xy
from coupon_verify import counts, groups
from mechanical import immutable
from misure import summary_drc
from package import archive, encode
from planes import REF, shape, terminal
from run import INPUT, LAYOUT, ROOT, check_connectivity, load, read, records, write
from tx2 import BOX, BRANCH, CONTROL, GND, GND_VIA, MANIFEST, NOMINAL_P, OLD, PARENT, PRESCRIBED, SOURCE, branch_geometry, geometry

U8_8_VIA = '693c6fad-3cf2-49e0-8879-e65612ed276b'
TRUNK = 'bbe209f3-bc9c-4325-b4c8-50f0de1953d4'
BRANCHES = {'nominal-p':'p','nominal-pn':'pn','omit-n':'p','omit-p':'n','p-original':'p','p':'p','n':'n','combined':'pn'}

def topology(name, base, old_records, pairs, evidence):
    folder=ROOT/name
    board=load(folder)
    part=groups(board)
    labels=BRANCHES.get(name,'')
    expected={n:set(map(frozenset,rows)) for n,rows in base.items()}
    altered=set()
    if name not in ('input','inverse'):
        altered=set(OLD)|{GND_VIA}
        if name!='cut': altered.update(geometry())
    lost=[]
    merged=[]
    if name=='cut':
        uid=key(pad(board,'U8.3'))
        rows=expected['GND']
        before=next(row for row in rows if uid in row)
        assert len(before)>1
        rows.remove(before)
        rows.update([before-{uid},frozenset([uid])])
        lost=['U8.3']
    for label in labels:
        ref,uid,_,_,_,pin,*_=BRANCH[label]
        net='USB_TX2_'+label.upper()
        rows=expected[net]
        pins=[key(pad(board,p)) for p in (pin,ref+'.2')]
        a,b=[next(row for row in rows if u in row) for u in pins]
        assert a!=b
        rows.difference_update([a,b])
        rows.add(a|b)
        merged.append([pin,ref+'.2'])
        altered.update({uid,*branch_geometry(label)})
    assert {n:set(map(frozenset,rows)) for n,rows in part.items()}==expected
    members={u:(n,i) for n,rows in part.items() for i,row in enumerate(rows) for u in row}
    def joined(a,b): return members[key(pad(board,a))]==members[key(pad(board,b))]
    for label,contact,mux in [('p','J1.B2','U6.21'),('n','J1.B3','U6.20')]:
        ref,_,_,_,_,pin,*_=BRANCH[label]
        assert not joined(contact,pin) and not joined(mux,ref+'.1') and joined(pin,ref+'.2')==(label in labels)
    failures=[pair for pair in pairs if not joined(*['R1104.1' if p=='U14.2' else p for p in pair])]
    assert all(joined(*p) for p in USB)
    if name!='cut': check_connectivity(board,pairs)
    report=read(folder/'drc.json')
    control=read(INPUT/'drc.json')
    opens=counts(control)
    if lost: opens['GND']+=1
    for label in labels: opens['USB_TX2_'+label.upper()]-=1
    assert counts(report)==opens and all(report[s]==control[s] for s in ('schematic_parity','ignored_checks'))
    before,after=map(signatures,(control,report))
    assert not before-after
    extra=sorted((after-before).elements())
    expected_extra={}
    if name in ('prescribed','nominal-p','nominal-pn'):
        expected_extra['clearance']={GND_VIA,TRUNK}
    if name in ('p-original','nominal-p','nominal-pn'):
        for violation in ('hole_clearance','shorting_items','solder_mask_bridge'):
            expected_extra[violation]={'885865ae-5cc0-4813-85d8-678fecf78105','d9a619a6-165a-4b7d-b0bf-c1019d8181ff'}
    assert len(extra)==len(expected_extra)
    for violation,severity,items in extra:
        assert severity=='error' and {row[0] for row in items}==expected_extra[violation]
    rec=records((folder/NAME).read_text())
    assert {u for u in rec.keys()|old_records.keys() if rec.get(u)!=old_records.get(u)}==altered
    assert immutable(folder/NAME)==immutable(INPUT/NAME)
    assert all(sha(folder/f)==sha(INPUT/f) for f in trial.FILES)
    if name in SOURCE: evidence[name+'/before.json']=(folder/'before.json').read_bytes()
    evidence[name+'/drc.json']=encode(summary_drc(report))
    evidence[name+'/partitions.json']=encode(part)
    return dict(sha256=sha(folder/NAME),opens=sum(opens.values()),nets=len(opens),islands=sum(map(len,part.values())),
                signatures=sum(after.values()),added=extra,lost_pads=lost,merged_pairs=merged,
                previous_passed=len(pairs)-len(failures),previous_failed=failures,usb_passed=4,changed_objects=sorted(altered))

def drill_shapes(folder):
    shapes=[]
    for kind in ('PTH','NPTH'):
        commands=gerber.commands(folder/'drill',kind)
        assert 'METRIC' in commands
        tools={t:float(d) for t,d in (s.split('C') for s in commands if re.fullmatch(r'T\d+C[.\d]+',s))}
        for cmd in commands:
            if cmd in tools:
                radius=tools[cmd]/2
            elif cmd.startswith('X'):
                ends=[(float(x),float(y)) for x,y in re.findall(r'X([-0-9.]+)Y([-0-9.]+)',cmd)]
                assert len(ends)==(2 if 'G85' in cmd else 1)
                shapes.append((ends[0],ends[-1],radius,kind))
    return shapes

def hole_gap(land,drills,own_sites):
    # All pre-existing PTH/NPTH holes and slots count, except explicit same-net
    # local vias. Including remote same-net holes gives a conservative bound.
    rows=[(plot.distance(a,b,land)-r,a,b,r,kind) for a,b,r,kind in drills
          if not (a==b and a in own_sites and kind=='PTH')]
    gap,a,b,r,kind=min(rows)
    return dict(gap_um=round(gap*1000,6),axis_gerber_mm=[a,b],drill_mm=2*r,kind=kind)

def pads_courtyards(board,label,back,drills,sites):
    ref=BRANCH[label][0]
    cap=board.FindFootprintByReference(ref)
    court=cap.GetCourtyard(pcb.B_Cu)
    assert court.OutlineCount()==1
    distances=[]
    missing=[]
    for f in board.GetFootprints():
        if key(f)==key(cap): continue
        other=f.GetCourtyard(pcb.B_Cu)
        if other.OutlineCount(): distances.append((court.GetClearance(other)/1e6,f.GetReference()))
        elif f.GetLayer()==pcb.B_Cu: missing.append(f.GetReference())
    pins={}
    for i in ('1','2'):
        p=cap.FindPadByNumber(i)
        x,y=xy(p.GetPosition())
        net=p.GetNetname()
        assert net==('MUX_TX2_' if i=='1' else 'USB_TX2_')+label.upper()
        feat,=[v for v in back if v.net==net and v.kind!='track' and plot.distance((x,-y),(x,-y),v)<=0]
        assert feat.closed and feat.radius>0
        # The 0402 flash is a convex rectangle expanded by its rounding radius.
        edges=zip(feat.vertices,feat.vertices[1:]+feat.vertices[:1])
        gaps=[plot.nearest(back,net,(a[0],-a[1]),(b[0],-b[1]),feat.radius) for a,b in edges]
        pins[i]=dict(net=net,xy_mm=(x,y),uuid=key(p),nearest_foreign=min(gaps,key=lambda g:g['gap_um']),
                     foreign_drill=hole_gap(feat,drills,sites.get(net,set())))
    return dict(nearest_courtyard_mm=min(distances),unmodelled_B_courtyards=sorted(missing),pads=pins)

def fabrication(name,base_planes):
    folder=ROOT/name
    b=load(folder)
    ts=trial.objects(b)
    labels=BRANCHES.get(name,'')
    path=PRESCRIBED if name in ('prescribed','nominal-p','nominal-pn') else GND
    vias={'GND':path[-1], **{'USB_TX2_'+l.upper():BRANCH[l][-2] for l in labels}}
    artwork.verify_strokes(b,folder)
    hits=trial.drills(folder)
    original=trial.drills(INPUT)
    def hit(site): return ('0.200',f'X{site[0]}Y{-site[1]}')
    assert original-hits==Counter([hit((9.8,27.2))]) and hits-original==Counter(hit(site) for site in vias.values())
    assert gerber.commands(INPUT/'drill','NPTH')==gerber.commands(folder/'drill','NPTH')
    drills=drill_shapes(folder)
    sites={net:{(x,-y)} for net,(x,y) in vias.items()}
    layers={}
    routes=geometry(path)
    for label in labels: routes.update(branch_geometry(label,NOMINAL_P if label=='p' and name in ('p-original','nominal-p','nominal-pn') else None))
    gap=[]
    holes=[]
    screens={}
    caps={}
    for layer in gerber.LAYERS:
        file=folder/f'gerber/phy-joint-{layer}_Cu.gbr'
        primitives=plot.parse(file)
        local={}
        for net,site in vias.items():
            flash,=[p for p in primitives if p.kind=='ViaPad' and p.net==net and p.vertices==[(site[0],-site[1])]]
            assert flash.radius==.225
            g=plot.nearest(primitives,net,site,site,.225)
            h=plot.nearest(primitives,net,site,site,.1,lands=True)
            reverse=hole_gap(flash,drills,sites[net])
            local[net]=dict(land=g,hole_to_foreign_land=h,foreign_hole_to_land=reverse)
            holes.append(reverse['gap_um'])
            holes.append(h['gap_um'])
            gap.append(g['gap_um'])
        for uid,(net,l,a,z) in routes.items():
            if l!=layer+'.Cu': continue
            assert xy(ts[uid].GetStart())==list(a) and xy(ts[uid].GetEnd())==list(z) and ts[uid].GetWidth()==200000
            g=plot.nearest(primitives,net,a,z,.1)
            local[uid]=g
            gap.append(g['gap_um'])
        if layer=='B':
            for label in labels:
                caps[label]=pads_courtyards(b,label,primitives,drills,sites)
                holes.extend(r['foreign_drill']['gap_um'] for r in caps[label]['pads'].values())
                gap.extend(r['nearest_foreign']['gap_um'] for r in caps[label]['pads'].values())
        layers[layer]=local
    refs={**REF,pcb.In1_Cu:pcb.In4_Cu,pcb.In4_Cu:pcb.In1_Cu}
    for layer,n in ((pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')):
        fill=artwork.plotted_ground(folder/f'gerber/phy-joint-{n}_Cu.gbr')
        # This isolated PTH uses the same dimensions, clearance rule and plotter.
        uid='446a7166-edbd-411f-8f1e-616d48cbd785'
        template_pos=ts[uid].GetPosition()
        assert ts[uid].GetWidth(layer)==450000 and ts[uid].GetDrillValue()==200000
        template,r=terminal(fill,xy(template_pos))
        lost=pcb.SHAPE_POLY_SET(base_planes[n])
        lost.BooleanSubtract(fill)
        changed=set(routes)
        fixed_loss={}
        count=0
        uncovered={}
        for t in b.GetTracks():
            if isinstance(t,pcb.PCB_VIA) or refs[t.GetLayer()]!=layer: continue
            u=key(t)
            if u not in changed:
                count+=1
                if lost.OutlineCount() and lost.BBox().Intersects(t.GetBoundingBox()):
                    p=shape(t)
                    p.BooleanIntersection(lost)
                    if p.Area(): fixed_loss[u]=p.Area()/1e6
                continue
            p=shape(t)
            p.BooleanSubtract(fill)
            net=t.GetNetname()
            if net!='GND':
                own=pcb.SHAPE_POLY_SET(template)
                own.Move(point(*vias[net])-template_pos)
                p.BooleanSubtract(own)
            uncovered[u]=p.Area()/1e6
        gnd_lands={}
        for pin,u in [('U8.3',GND_VIA),('U8.8',U8_8_VIA)]:
            assert u in {key(t) for t in b.GetConnectivity().GetConnectedItems(pad(b,pin))}
            land=pcb.SHAPE_POLY_SET()
            ts[u].TransformShapeToPolygon(land,layer,0,50,pcb.ERROR_OUTSIDE)
            land.BooleanSubtract(fill)
            gnd_lands[pin]=land.Area()/1e6
        for net,site in vias.items():
            if net=='GND': continue
            # Distance from the drill centre to the actual plotted foreign plane.
            gerber.POINT=(site[0],-site[1])
            gerber.RAIL=net
            import cam
            layer_scan=cam.measure_layer(folder/f'gerber/phy-joint-{n}_Cu.gbr')
            g=layer_scan['by_feature']['plane']['land_to_copper_um']
            layers[n][net]['plane_gap_um']=g
            gap.append(g)
        screens[n]=dict(fixed_tracks=count,fixed_loss_um2=fixed_loss,launch_uncovered_outside_own_um2=uncovered,
                        ground_lands_uncovered_um2=gnd_lands,template_radius_mm=r)
    returns={}
    for pin,site,chain,u in [('U8.3',path[-1],path,GND_VIA),('U8.8',(11.2,24.8),[(11,25.6),(11,25),(11.2,24.8)],U8_8_VIA)]:
        assert xy(pad(b,pin).GetPosition())==list(chain[0]) and xy(ts[u].GetPosition())==list(site)
        segments=[]
        for a,z in zip(chain,chain[1:]):
            t,=[t for t in b.GetTracks() if t.GetNetname()=='GND' and t.GetLayer()==pcb.F_Cu and
                not isinstance(t,pcb.PCB_VIA) and {tuple(xy(t.GetStart())),tuple(xy(t.GetEnd()))}=={a,z}]
            segments.append(key(t))
        returns[pin]=dict(via=u,xy=site,segments=segments,length_mm=sum(math.dist(a,z) for a,z in zip(chain,chain[1:])))
    assert not set(returns['U8.3']['segments'])&set(returns['U8.8']['segments'])
    lengths={l:sum(math.dist(a,z) for net,layer,a,z in branch_geometry(l,NOMINAL_P if l=='p' and name in ('p-original','nominal-p','nominal-pn') else None).values()) for l in labels}
    passed=(min(gap)>=200 and min(holes)>=250 and returns['U8.3']['length_mm']<=1 and all(v<=1.60 for v in lengths.values())
            and max(lengths.values(),default=0)-min(lengths.values(),default=0)<=.020
            and all(c['nearest_courtyard_mm'][0]>0 for c in caps.values())
            and all(not row['fixed_loss_um2'] and not any(row['launch_uncovered_outside_own_um2'].values())
                    and not any(row['ground_lands_uncovered_um2'].values()) for row in screens.values()))
    return dict(passes=passed,layers=layers,min_copper_um=min(gap),min_hole_land_um=min(holes),drill_removed=sorted(original-hits),
                drill_added=sorted(hits-original),caps=caps,planes=screens,returns=returns,length_mm=lengths,
                via_edge_spacing_mm=round(math.dist(BRANCH['p'][-2],BRANCH['n'][-2])-.45,6) if len(labels)==2 else None)

def main():
    before=load(INPUT)
    base=groups(before)
    original=records((INPUT/NAME).read_text())
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    adopted=read(PARENT/'drc.json')
    baseline=read(INPUT/'drc.json')
    assert len(pairs)==921 and sum(map(len,base.values()))==573
    with ZipFile(ROOT/'cc2-evidence.zip') as z:
        assert base==json.loads(z.read('final/partitions.json'))
        for report,where in [(adopted,'adopted'),(baseline,'final')]:
            assert json.loads(encode(summary_drc(report)))==json.loads(z.read(where+'/drc.json'))
    assert signatures(adopted)==signatures(read(ROOT/'archived-drc.json'))
    assert counts(adopted)==counts(baseline) and sum(signatures(adopted).values())==121
    adopted_board=load(PARENT)
    common=groups(adopted_board)
    for n in common.keys()|base.keys():
        a,b=common.get(n,[]),base.get(n,[])
        shared={u for row in a for u in row}&{u for row in b for u in row}
        assert {frozenset(r)&shared for r in a}-{frozenset()}=={frozenset(r)&shared for r in b}-{frozenset()}
    evidence={'adopted/drc.json':encode(summary_drc(adopted)),'adopted/partitions.json':encode(common),
              'pairs.json':encode(dict(historical=pairs,usb=USB))}
    stages={name:topology(name,base,original,pairs,evidence) for name in ['input',*SOURCE]}
    assert stages['inverse']['sha256']==CONTROL
    planes={n:artwork.plotted_ground(INPUT/f'gerber/phy-joint-{n}_Cu.gbr') for n in ('In1','In4')}
    material={}
    arts={}
    with ZipFile(ROOT/'cc2-artwork.zip') as prev:
        for name in ('input','prescribed','nominal-p','nominal-pn','gnd','p-original','p','n','combined'):
            folder=ROOT/name
            if name!='input': material[name]=fabrication(name,planes)
            for sub in ('gerber','drill'):
                for path in (folder/sub).iterdir():
                    if path.suffix not in ('.gbr','.drl'): continue
                    data=normalized(path.read_bytes())
                    rel=str(path.relative_to(folder))
                    if name=='input': assert prev.read('final/'+rel)==data
                    arts[name+'/'+rel]=data
    assert len(arts)==72
    assert {s for s,v in material.items() if v['passes']}=={'gnd','p','n','combined'}
    assert stages['omit-p']['sha256']==stages['n']['sha256'] and stages['omit-n']['sha256']==stages['p']['sha256']
    audit_u7.BOX=BOX
    nets=counts(adopted).keys() & read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    assert len(nets)==23 and sum(counts(adopted)[n] for n in nets)==34
    for name,b,report in [('adopted',adopted_board,adopted),('input',before,baseline),('combined',load(ROOT/'combined'),read(ROOT/'combined/drc.json'))]:
        evidence[name+'/usb-islands.json']=encode(audit_u7.net_inventory(b,nets,counts(report)))
    archive(ROOT/'evidence.zip',evidence)
    archive(ROOT/'artwork.zip',arts)
    write(ROOT/'summary.json',dict(control_sha256=CONTROL,adopted_sha256=sha(PARENT/NAME),manifest_sha256=MANIFEST,
          stages=stages,material=material,window_mm=BOX,adopted_to_input_added=sorted((signatures(baseline)-signatures(adopted)).elements()),
          evidence_sha256=sha(ROOT/'evidence.zip'),artwork_sha256=sha(ROOT/'artwork.zip')))

if __name__=='__main__': main()
