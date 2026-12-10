"""Measure full copper widths and return planes on A/B CAM exports."""
import pcbnew as pcb

import artwork
import copper_plot as plot
import trial
from audit import plane_screen
from audit_u7 import normalized
from coupon import xy
from measure import exempt_hole, plane
from package import archive
from pg import BOX, ENDS, FINAL, GND, INPUT, NEW, PATH, PG, RAIL, ROOT, TAP
from planes import shape
from run import export, load
from verify_tx2 import drill_shapes

def geometry(old):
    art={}
    boards={}
    tracks={}
    for folder in (INPUT,FINAL):
        export(folder)
        b=boards[folder]=load(folder)
        tracks[folder]=trial.objects(b)
        artwork.verify_strokes(b,folder)
        for sub,ext,count in [('gerber','gbr',6),('drill','drl',2)]:
            files=sorted((folder/sub).glob('*.'+ext))
            assert len(files)==count
            for f in files:
                art[f'{folder.name}/{sub}/{f.name}']=normalized(f.read_bytes())
    for name in ('phy-joint-PTH.drl','phy-joint-NPTH.drl'):
        assert art[f'input/drill/{name}']==art[f'combined/drill/{name}']
    archive(ROOT/'artwork.zip',art)
    rail={}
    for folder in (INPUT,FINAL):
        tr=tracks[folder][RAIL]
        fill=plane(folder,'In1')
        sweep=shape(tr)
        sweep.BooleanSubtract(fill)
        uncovered=sweep.Area()/1e12
        anti,r=exempt_hole(fill,(13.2,25),.5)
        sweep.BooleanSubtract(anti)
        outside=sweep.Area()/1e12
        rail[folder.name]=dict(uncovered_mm2=uncovered,outside_tap_mm2=outside,
                               tap_mm2=uncovered-outside,tap_max_radius_mm=r)
    recovered=rail['input']['uncovered_mm2']-rail['combined']['uncovered_mm2']
    b=boards[FINAL]
    inner=plot.parse(FINAL/'gerber/phy-joint-In3_Cu.gbr')
    gnd,=[p for p in inner if p.net=='GND' and p.kind=='ViaPad' and p.vertices==[(13.8,-30.5)]]
    assert gnd.radius==.3 and xy(tracks[FINAL][GND].GetPosition())==[13.8,30.5]
    projection=pcb.SHAPE_POLY_SET()
    per_segment={}
    holes=drill_shapes(FINAL)
    same_net={(x,-y) for x,y in (PATH[0],PATH[-1])}
    for u,(_,_,width,a,z) in NEW.items():
        t=tracks[FINAL][u]
        assert [xy(t.GetStart()),xy(t.GetEnd())]==[list(a),list(z)]
        assert t.GetWidth()==200000 and t.GetNetname()==PG and t.GetLayer()==pcb.In3_Cu and trial.bounds(t,BOX)
        projection.BooleanAdd(shape(t))
        clearance=plot.nearest(inner,PG,a,z,width/2)
        gnd_gap=plot.distance((a[0],-a[1]),(z[0],-z[1]),gnd)-width/2
        hole_gap,h,j,r,kind=min((plot.segment_distance((a[0],-a[1]),(z[0],-z[1]),h,j)-width/2-r,h,j,r,kind)
                                 for h,j,r,kind in holes if not (h==j and h in same_net))
        per_segment[u]=dict(nearest=clearance,gnd_land_gap_um=round(1000*gnd_gap,6),
                            drill_gap_um=round(1000*hole_gap,6),drill_axis_gerber_mm=[h,j],drill_diameter_mm=2*r)

    min_foreign=min(v['nearest']['gap_um'] for v in per_segment.values())
    gnd_gap=min(v['gnd_land_gap_um'] for v in per_segment.values())
    lengths=[sum(tracks[d][u].GetLength() for u in us)/1e6 for d,us in [(INPUT,sorted(old)),(FINAL,NEW)]]
    envelope=[]
    for d,us in ((INPUT,old),(FINAL,NEW)):
        boxes=[tracks[d][u].GetBoundingBox() for u in us]
        envelope.append([min(x.GetLeft() for x in boxes)/1e6,min(x.GetTop() for x in boxes)/1e6,
                         max(x.GetRight() for x in boxes)/1e6,max(x.GetBottom() for x in boxes)/1e6])
    ref=plane(FINAL,'In4')
    projection.BooleanSubtract(ref)
    uncovered=projection.Area()/1e12
    terminals={}
    for u,at in zip(ENDS,(PATH[0],PATH[-1])):
        anti,r=exempt_hole(ref,at,.425)
        area=projection.Area()
        projection.BooleanSubtract(anti)
        terminals[u]=dict(max_radius_mm=r,uncovered_mm2=(area-projection.Area())/1e12)
    residual=projection.Area()/1e12
    fixed={name:plane_screen(b,FINAL,INPUT,name,l,NEW,[]) for name,l in (('In1',pcb.In1_Cu),('In4',pcb.In4_Cu))}
    min_hole=min(v['drill_gap_um'] for v in per_segment.values())
    tests=dict(recovery=recovered>=1.390,external_void=rail['combined']['outside_tap_mm2']<=.010,
               length=lengths[1]<=7.820,gnd_clearance=gnd_gap==300,foreign_clearance=min_foreign>=200,drill_clearance=min_hole>=250,
               pg_reference=residual==0,fixed_reference=not any(r['loss_under_fixed_um2'] for r in fixed.values()))
    return dict(passes=all(tests.values()),criteria=tests,VBUS_uuid=RAIL,tap_uuid=TAP,VBUS=rail,
                recovered_mm2=recovered,pg_length_A_B_mm=lengths,bounds_A_B_mm=envelope,
                pg_In4_uncovered_mm2=uncovered,pg_In4_outside_terminals_mm2=residual,PG_terminals=terminals,
                clearance_by_segment=per_segment,min_foreign_um=min_foreign,min_foreign_drill_um=min_hole,gnd_land_gap_um=gnd_gap,
                fixed_reference=fixed,drill_files_identical_after_timestamp_normalization=['PTH','NPTH'])
