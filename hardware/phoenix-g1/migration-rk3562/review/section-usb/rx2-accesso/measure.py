"""Gerber sections, drill clearances and plane coverage on reloaded boards."""
from collections import Counter
import math
import pcbnew as pcb

from access import BOX, COMBINED, INPUT, PATH, PIN, POWER, RX, SEG, SITE, TAP, TRACE, VIA
import artwork
import trial
import verify_tx2
from audit import plane_screen
from coupon import point, xy
from planes import shape
from run import load
import copper_plot as plot
import export_geometry as gerber


def rail_checks(folder):
    b=load(folder)
    tracks=trial.objects(b)
    for i,u in enumerate(SEG):
        t=tracks[u]
        assert (xy(t.GetStart()),xy(t.GetEnd()))==(list(PATH[i]),list(PATH[i+1]))
        assert t.GetWidth()==1500000 and t.GetLayer()==pcb.In2_Cu and t.GetNetname()==POWER
        if i in (1,2,3):
            assert trial.bounds(t,BOX)
    added=sum(math.dist(a,z) for a,z in zip(PATH[1:4],PATH[2:5]))-math.dist(PATH[1],PATH[-2])
    tap=(13.2,25)
    gap=min(plot.point_segment(tap,a,z) for a,z in zip(PATH,PATH[1:]))
    assert gap+.3 < .75 and added<=.416
    return dict(added_mm=added,width_mm=1.5,tap_center_from_axis_mm=gap,tap_land_inside_rail_mm=.75-gap-.3)


def plane(folder,name):
    return artwork.plotted_ground(folder/'gerber'/f'phy-joint-{name}_Cu.gbr')


def exempt_hole(fill, site, radius):
    # Exempt the plotted hole only when every vertex belongs to the single PTH.
    hole=trial.containing_hole(fill,site)
    r=max(math.dist(tuple(hole.CPoint(i)),tuple(point(*site)))/1e6 for i in range(hole.PointCount()))
    assert radius < r < radius+.006, (site,r)
    poly=pcb.SHAPE_POLY_SET()
    poly.AddOutline(hole)
    return poly,r


def references(folder):
    b=load(folder)
    tracks=trial.objects(b)
    rows={}
    changed=set(SEG)|{TRACE,VIA}
    for l,name in ((pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')):
        rows[name]=plane_screen(b,folder,INPUT,name,l,changed,[])
    fill=plane(folder,'In1')
    void=pcb.SHAPE_POLY_SET()
    for u in SEG[1:4]:
        void.BooleanAdd(shape(tracks[u]))
    void.BooleanSubtract(fill)
    before=void.Area()/1e6
    own,r=exempt_hole(fill,(13.2,25),.5)
    void.BooleanSubtract(own)
    outer={}
    previous=plane(INPUT,'In1')
    for u in (SEG[0],SEG[-1]):
        projection=shape(tracks[u])
        source=pcb.SHAPE_POLY_SET(projection)
        source.BooleanSubtract(previous)
        projection.BooleanSubtract(fill)
        area=projection.Area()/1e6
        projection.BooleanSubtract(source)
        outer[u]=dict(uncovered_um2=area,added_loss_um2=projection.Area()/1e6)
        assert not projection.Area()
    rows['unchanged_axis_ends']=outer
    rows['rail_between_joints']=dict(uncovered_um2=before,outside_VBUS_antipad_um2=void.Area()/1e6,
                                     VBUS_antipad=TAP,maximum_radius_mm=r)
    if TRACE in tracks:
        fill=plane(folder,'In4')
        projected=shape(tracks[TRACE])
        projected.BooleanSubtract(fill)
        area=projected.Area()/1e6
        own,r=exempt_hole(fill,SITE,.425)
        projected.BooleanSubtract(own)
        rows['launch']=dict(uncovered_um2=area,outside_RX2_antipad_um2=projected.Area()/1e6,
                            maximum_radius_mm=r)
    return rows


def coupon_checks():
    from access import RAIL
    metrics=rail_checks(COMBINED)
    b=load(COMBINED)
    tracks=trial.objects(b)
    for u in (TRACE,VIA):
        assert trial.bounds(tracks[u],BOX)
    assert xy(tracks[TRACE].GetStart())==list(PIN) and xy(tracks[TRACE].GetEnd())==list(SITE)
    assert tracks[TRACE].GetWidth()==200000 and tracks[TRACE].GetLayer()==pcb.B_Cu
    length=tracks[TRACE].GetLength()/1e6
    margins=trial.margins(COMBINED,RX,SITE,.45)
    holes=verify_tx2.drill_shapes(COMBINED)
    copper=plot.parse(COMBINED/'gerber/phy-joint-In2_Cu.gbr')
    def land(site,net):
        obj,=[p for p in copper if p.net==net and p.kind=='ViaPad' and p.vertices==[(site[0],-site[1])]]
        assert obj.radius==.225
        return obj
    rx=land(SITE,RX)
    orient=land((14.3,24.9),'USB_ORIENTATION')
    rail_gap={}
    for i in (1,2,3):
        a,z=PATH[i:i+2]
        rail_gap[SEG[i]]=plot.nearest(copper,POWER,a,z,.75)
    def gap(obj):
        at=obj.vertices[0]
        return round(min(plot.distance(at,at,p)-obj.radius for p in copper if p.net==POWER and p.kind=='track')*1000,6)
    rx_gap,orient_gap=gap(rx),gap(orient)
    trace_gap=plot.nearest(plot.parse(COMBINED/'gerber/phy-joint-B_Cu.gbr'),RX,PIN,SITE,.1)
    reverse_hole=verify_tx2.hole_gap(rx,holes,{(SITE[0],-SITE[1])})
    seq=gerber.commands(COMBINED/'drill','PTH')
    hit='X11.9Y-24.2'
    assert seq.count(hit)==1 and trial.drills(COMBINED)-trial.drills(INPUT)==Counter({('0.200',hit):1})
    seq.remove(hit)
    assert seq==gerber.commands(INPUT/'drill','PTH')
    assert gerber.commands(COMBINED/'drill','NPTH')==gerber.commands(INPUT/'drill','NPTH')
    for kind in ('PTH','NPTH'):
        assert gerber.commands(RAIL/'drill',kind)==gerber.commands(INPUT/'drill',kind)
    refs=references(COMBINED)
    metrics.update(reference=refs,launch_length_mm=length,RX2_to_rail_um=rx_gap,
                   rail_to_orientation_um=orient_gap, via=margins, rail_foreign_um=rail_gap,
                   back_trace=trace_gap,existing_holes_to_RX2_land=reverse_hole,extra_PTH=hit)
    metrics['passes']=all([
        length<=1.410,min(rx_gap,orient_gap)>=220,margins['land_copper_um']>=200,margins['hole_land_um']>=250,
        reverse_hole['gap_um']>=250, min(v['gap_um'] for v in rail_gap.values())>=200,trace_gap['gap_um']>=200,
        not any(refs[l]['loss_under_fixed_um2'] for l in ('In1','In4')),
        not refs['launch']['outside_RX2_antipad_um2'],not refs['rail_between_joints']['outside_VBUS_antipad_um2']])
    return metrics
