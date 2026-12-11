from measure_return import stroke
from check_board import *
def metric(a,b,basefile,filename):
    old,new=[records(path.read_text()) for path in (basefile,filename)]
    delta={k for k in old.keys()|new.keys() if old.get(k)!=new.get(k)}
    report={}
    from dm import vec
    for layer,sigs in [(pcb.In1_Cu,[pcb.F_Cu,pcb.In2_Cu]),(pcb.In4_Cu,[pcb.B_Cu,pcb.In3_Cu])]:
        of,nf=reference(a,layer),reference(b,layer)
        lost=pcb.SHAPE_POLY_SET(of)
        lost.BooleanSubtract(nf)
        fixed={}; exposed={}; totals=0; padloss={}
        for t in b.GetTracks():
            if isinstance(t,pcb.PCB_VIA) or t.GetLayer() not in sigs:continue
            s=stroke(t)
            if uid(t) in delta:
                s.BooleanSubtract(nf)
                if s.Area():exposed[uid(t)]=[t.GetNetname(),s.Area()/1e6]
            else:
                totals+=1
                s.BooleanIntersection(lost)
                if s.Area():fixed[uid(t)]=[t.GetNetname(),s.Area()/1e6]
        for land in b.GetPads():
            if not any(land.IsOnLayer(l) for l in sigs):continue
            s=pcb.SHAPE_POLY_SET()
            land.TransformShapeToPolygon(s,land.GetLayer(),0,25,pcb.ERROR_OUTSIDE)
            s.BooleanIntersection(lost)
            if s.Area():padloss[uid(land)]=[land.GetParentFootprint().GetReference()+'.'+land.GetNumber(),land.GetNetname(),s.Area()/1e6]
        # B7 has an isolated terminal antipad. Use its actual polygon at each
        # through transition of identical padstack, including the merged void near U9.
        flat=pcb.SHAPE_POLY_SET(nf)
        flat.Unfracture()
        b7=(7.05,19.435)
        ring,=[flat.CHole(0,i) for i in range(flat.HoleCount(0)) if flat.CHole(0,i).PointInside(vec(b7))]
        assert max((ring.CPoint(i)-vec(b7)).EuclideanNorm() for i in range(ring.PointCount()))<430000
        mask=pcb.SHAPE_POLY_SET()
        mask.AddOutline(ring)
        unchanged_or_terminal={}
        for t in b.GetTracks():
            if uid(t) not in exposed:continue
            shape=stroke(t)
            shape.BooleanSubtract(flat)
            terminals=[b7,(9.3,17)] if t.GetNetname()=='USB_DM' else [(11.3,21.5)]
            for site in terminals:
                local=pcb.SHAPE_POLY_SET(mask)
                local.Move(vec(site)-vec(b7))
                shape.BooleanSubtract(local)
            unchanged_or_terminal[uid(t)]=shape.Area()/1e6
        assert not fixed and not padloss and not any(unchanged_or_terminal.values())
        report[b.GetLayerName(layer)]=dict(fixed_tracks=totals,loss_fixed_um2=fixed,loss_pads_um2=padloss,uncovered_added_um2=exposed,outside_terminal_um2=unchanged_or_terminal)
    return report
