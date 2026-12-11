"""Measure the swept copper and the ordinary refill on the exported six-layer artwork."""
import math
from collections import Counter
from zipfile import ZipFile

import pcbnew as pcb

import artwork
import cc_artwork as bands
import copper_plot as plot
import metrology
import trial
from audit import plane_screen
from audit_u7 import normalized
from bridge import A7, A7_SITE, BASE, B7, CC1, CC2, CC_SITE, CC_VIA, DM, DP, ENABLE, FINAL, NEW, OLD_CC, SITE
from coupon import key, point, xy
from measure import plane
from package import archive
from planes import REF, shape
from run import ROOT, export, load
from verify_tx2 import drill_shapes, hole_gap

def fixed_witness(track,before,after):
    # Bound round-off in the polygon boolean by integrating exact Gerber X/Y
    # sections. The box contains the complete track including both end caps.
    def loss(left,right,top,bottom):
        bands.LEFT,bands.RIGHT,bands.LOW,bands.HIGH=left,right,top,bottom
        return float(bands.area(bands.edges(before),bands.edges(after)))
    box=track.GetBoundingBox()
    total=loss(box.GetLeft()-10,box.GetRight()+10,box.GetTop()-10,box.GetBottom()+10)
    detail=dict(bbox_upper_um2=total,uuid=key(track),net=track.GetNetname(),
                endpoints_mm=[xy(track.GetStart()),xy(track.GetEnd())])
    if key(track)=='57ae9e72-b30f-5fe9-9384-09758f94edc5':
        assert detail['endpoints_mm']==[[7.2,20.55],[8.63,19.12]] and track.GetWidth()==200000
        # The square is centred on the track axis. Its half diagonal is < 0.1 mm.
        detail['inside_square_mm']=[7.43,20.30,7.45,20.32]
        detail['inside_square_loss_um2']=loss(7430000,7450000,20300000,20320000)
        assert detail['inside_square_loss_um2']==400
    return detail

def measure(folder,with_plus):
    artifacts={}
    with ZipFile(ROOT/'previous-art.zip') as prior:
        for side in (BASE,folder):
            export(side)
            artwork.verify_strokes(load(side),side)
            for path in [*(side/'gerber').glob('*.gbr'),*(side/'drill').glob('*.drl')]:
                rel=str(path.relative_to(side))
                data=normalized(path.read_bytes())
                if side==BASE: assert data==prior.read('combined/'+rel)
                artifacts[side.name+'/'+rel]=data
    assert len(artifacts)==16
    archive(ROOT/('artwork.zip' if with_plus else 'dm-artwork.zip'),artifacts)
    drill=Counter(drill_shapes(folder))
    previous=Counter(drill_shapes(BASE))
    def hit(site): return ((site[0],-site[1]),(site[0],-site[1]),.1,'PTH')
    added_hits=[CC_SITE,SITE] if with_plus else [SITE]
    removed_hits=[OLD_CC] if with_plus else []
    assert drill-previous==Counter(map(hit,added_hits)) and previous-drill==Counter(map(hit,removed_hits))
    assert artifacts['control/drill/phy-joint-NPTH.drl']==artifacts[folder.name+'/drill/phy-joint-NPTH.drl']
    board=load(folder)
    tracks=trial.objects(board)
    vias={CC2:(CC_VIA,CC_SITE),DM:(B7,SITE)}
    if not with_plus: del vias[CC2]
    layers={l:plot.parse(folder/'gerber'/f'phy-joint-{l}_Cu.gbr') for l in ('F','In1','In2','In3','In4','B')}
    metrics={}
    for net,(uid,site) in vias.items():
        via=tracks[uid]
        assert xy(via.GetPosition())==list(site) and via.GetDrillValue()==200000 and all(
            via.GetWidth(l)==450000 for l in board.GetEnabledLayers().CuStack())
        m=trial.margins(folder,net,site,.45)
        at=(site[0],-site[1])
        flash,=[p for p in layers['F'] if p.net==net and p.kind=='ViaPad' and p.vertices==[at]]
        m['other_drill_to_land']=hole_gap(flash,list(drill.elements()),{at})
        metrics[net]=m
    keep,=[z for z in board.FindFootprintByReference('J1').Zones() if z.GetIsRuleArea()]
    assert key(keep)=='8d7af7aa-0eed-440e-8f83-52f34269749a' and list(keep.GetLayerSet().Seq())==[pcb.F_Cu]
    nets=list(NEW) if with_plus else [ENABLE,CC1,DM]
    affected=set().union(*(NEW[n] for n in nets))
    front_left=min(tracks[u].GetBoundingBox().GetLeft() for u in affected if tracks[u].IsOnLayer(pcb.F_Cu))
    keepout_gap=(front_left-keep.Outline().BBox().GetRight())/1e6
    assert keepout_gap>0
    refs={n:plane_screen(board,folder,BASE,n,l,affected,[]) for n,l in [('In1',pcb.In1_Cu),('In4',pcb.In4_Cu)]}
    fills={l:plane(folder,n) for l,n in ((pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4'))}
    # Use isolated holes plotted at the actual via coordinates with the same project and fill.
    metrology.FINAL=folder
    cc1_end='d5d839da-4629-4e4a-ad53-45b094688677'
    assert xy(tracks[cc1_end].GetPosition())==[9.3,17] and tracks[cc1_end].GetNetname()==CC1
    metrology.JOIN={u:{'layer':'PTH'} for u in (B7,A7,cc1_end)}
    isolated=metrology.isolated_antipads()
    exempt={DM:[SITE,A7_SITE],CC1:[(9.3,17)]}
    if with_plus: exempt[CC2]=[CC_SITE]
    masks={}
    for layer,n in [(pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')]:
        fill=plane(isolated,n)
        for net,sites in exempt.items():
            mask=pcb.SHAPE_POLY_SET()
            for site in sites:
                ring=trial.containing_hole(fill,site)
                radii=[(ring.CPoint(i)-point(*site)).EuclideanNorm()/1e6 for i in range(ring.PointCount())]
                assert min(radii)>=.4249 and max(radii)<.431
                own=pcb.SHAPE_POLY_SET()
                own.AddOutline(ring)
                mask.BooleanAdd(own)
            masks[layer,net]=mask
    strokes={}
    lengths=Counter()
    for net in nets:
        row=NEW[net]
        for u,spec in row.items():
            if spec['layer']=='PTH': continue
            t=tracks[u]
            a,b=spec['start'],spec['end']
            assert [xy(t.GetStart()),xy(t.GetEnd())]==[list(a),list(b)] and t.GetWidth()==200000
            length=math.dist(a,b)
            lengths[net]+=length
            ref=REF[t.GetLayer()]
            sweep=shape(t)
            sweep.BooleanSubtract(fills[ref])
            raw=sweep.Area()/1e6
            if (ref,net) in masks: sweep.BooleanSubtract(masks[ref,net])
            strokes[u]=dict(net=net,layer=spec['layer'],length_mm=length,ref_uncovered_um2=raw,
                outside_own_terminal_um2=sweep.Area()/1e6,
                nearest=plot.nearest(layers[spec['layer'].split('.')[0]],net,a,b,.1))
    # Identify the two critical objects on F.Cu explicitly, irrespective of other same-net features.
    def vertices(a,b): return [(p[0],-p[1]) for p in (a,b)]
    plus=[vertices(s['start'],s['end']) for s in NEW[DP].values()]
    dm_front=[s for s in NEW[DM].values() if s['layer']=='F.Cu']
    dm_specs=[set(vertices(s['start'],s['end'])) for s in dm_front]
    launches=[p for p in layers['F'] if p.net==DM and p.kind=='track' and set(p.vertices) in dm_specs]
    if with_plus:
        corona,=[p for p in layers['F'] if p.net==CC2 and p.kind=='ViaPad' and p.vertices==[(CC_SITE[0],-CC_SITE[1])]]
    assert len(launches)==len(dm_specs)
    def gap(features): return round(1000*min(plot.distance(a,b,p)-.1 for a,b in plus for p in features),6)
    critical={'CC2':gap([corona]),'B7':gap(launches)} if with_plus else {}
    cu=min([m['land_copper_um'] for m in metrics.values()]+[r['nearest']['gap_um'] for r in strokes.values()])
    holes=min(min(m['hole_land_um'],m['other_drill_to_land']['gap_um']) for m in metrics.values())
    for n,r in refs.items():
        before=BASE/'gerber'/f'phy-joint-{n}_Cu.gbr'
        after=folder/'gerber'/before.name
        r['exact_bounds']={u:fixed_witness(tracks[u],before,after) for u in r['loss_under_fixed_um2']}
    tests=dict(critical=all(v>=205 for v in critical.values()),length=lengths[DP]<=1.755 and lengths[DM]<=2.525,
               min_copper=cu>=200,min_hole_land=holes>=250,
               reference=all(v['outside_own_terminal_um2']==0 for v in strokes.values()),
               fixed_reference=all(b['bbox_upper_um2']==0 for v in refs.values() for b in v['exact_bounds'].values()))
    return dict(vias=metrics,traces=strokes,fixed_reference=refs,length_mm=lengths,critical_um=critical,
                min_copper_um=cu,min_hole_land_um=holes,keepout_FCu_gap_lower_bound_mm=keepout_gap,
                drill_added=added_hits,drill_removed=removed_hits,NPTH_identical=True,tests=tests,passes=all(tests.values()))
