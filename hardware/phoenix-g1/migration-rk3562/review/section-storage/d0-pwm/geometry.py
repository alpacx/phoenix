"""Measure reference on the reloaded board, and enumerate islands in the delegated window."""
import sys

import pcbnew as pcb

import trial as t
import coupon
import replay as cad
from reference_paths import measure, projection, terminal_shape

def reference(name):
    ref = t.path('prior') if name=='usb' else cad.source
    old,new = cad.load(ref),cad.load(t.path(name))
    objects = [{cad.uid(o):o for o in b.GetTracks()} for b in (old,new)]
    template,meta = terminal_shape(old,coupon.ground(old,pcb.In4_Cu))
    result = {'terminal_aperture':meta,'paths':{},'fixed_losses':[]}
    for net,layer,plane,original,replacement in [
            ('LCD_BL_PWM',pcb.F_Cu,pcb.In1_Cu,[t.PWM],t.pwm),
            ('EMMC_D0',pcb.B_Cu,pcb.In4_Cu,t.OLD[:7],t.back),
            ('EMMC_D0',pcb.In2_Cu,pcb.In1_Cu,t.OLD[7:],t.inner)]:
        uncovered=[]
        pair={}
        for board,items,keys,xy,label in zip((old,new),objects,(original,replacement),
                                            ((34.2,16.6),t.SITE),('parent','after')):
            mask=pcb.SHAPE_POLY_SET()
            if net=='EMMC_D0':
                mask=template.CloneDropTriangulation()
                mask.Move(cad.point(*xy))
            pair[label],area=measure(projection([items[k] for k in keys]),coupon.ground(board,plane),mask)
            uncovered.append(area)
        uncovered[1].BooleanSubtract(uncovered[0])
        pair['new_exposure_outside_own_antipad_um2']=uncovered[1].Area()/1e6
        result['paths'][net+' '+new.GetLayerName(layer)] = pair
    for plane,layers in [(pcb.In1_Cu,(pcb.F_Cu,pcb.In2_Cu)),(pcb.In4_Cu,(pcb.B_Cu,pcb.In3_Cu))]:
        loss=coupon.ground(old,plane)
        loss.BooleanSubtract(coupon.ground(new,plane))
        fixed=[o for k,o in objects[1].items() if k in objects[0] and not isinstance(o,pcb.PCB_VIA)]
        fixed.extend(p for f in new.GetFootprints() for p in f.Pads())
        for obj in fixed:
            if not obj.GetBoundingBox().Intersects(loss.BBox()):
                continue
            for layer in layers:
                if not obj.IsOnLayer(layer):
                    continue
                shape=pcb.SHAPE_POLY_SET()
                obj.TransformShapeToPolygon(shape,layer,0,25,pcb.ERROR_OUTSIDE)
                shape.BooleanIntersection(loss)
                if shape.Area():
                    result['fixed_losses'].append(dict(uuid=cad.uid(obj),net=obj.GetNetname(),
                        layer=new.GetLayerName(layer),reference=new.GetLayerName(plane),area_um2=shape.Area()/1e6))
    result['fixed_losses'].sort(key=lambda row:(row['uuid'],row['layer']))
    cad.write(t.path(name).with_name('returns.json'),result)

def inventory():
    b=cad.load(cad.source)
    drc=cad.read(cad.root/'drc.json')
    fresh=cad.read(cad.root/'fresh.json')
    objects={cad.uid(o):o for o in list(b.GetTracks())+[p for fp in b.GetFootprints() for p in fp.Pads()]}
    def group(o):
        lands={cad.uid(x) for x in b.GetConnectivity().GetConnectedItems(o) if isinstance(x,pcb.PAD)}
        if isinstance(o,pcb.PAD):
            lands.add(cad.uid(o))
        return tuple(sorted(lands))
    opens=[v for v in drc['unconnected_items'] if cad.select(v)]
    nets={cad.net(v) for v in opens}
    x,y,x2,y2=t.WINDOW
    box=pcb.BOX2I(cad.point(x,y),cad.point(x2-x,y2-y))
    local={net:set() for net in nets}
    for obj in objects.values():
        if obj.GetNetname() in nets and obj.GetBoundingBox().Intersects(box):
            local[obj.GetNetname()].add(group(obj))
    data=[]
    for row in opens:
        net=cad.net(row)
        ends=[]
        for item in row['items']:
            g=group(objects[item['uuid']])
            ends.append(dict(witness=item,pads=len(g),touches_box=g in local[net]))
        data.append(dict(net=net,endpoints=ends))
    assert len(data)==sum(map(cad.select,fresh['unconnected_items']))==19
    cad.write(cad.root/'window-d0.json',dict(parent_witnesses=data,net_islands_touching_box={
        net:len(groups) for net,groups in local.items()},drc_uuid_xy=sorted(cad.signatures(fresh).elements())))
if __name__=='__main__':
    if sys.argv[1]=='inventory':
        inventory()
    else:
        reference(sys.argv[3])
