from b6 import *

def stroke(t):
    s=pcb.SHAPE_POLY_SET()
    t.TransformShapeToPolygon(s,t.GetLayer(),0,25,pcb.ERROR_OUTSIDE)
    return s

def measure(a,b):
    ats={uid(t):t for t in a.GetTracks()}
    bts={uid(t):t for t in b.GetTracks()}
    changed={new_id(n,l,i) for n,l,_,_,points in routes for i in range(len(points)-1)}
    report={}
    for layer,sigs in [(pcb.In1_Cu,[pcb.F_Cu,pcb.In2_Cu]),(pcb.In4_Cu,[pcb.B_Cu,pcb.In3_Cu])]:
        old,final=[reference(board,layer) for board in (a,b)]
        loss=pcb.SHAPE_POLY_SET(old)
        loss.BooleanSubtract(final)
        fixed={}
        total=0
        for t in bts.values():
            if isinstance(t,pcb.PCB_VIA) or t.GetLayer() not in sigs or uid(t) in changed:continue
            total+=1
            shape=stroke(t)
            shape.BooleanIntersection(loss)
            if shape.Area():fixed[uid(t)]=shape.Area()/1e6
        new={}
        for n,l,_,remove,points in routes:
            if b.GetLayerID(l) not in sigs:continue
            sweep=pcb.SHAPE_POLY_SET()
            for i in range(len(points)-1):
                sweep.BooleanAdd(stroke(bts[new_id(n,l,i)]))
            sweep.BooleanSubtract(final)
            raw=sweep.Area()/1e6
            old_void=pcb.SHAPE_POLY_SET()
            for u in remove:old_void.BooleanAdd(stroke(ats[u]))
            old_void.BooleanSubtract(old)
            sweep.BooleanSubtract(old_void)
            extra=sweep.Area()/1e6
            if sweep.OutlineCount():
                box=sweep.BBox()
                bounds=[box.GetLeft()/1e6,box.GetTop()/1e6,box.GetRight()/1e6,box.GetBottom()/1e6]
            else:bounds=None
            outside = pcb.SHAPE_POLY_SET(sweep)
            if n == 'USB_CC2':
                # The 0.425 mm disk is wholly inside the 0.4255 mm nominal
                # ground void. Only the terminal's own disk is exempted.
                mask = pcb.SHAPE_POLY_SET()
                circle = pcb.SHAPE_CIRCLE(point(vias[0][2]),425000)
                circle.TransformToPolygon(mask,25,pcb.ERROR_INSIDE)
                outside.BooleanSubtract(mask)
            assert not outside.Area(), (n,l,outside.Area())
            new[n+' '+l]=dict(uncovered_um2=raw,additional_um2=extra,bounds_mm=bounds,outside_inherited_or_own_terminal_um2=outside.Area()/1e6)
        assert not fixed, fixed
        report[b.GetLayerName(layer)]=dict(fixed_tracks=total,fixed_losses_um2=fixed,rerouted=new)
    return report
if __name__=='__main__':
    print(json.dumps(measure(*[load(W/k/NAME) for k in ('combined','b6')]),indent=2))
