"""Measure exposed trace area against the actual filled In4 copper and terminal apertures."""
import math
import sys
import pcbnew as pcb

import access as experiment
import coupon
import replay as cad

def clip_box(x,y,half):
    poly=pcb.SHAPE_POLY_SET()
    poly.NewOutline()
    for dx,dy in [(-half,-half),(half,-half),(half,half),(-half,half)]:
        poly.Append(cad.point(x+dx,y+dy))
    return poly

def terminal_shape(parent,ground):
    # The far reset PTH has an isolated opening on In4 at parent project settings.
    via=next(t for t in parent.GetTracks() if cad.uid(t)=='c4a4510d-6a76-4b62-bc20-a635de5a7a73')
    centre=via.GetPosition()
    assert via.GetWidth(pcb.In4_Cu)==450000
    hole=clip_box(*cad.xy(centre),.45)
    hole.BooleanSubtract(ground)
    assert hole.OutlineCount()==1 and hole.HoleCount(0)==0
    ring=hole.Outline(0)
    pts=[ring.CPoint(i) for i in range(ring.PointCount())]
    radii=[math.dist(tuple(centre),tuple(p))/1e6 for p in pts]
    assert .425 < min(radii) <= max(radii) < .430
    hole.Move(-centre)
    return hole, dict(area_mm2=hole.Area()/1e12, vertices=len(pts),
                      radius_extrema_mm=[min(radii),max(radii)],template_centre_mm=cad.xy(centre))

def projection(objects):
    poly=pcb.SHAPE_POLY_SET()
    for item in objects:
        p=pcb.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(p,item.GetLayer(),0,25,pcb.ERROR_OUTSIDE)
        poly.BooleanAdd(p)
    return poly

def measure(poly,ground,mask):
    loss=poly.CloneDropTriangulation()
    loss.BooleanSubtract(ground)
    outside=loss.CloneDropTriangulation()
    outside.BooleanSubtract(mask)
    return dict(projected_mm2=poly.Area()/1e12,uncovered_mm2=loss.Area()/1e12,
                inside_terminal_antipads_mm2=(loss.Area()-outside.Area())/1e12,
                outside_terminal_antipads_mm2=outside.Area()/1e12),outside

def run(name):
    ref=cad.load(cad.root/'prior-combined'/cad.source.name if 'usb' in name else cad.source)
    b=cad.load(experiment.path(name))
    g=coupon.ground(b,pcb.In4_Cu)
    source_g=coupon.ground(ref,pcb.In4_Cu)
    template,meta=terminal_shape(ref,source_g)
    result={'template_In4':meta,'paths':{}}
    for net in ('EMMC_RESET_N','EMMC_CLK'):
        endpoints=[(36.775,7.35),(46.9,6.4)] if net=='EMMC_RESET_N' else [coupon.site]
        mask=pcb.SHAPE_POLY_SET()
        for pt in endpoints:
            h=template.CloneDropTriangulation()
            h.Move(cad.point(*pt))
            mask.BooleanAdd(h)
        for layer in (pcb.B_Cu,pcb.In3_Cu):
            def relevant(board):
                return [t for t in board.GetTracks() if not isinstance(t,pcb.PCB_VIA)
                        and t.GetNetname()==net and t.GetLayer()==layer]
            items=relevant(b)
            if not items:
                continue
            after,outside=measure(projection(items),g,mask)
            before,old_outside=measure(projection(relevant(ref)),source_g,mask)
            outside.BooleanSubtract(old_outside)
            result['paths'][net+' '+b.GetLayerName(layer)]={'parent':before,'coupon':after,
               'new_uncovered_outside_terminal_antipads_mm2':outside.Area()/1e12}
    # Intersect pre-existing conductors with the lost plane only. UUID equality
    # excludes the replaced reset diagonal; its full before/after is above.
    foreign=[]
    fixed={cad.uid(t) for t in ref.GetTracks()} | {cad.uid(p) for f in ref.GetFootprints() for p in f.Pads()}
    for plane,layers in [(pcb.In1_Cu,(pcb.F_Cu,pcb.In2_Cu)),(pcb.In4_Cu,(pcb.B_Cu,pcb.In3_Cu))]:
        loss=coupon.ground(ref,plane)
        loss.BooleanSubtract(coupon.ground(b,plane))
        if loss.Area()==0:
            continue
        box=loss.BBox()
        for item in [*b.GetTracks(),*(p for f in b.GetFootprints() for p in f.Pads())]:
            if cad.uid(item) not in fixed or isinstance(item,pcb.PCB_VIA) or not item.GetBoundingBox().Intersects(box):
                continue
            for layer in layers:
                if not item.IsOnLayer(layer):
                    continue
                shape=pcb.SHAPE_POLY_SET()
                item.TransformShapeToPolygon(shape,layer,0,25,pcb.ERROR_OUTSIDE)
                shape.BooleanIntersection(loss)
                if shape.Area():
                    pad_loss=shape.Area()/1e12
                    if cad.uid(item)==cad.uid(cad.pad(b,'U8001.M6')):
                        aperture=template.CloneDropTriangulation()
                        aperture.Move(cad.point(*coupon.site))
                        shape.BooleanSubtract(aperture)
                        result['M6_land_loss_outside_own_antipad_mm2']=shape.Area()/1e12
                    foreign.append({'uuid':cad.uid(item),'net':item.GetNetname(),'layer':b.GetLayerName(layer),
                                    'reference':b.GetLayerName(plane),'kind':item.GetClass(),
                                    'lost_mm2':pad_loss})
    if name.startswith('m6'):
        assert len(foreign)==1 and foreign[0]['uuid']==cad.uid(cad.pad(b,'U8001.M6'))
        assert result['M6_land_loss_outside_own_antipad_mm2']==0
    else:
        assert not foreign
    result['existing_fixed_pad_track_reference_losses']=sorted(foreign,key=lambda v:(v['uuid'],v['layer']))
    assert all(v['new_uncovered_outside_terminal_antipads_mm2']==0 for v in result['paths'].values())
    cad.write(experiment.path(name).with_name('returns.json'),result)

if __name__=='__main__':
    run(sys.argv[3])
