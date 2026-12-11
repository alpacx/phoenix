"""Measure the X2 copper outlines, including rounded apertures and stroke ends."""
import pcbnew as pcb

import artwork
import copper_plot as plot
import metrology
import trial
from audit import plane_screen
from audit_u7 import normalized, pad
from coupon import NAME, key, point, xy
from measure import plane
from package import archive
from planes import shape
from run import ROOT, export, load
from u9 import BOX, CONTROL, FINAL, NEW, OLD, PARENT, PATHS, TAIL
from a6 import JOIN, SITES

def gap(first,second):
    edges=list(zip(first.vertices,first.vertices[1:]))
    if first.closed:
        edges.append((first.vertices[-1],first.vertices[0]))
    if not edges:
        edges=[(first.vertices[0],first.vertices[0])]
    return min(plot.distance(a,b,second)-first.radius for a,b in edges)

def front(folder):
    board=load(folder)
    art=plot.parse(folder/'gerber/phy-joint-F_Cu.gbr')
    rail=[p for p in art if p.net=='+3V3_AON']
    def land(pin):
        p=pad(board,pin)
        x,y=xy(p.GetPosition())
        return next(v for v in art if v.closed and v.net==(p.GetNetname() or 'N/C') and plot.distance((x,-y),(x,-y),v)<=0)
    def minimum(left,right):
        return round(min(gap(a,b) for a in left for b in right)*1000,6)
    u9_dp=[p for p in art if p.kind=='track' and p.net=='USB_DP' and all(v[1]>-17 for v in p.vertices)]
    assert len(u9_dp)==(1 if folder==CONTROL else 2) and all(p.radius==.1 for p in u9_dp)
    cc2=[p for p in art if p.net=='USB_CC2' and p.kind=='track']
    return dict(dp_trace_to_rail_um=minimum(u9_dp,rail),dp_pad_to_rail_um=minimum([land('U9.1')],rail),
                cc2_trace_to_pad6_um=minimum(cc2,[land('U9.6')]))

def measure_control():
    # The archived A6 CAM comparison names its two inputs in the Excellon check.
    cam=ROOT/'cc2-cam'
    cam.mkdir()
    metrology.INPUT=cam/'input'
    metrology.FINAL=cam/'combined'
    metrology.INPUT.symlink_to(PARENT, target_is_directory=True)
    metrology.FINAL.symlink_to(CONTROL, target_is_directory=True)
    baseline=metrology.measure()
    assert baseline['passes']
    result=front(CONTROL)
    assert result['dp_trace_to_rail_um']==result['dp_pad_to_rail_um']==200
    return dict(**result,isolated_cam=baseline)

def measure_final():
    export(FINAL)
    b=load(FINAL)
    artwork.verify_strokes(b,FINAL)
    result=front(FINAL)
    assert min(result['dp_trace_to_rail_um'],result['dp_pad_to_rail_um'])>=290
    assert result['cc2_trace_to_pad6_um']>=200
    tracks=trial.objects(b)
    dp_ids={u for u,v in JOIN.items() if v['layer']!='PTH' and u not in OLD}|{u for u,v in NEW.items() if v['net']=='USB_DP'}
    length=sum(tracks[u].GetLength() for u in dp_ids)/1e6
    assert length<=8.54
    fixed={name:plane_screen(b,FINAL,CONTROL,name,l,NEW.keys()|{TAIL},[])
           for name,l in (('In1',pcb.In1_Cu),('In4',pcb.In4_Cu))}
    assert not any(v['loss_under_fixed_um2'] for v in fixed.values())
    # The only terminal exception is the isolated clearance around the D+ PTH.
    calibr=plane(ROOT/'calibration','In1')
    hole=trial.containing_hole(calibr,SITES[1])
    own=pcb.SHAPE_POLY_SET()
    own.AddOutline(hole)
    assert max((hole.CPoint(i)-point(*SITES[1])).EuclideanNorm() for i in range(hole.PointCount()))<431000
    fill=plane(FINAL,'In1')
    residual={}
    # The retained CC2 tail extends past the delegated window. Its complete
    # shape must already belong to A; check the splice inside the window too.
    tail=shape(tracks[TAIL])
    control_board=load(CONTROL)
    tail.BooleanSubtract(shape(trial.objects(control_board)[TAIL]))
    assert tail.Area()==0
    window=pcb.SHAPE_POLY_SET()
    window.NewOutline()
    for x,y in [(BOX[0],BOX[1]),(BOX[2],BOX[1]),(BOX[2],BOX[3]),(BOX[0],BOX[3])]:
        window.Append(point(x,y))
    for u in sorted(NEW.keys()|{TAIL}):
        proj=shape(tracks[u])
        proj.BooleanSubtract(fill)
        whole=proj.Area()/1e6
        if u==TAIL:
            proj.BooleanIntersection(window)
        area=proj.Area()/1e6
        if tracks[u].GetNetname()=='USB_DP':
            proj.BooleanSubtract(own)
        residual[u]=dict(net=tracks[u].GetNetname(),entire_segment_uncovered_um2=whole,uncovered_reviewed_um2=area,outside_terminal_um2=proj.Area()/1e6)
        assert not proj.Area(),(u,residual[u])
    courts={}
    for folder in (CONTROL,FINAL):
        board=load(folder)
        u9=board.FindFootprintByReference('U9')
        court=u9.GetCourtyard(pcb.F_Cu)
        others=[(f.GetReference(),f.GetCourtyard(pcb.F_Cu)) for f in board.GetFootprints() if key(f)!=key(u9)]
        nearest=min((court.GetClearance(c)/1e6,r) for r,c in others if c.OutlineCount())
        box=court.BBox()
        bounds=[xy(box.GetOrigin()),xy(box.GetEnd())]
        assert nearest[0]>0
        assert all(BOX[0]<=x<=BOX[2] and BOX[1]<=y<=BOX[3] for x,y in bounds)
        assert all(trial.bounds(p,BOX) for p in u9.Pads())
        courts[folder.name]=dict(bounds_mm=bounds,nearest_mm_ref=nearest)
    art={}
    for folder in (PARENT,CONTROL,FINAL):
        for ext,sub in [('drl','drill'),('gbr','gerber')]:
            files=sorted((folder/sub).glob('*.'+ext))
            assert len(files)==(2 if ext=='drl' else 6)
            for f in files:
                art[f'{folder.name}/{sub}/{f.name}']=normalized(f.read_bytes())
    for name in ('PTH.drl','NPTH.drl'):
        path='/drill/phy-joint-'+name
        assert art[CONTROL.name+path]==art[FINAL.name+path]
    for layer in ('In1','In2','In3','In4','B'):
        path='/gerber/phy-joint-'+layer+'_Cu.gbr'
        assert art[CONTROL.name+path]==art[FINAL.name+path]
    archive(ROOT/'artwork.zip',art)
    return dict(**result,dp_length_mm=length,fixed_reference=fixed,coverage=residual,
                courtyard=courts,unchanged_plots=['PTH','NPTH','In1','In2','In3','In4','B'])
