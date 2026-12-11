"""Measure explicit copper, PTH, reference polygons and in-window alternatives."""
import math
from collections import Counter
from zipfile import ZipFile

import pcbnew as pcb

import artwork
from contours import compare
import copper_plot as plot
import trial
from audit import plane_screen
from audit_u7 import normalized, pad
from coupon import NAME, key, xy
from coupon_a7 import A, B, BEND, BOX, DM, LAUNCH, OLD, PATH, POWER, RAIL, SITE, START, TRACES, VIA
from measure import plane
from package import archive
from run import ROOT, export, load, write
from verify_tx2 import drill_shapes, hole_gap

def measurements():
    arts={}
    for folder in (A,RAIL,B):
        export(folder)
        artwork.verify_strokes(load(folder),folder)
        for f in [*(folder/'gerber').glob('*.gbr'),*(folder/'drill').glob('*.drl')]:
            arts[f'{folder.name}/{f.relative_to(folder)}']=normalized(f.read_bytes())
    assert len(arts)==24
    with ZipFile(ROOT/'previous-art.zip') as h:
        for path,data in arts.items():
            if path.startswith('control/'):
                assert data==h.read(path.replace('control/','combined/'))
                assert (arts[path.replace('control/','rail/')]==data)==('In3_Cu' not in path)
    # Plated and unplated slots retain their endpoints, tool and multiplicity.
    a,b=Counter(drill_shapes(A)),Counter(drill_shapes(B))
    site=(SITE[0],-SITE[1])
    assert not a-b and b-a==Counter({(site,site,.1,'PTH'):1})
    assert arts['control/drill/phy-joint-NPTH.drl']==arts['combined/drill/phy-joint-NPTH.drl']
    board=load(B)
    tracks=trial.objects(board)
    layers={l:plot.parse(B/'gerber'/f'phy-joint-{l}_Cu.gbr') for l in ('F','In1','In2','In3','In4','B')}
    metrics=trial.margins(B,DM,SITE,.450)
    def land(layer,net,center):
        v,=[p for p in layers[layer] if p.net==net and p.kind=='ViaPad' and p.vertices==[center]]
        assert v.radius==.225
        return v
    def to_round(primitive):
        return round(1000*(plot.distance(site,site,primitive)-.225),6)
    rail=[p for p in layers['In3'] if p.net==POWER and p.kind=='track']
    gaps={'rail':min(map(to_round,rail))}
    for net,center in [('GND',(9.3,-20.3)),('USB_DP',(8.97,-19.68))]:
        gaps[net]=to_round(land('B',net,center))
    front=layers['F']
    segments={}
    for u,v in {**TRACES,**LAUNCH}.items():
        start,end=v['start'],v['end']
        layer=v['layer'].split('.')[0]
        ends={(start[0],-start[1]),(end[0],-end[1])}
        stroke,=[p for p in layers[layer] if p.net==v['net'] and p.kind=='track' and set(p.vertices)==ends]
        assert stroke.radius==.1
        segments[u]=dict(net=v['net'],width_mm=.2,length_mm=math.dist(start,end),
            copper=plot.nearest(layers[layer],v['net'],start,end,.1),
            nearest_drill=hole_gap(stroke,list(b.elements()),{site} if u in LAUNCH else set()))
    via_to_drills=hole_gap(land('B',DM,site),list(b.elements()),{site})
    # Polygon of the rail symmetric difference must fit the delegated rectangle.
    # Shared vertical tails have identical swept width and endpoints at the splice.
    def swept(items):
        from planes import shape
        out=pcb.SHAPE_POLY_SET()
        for item in items:
            out.BooleanAdd(shape(item))
        return out
    old_board=load(A)
    old=swept([trial.objects(old_board)[OLD]])
    new=swept([tracks[u] for u in TRACES])
    extents={}
    for label,first,last in [('removed',old,new),('added',new,old)]:
        diff=pcb.SHAPE_POLY_SET(first)
        diff.BooleanSubtract(last)
        bounds=diff.BBox()
        corners=[xy(bounds.GetOrigin()),xy(bounds.GetEnd())]
        assert all(BOX[0]<=x<=BOX[2] and BOX[1]<=y<=BOX[3] for x,y in corners)
        extents[label]=corners
    refs={}
    for folder in (RAIL,B):
        bd=load(folder)
        refs[folder.name]={n:plane_screen(bd,folder,A,n,l,TRACES.keys()|LAUNCH.keys(),[])
                           for n,l in [('In1',pcb.In1_Cu),('In4',pcb.In4_Cu)]}
    # All-layer calibration removes adjoining voids to isolate this terminal.
    trial.POSE=B
    trial.VIA=VIA
    trial.metrology_coupon()
    u,=LAUNCH
    trial.NEW=SITE
    terminal=trial.terminal_void(plane(B,'In1'),tracks[u],SITE,.425,'In1')
    first=ROOT/'calibration/gerber/phy-joint-In1_Cu.gbr'
    last=B/'gerber/phy-joint-In1_Cu.gbr'
    terminal['exact_plot_comparison']=compare(tracks[u],first,last)
    arts['calibration/gerber/phy-joint-In1_Cu.gbr']=normalized(first.read_bytes())
    archive(ROOT/'artwork.zip',arts)
    # Distinguish the changed rail inside the window and inherited remote
    # clearance holes under its two geometrically identical tails.
    field={}
    for folder in (A,RAIL,B):
        bd=load(folder)
        rail_objects=trial.objects(bd)
        selected=[OLD] if folder==A else list(TRACES)
        projection=swept([rail_objects[i] for i in selected])
        projection.BooleanSubtract(plane(folder,'In4'))
        bounds=[]
        for i in range(projection.OutlineCount()):
            bb=projection.COutline(i).BBox()
            bounds.append([xy(bb.GetOrigin()),xy(bb.GetEnd())])
        field[folder.name]=dict(uncovered_entire_um2=projection.Area()/1e6,
                                bounds_mm=sorted(bounds))
    assert field[A.name]==field[RAIL.name]==field[B.name]
    tail_bounds=field[B.name]['bounds_mm']
    assert all(end[1]<BOX[1] or start[1]>BOX[3] for start,end in tail_bounds)
    probes={}
    for a_pin,z_pin in [('J1.A7','U9.2'),('J1.B6','J1.A6'),('U7.1','C601.2'),('U8.1','C603.2'),
                        ('J1.B11','U7.4'),('J1.A11','U8.4')]:
        p,q=pad(board,a_pin),pad(board,z_pin)
        probes[a_pin+'-'+z_pin]=dict(uuid=[key(p),key(q)],xy_mm=[xy(p.GetPosition()),xy(q.GetPosition())],
            projected_gap=plot.nearest(front,p.GetNetname(),xy(p.GetPosition()),xy(q.GetPosition()),.1))
    u92=xy(pad(board,'U9.2').GetPosition())
    # Straight centerline projections on each routing layer include remote pads
    # only on their actual layer. Inner/back results screen copper, not endpoints.
    from_via={name:plot.nearest(art,DM,SITE,u92,.1) for name,art in layers.items() if name in ('F','B','In2','In3')}
    adjacent={u:dict(net=tracks[u].GetNetname(),layer=tracks[u].GetLayerName(),start=xy(tracks[u].GetStart()),
                     end=xy(tracks[u].GetEnd())) for u in sorted(set().union(*[
                         set(screen['loss_under_fixed_um2']) for by_layer in refs.values() for screen in by_layer.values()]))}
    # Different accesses on the unmodified rail are projections only. Use its
    # actual plotted stroke and the two neighbouring PTH flashes on B.Cu.
    original=plot.parse(A/'gerber/phy-joint-In3_Cu.gbr')
    prior,=[p for p in original if p.net==POWER and p.kind=='track' and
            set(p.vertices)=={(8.4,-17.1),(8.4,-23.35)} and p.radius==.1]
    alternatives={}
    for x,y in [SITE,(8.20,20.26),(8.635,20.48)]:
        at=(x,-y)
        def clearance(p):
            return round(1000*(plot.distance(at,at,p)-.225),6)
        alternatives[str((x,y))]=dict(original_rail_um=clearance(prior),
            ground_um=clearance(land('B','GND',(9.3,-20.3))),
            dp_um=clearance(land('B','USB_DP',(8.97,-19.68))),
            front_mm=math.dist(START,(x,y)))
    launch_length=segments[next(iter(LAUNCH))]['length_mm']
    rail_length=sum(segments[u]['length_mm'] for u in TRACES)
    # Existing drills are tested against the new land, and the new drill against all foreign lands.
    tests=dict(critical_gaps=gaps['rail']>=300 and min(gaps['GND'],gaps['USB_DP'])>=210,
               trace_clearance=min(v['copper']['gap_um'] for v in segments.values())>=200,
               via_clearance=metrics['land_copper_um']>=200,drill_land=min(via_to_drills['gap_um'],metrics['hole_land_um'])>=250,
               length=launch_length<=.736 and rail_length-math.dist(PATH[0],PATH[-1])<=.332,
               changed_rail_reference=all(all(layers['In4']['new_uncovered_um2'][u]==0 for u in BEND) for layers in refs.values()),
               launch_reference=terminal['exact_plot_comparison']['upper_um2']==0,
               fixed_reference=all(not sc['loss_under_fixed_um2'] for layers in refs.values() for sc in layers.values()))
    write(ROOT/'geometry.json',dict(criteria=tests,passes=all(tests.values()),launch_mm=launch_length,
         rail_mm=rail_length,added_rail_mm=rail_length-math.dist(PATH[0],PATH[-1]),rail_changed_bounds_mm=extents,
         rail_and_neighbour_gaps_um=gaps,segments=segments,via=metrics,existing_drill_to_new_land=via_to_drills,
         references=refs,full_rail_reference=field,whole_rail_covered=field[B.name]['uncovered_entire_um2']==0,affected_fixed=adjacent,launch_void=terminal,new_drill_mm=[*SITE,.2],projections=probes,
         alternatives_on_A=alternatives,from_landing_toward_U92=from_via))

if __name__=='__main__':
    measurements()
