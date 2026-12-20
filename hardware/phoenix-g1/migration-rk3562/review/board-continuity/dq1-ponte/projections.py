"""Compare reference-plane projections for native and USB builds."""
from check_c1643_banco import *
plan=read(W/'route.json')
p=ROOT/plan['source']/NAME
q=ROOT/plan['stage']/NAME
a,b=load(p),load(q)
F,B,I1,I2,I3,I4=pcb.F_Cu,pcb.B_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu
layers=[F,I1,I2,I3,I4,B]
all_layers=[F,I1,I2,I3,I4,B]
# The shortened LCD_DC route on In4 is part of the inherited projections.
ref_layer={F:I1,I2:I1,I3:I4,B:I4,I4:I1}
name=b.GetLayerName
def via(t):
    return isinstance(t,pcb.PCB_VIA)
def route_layer(o):
    if isinstance(o,pcb.PAD):
        l,=[side for side in (F,B) if o.IsOnLayer(side)]
        return l
    return o.GetLayer()
def geom(t):
    if via(t):
        return dict(net=t.GetNetname(),at=xy(t.GetPosition()),diameter=t.GetWidth(F)/1e6,
                    drill=t.GetDrillValue()/1e6,flashed=[name(l) for l in all_layers if t.FlashLayer(l)])
    return dict(net=t.GetNetname(),start=xy(t.GetStart()),end=xy(t.GetEnd()),layer=name(t.GetLayer()),width=t.GetWidth()/1e6)
def position(f):
    return dict(ref=f.GetReference(),value=f.GetValue(),site=xy(f.GetPosition()),
                layer=name(f.GetLayer()),degrees=f.GetOrientationDegrees(),
                pads={uid(x):[x.GetNumber(),x.GetNetname(),xy(x.GetPosition())] for x in f.Pads()})
def edits(old,new,desc):
    return {i:dict(before=desc(old[i]) if i in old else None,after=desc(new[i]) if i in new else None)
            for i in sorted(old.keys() | new.keys()) if i not in old or i not in new or desc(old[i])!=desc(new[i])}
old,new=({uid(t):t for t in br.GetTracks()} for br in (a,b))
fa,fb=({uid(f):f for f in br.GetFootprints()} for br in (a,b))
assert fa.keys()==fb.keys()
changes,poses=edits(old,new,geom),edits(fa,fb,position)
refs={v['after']['ref'] for v in poses.values()}
nets=set((row['after'] or row['before'])['net'] for row in changes.values())
for row in poses.values():
    for step in row.values():nets.update(pad[1] for pad in step['pads'].values())
assert {uid(t):t.GetNetname() for t in a.GetPads()}=={uid(t):t.GetNetname() for t in b.GetPads()}
assert all(fa[i].GetValue()==fb[i].GetValue() for i in fa)
changed=[new[k] for k in changes if k in new]
pads=[x for i in poses for x in fb[i].Pads()]
barrels=[t for t in new.values() if via(t)]
def ground(br):
    planes={l:reference(br,l) for l in (I1,I4)}
    vs=[v for v in br.GetTracks() if via(v)]
    gs={uid(v):xy(v.GetPosition()) for v in vs if v.GetNetname()=='GND'
        and all(v.FlashLayer(l) and sh.Contains(v.GetPosition()) for l,sh in planes.items())}
    return gs,{uid(t):min((math.dist(xy(t.GetPosition()),pt),i) for i,pt in gs.items()) for t in vs if t.GetNetname()!='GND'}
ga,ca=ground(a)
gb,cb=ground(b)
print(len(ga),len(gb),ga.keys()-gb.keys(),ca.keys()-cb.keys())
worse={i:[ca[i],cb[i]] for i in ca if i in cb and cb[i][0]>ca[i][0]+1e-8}
returns=dict(previous_non_ground=len(ca),previous_common_ground=len(ga),common_ground=len(gb),
             worse=worse,changed={i:[ca.get(i),cb[i]] for i in cb if i not in ca or ca[i]!=cb[i]})
def length(br,n):
    return round(sum(t.GetLength()/1e6 for t in br.GetTracks() if t.GetNetname()==n and not via(t)),6)
lengths={n:[length(a,n),length(b,n)] for n in nets}
# Bound exemptions to the pad/hole clearance of the object's own barrels,
# including when a native aperture also contains a neighbouring signal.
def radius(t,l):
    return max(t.GetDrillValue()/2e6+.2505,t.GetWidth(l)/2e6+.2005 if t.FlashLayer(l) else 0)
def own_disk(t,l):
    # KiCad plots 24-sided circumscribed antipads. Reserve 10 nm for integer rounding.
    r=radius(t,l)/math.cos(math.pi/24)+.00001
    x,y=xy(t.GetPosition())
    path=pcb.SHAPE_LINE_CHAIN()
    for j in range(24):
        phi=(j+.5)*math.pi/12
        path.Append(vec((x+r*math.cos(phi),y+r*math.sin(phi))))
    path.SetClosed(True)
    poly=pcb.SHAPE_POLY_SET()
    poly.AddOutline(path)
    return poly
def grouped(items):
    result={}
    for t in items:result.setdefault(t.GetNetname(),[]).append(t)
    return result
by_net=grouped(barrels)
def measure_ref(o,l,plane):
    sh=shadow(o,l)
    sh.BooleanSubtract(plane)
    outside=sh.Area()/1e6
    if outside:
        for t in by_net.get(o.GetNetname(),()):
            if t.GetNetname()==o.GetNetname() and sh.BBox().Intersects(own_disk(t,ref_layer[l]).BBox()):
                sh.BooleanSubtract(own_disk(t,ref_layer[l]))
                if not sh.Area():break
    nominal=sh.Area()/1e6
    # Also recognise the annular pad of the object's own J2 plated pin.
    # Limit the exception to the individual expanded pad, never a shared hole in the fill.
    landing=[]
    if nominal:
        for pad in b.FindFootprintByReference('J2').Pads():
            if pad.GetAttribute()!=pcb.PAD_ATTRIB_PTH or pad.GetNetname()!=o.GetNetname():continue
            local=pcb.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(local,ref_layer[l],200510,5000,pcb.ERROR_OUTSIDE)
            if local.BBox().Intersects(sh.BBox()):
                sh.BooleanSubtract(local)
                landing.append(pad.GetNumber())
    return dict(raw_um2=outside,outside_single_24gons_um2=nominal,terminal=sorted(landing),outside_local_antipads_um2=sh.Area()/1e6)
contacts={uid(t) for t in pads};pnet,nnet='ETH_MDI0_P','ETH_MDI0_N';nets={t.GetNetname() for t in changed};areas={}
overlay=ROOT/'overlay'/NAME
assert sha(overlay)==read(q.parent/'selector.json')['sha256']
alt=load(overlay)
alt_ground,alt_distances=ground(alt)
assert alt_ground==gb and all(alt_distances[i][0]==cb[i][0] for i in cb if new[i].GetNetname() in nets)
alt_tracks={uid(t):t for t in alt.GetTracks()}
alt_pads={uid(t):t for t in alt.GetPads()}
assert all(geom(alt_tracks[uid(t)])==geom(t) for t in changed)
assert all(xy(alt_pads[uid(t)].GetPosition())==xy(t.GetPosition()) for t in pads)
# Repeat the predecessor's projection checks on every surviving object
# as well as all replaced series, including same-layer SMT terminals.
parent_metrics=read(p.parent/'margini.json')
assert parent_metrics['sha256']==sha(p)
parent_projection=read(p.parent/'projection.json')
old_projection=parent_projection['native_projection']
assert old_projection==parent_projection['selector_projection']
watch={k[:36] for k in old_projection}
metric=read(q.parent/'margini.json')
assert metric['sha256']==sha(q)
candidates={k for h in metric['planes'].values() for k,v in h['hits'].items() if v['current']['outside_local_antipads_um2']>0}
watch.update(candidates)
cc,=[i for i in old if i.startswith('c572ad08')]
assert cc not in changes and new[cc].GetNetname()=='CC_VBUS_SERIES_2' and old[cc].GetLayer()==F
watch.add(cc)
def projection(board):
    planes={l:reference(board,l) for l in (I1,I4)}
    assert all(plane.OutlineCount()==1 for plane in planes.values())
    result={}
    selected=[t for t in board.GetTracks() if uid(t) in watch or uid(t) in changes or t.GetNetname() in ('ETH_RESET_GPIO_N','ETH_TXCLK','EXP_GPIO2','EXP_GPIO3','EXP_SPI_MISO','EXP_UART_TX','EXP_SPI_CS1_N',pnet,nnet,'ETH_MDI3_P','ETH_MDI3_N','ETH_MDI2_P','ETH_MDI2_N','ETH_MDI1_P','ETH_MDI1_N')]
    selected+=[t for t in board.GetPads() if uid(t) in watch or uid(t) in contacts or t.GetNetname() in ('ETH_RESET_GPIO_N','ETH_TXCLK','EXP_GPIO2','EXP_GPIO3','EXP_SPI_MISO','EXP_UART_TX','EXP_SPI_CS1_N',pnet,nnet,'ETH_MDI3_P','ETH_MDI3_N','ETH_MDI2_P','ETH_MDI2_N','ETH_MDI1_P','ETH_MDI1_N')]
    for o in selected:
        if via(o):continue
        sides=[F,B] if isinstance(o,pcb.PAD) and o.GetAttribute()==pcb.PAD_ATTRIB_PTH else [route_layer(o)]
        for side in sides:
            row=measure_ref(o,side,planes[ref_layer[side]])
            result[uid(o)+'-'+name(side)]=row
    return result
areas['native_projection']=projection(b)
dropped=set(old_projection)-set(areas['native_projection'])
assert all(k[:36] in changes and k[:36] not in new for k in dropped)
areas['selector_projection']=projection(alt)
assert areas['native_projection']==areas['selector_projection']
def contours(poly):
    lines=[]
    for h in range(poly.OutlineCount()):
        for n in range(-1,poly.HoleCount(h)):
            c=poly.COutline(h) if n==-1 else poly.CHole(h,n)
            lines.append([tuple(c.CPoint(i)) for i in range(c.PointCount())])
    return lines
def roundoff(previous,region):
    # When raw area differs, bound the shift at every differing polygon
    # vertex in both directions. The integer Boolean difference remains
    # mandatory independently of this check.
    left=contours(previous)
    right=contours(region)
    def forward(orig,dest):
        vertices={p for l in orig for p in l}-{p for l in dest for p in l}
        edges=[(p,q) for l in dest for p,q in zip(l,l[1:]+l[:1])]
        return dict(vertices=len(vertices),max_nm=max((min(film.point_segment(t,x,y) for x,y in edges) for t in vertices),default=0))
    return dict(before_after=forward(left,right),after_before=forward(right,left))
def by_uid(br):
    return {uid(t):t for t in [*br.GetTracks(),*br.GetPads()]}
def exposed(board,item,side,flat=False):
    plane=ref_layer[side]
    sh=shadow(item,side)
    face=pcb.SHAPE_POLY_SET(reference(board,plane))
    if flat:face.Unfracture()
    sh.BooleanSubtract(face)
    for v in board.GetTracks():
        if via(v) and v.GetNetname()==item.GetNetname():
            region=own_disk(v,plane)
            if sh.BBox().Intersects(region.BBox()):sh.BooleanSubtract(region)
    return sh
xs,ys,zs=map(by_uid,(a,b,alt))
diff={}
verified={}
for key,item in areas['native_projection'].items():
    field='outside_local_antipads_um2'
    if not item[field]:continue
    i=key[:36];side=b.GetLayerID(key[37:])
    earlier=old_projection.get(key,{}).get(field,0)
    if i not in changes and i not in contacts and i not in candidates and earlier==item[field]:continue
    previous=exposed(a,xs[i],side) if i in xs else pcb.SHAPE_POLY_SET()
    def compare(board,obj):
        region=exposed(board,obj,side)
        current=region.Area()/1e6
        proof={}
        if region.Area()>previous.Area() and i in xs:
            if i in changes:
                # The shortened LCD_SCLK capsule is contained in the old
                # capsule by construction. Check in integral nm and repeat
                # the clipping on the parent with exactly the new stencil.
                assert i.startswith('d0850378') and obj.GetNetname()=='LCD_SCLK'
                src=xs[i]
                assert obj.GetStart()==src.GetStart() and obj.GetLayer()==src.GetLayer()
                assert obj.GetWidth()==src.GetWidth()
                x,y=tuple(src.GetEnd()-src.GetStart())
                u,v=tuple(obj.GetEnd()-obj.GetStart())
                assert x*v==y*u and 0<u*x+v*y<x*x+y*y
                retained=exposed(a,obj,side)
                left={pt for line in contours(retained) for pt in line}
                right={pt for line in contours(region) for pt in line}
                # KiCad breaks the long 45-degree clearance edge at a different
                # coordinate on refill. Only one clipped vertex differs, by one
                # integral nm on both axes, tangentially to the same edge.
                h,=left-right
                j,=right-left
                assert sum(h)==sum(j) and max(abs(g-t) for g,t in zip(h,j))==1
                def boundary(br):
                    dc,=[t for t in br.GetTracks() if uid(t).startswith('a003aed1')]
                    assert dc.GetLayer()==I4 and dc.GetNetname()=='LCD_DC'
                    assert dc.GetWidth()==200000 and geom(dc)==geom(old[uid(dc)])
                    assert sum(tuple(dc.GetStart()))==sum(tuple(dc.GetEnd()))==54050000
                    flat=pcb.SHAPE_POLY_SET(reference(br,I4))
                    flat.Unfracture()
                    d,start,end=min((film.point_segment(j,g,t),g,t)for line in contours(flat)
                                    for g,t in zip(line,line[1:]+line[:1]))
                    assert {sum(start),sum(end)}=={54474969,54474970}
                    return dict(edge_nm=[start,end],distance_nm=d)
                old_edge=boundary(a)
                new_edge=boundary(board)
                assert abs(old_edge['distance_nm']-new_edge['distance_nm'])<1
                proof=dict(original_axis_nm=[x,y],retained_axis_nm=[u,v],
                           retained_on_parent_um2=retained.Area()/1e6,
                           tangent_vertex_nm=[h,j],old_edge=old_edge,new_edge=new_edge)
                retained.BooleanSubtract(region)
                assert not retained.Area()
            else:
                proof['boundary']=roundoff(previous,region)
                # Re-clip independently on unfractured planes, retaining
                # the strict polygon difference check on both representations.
                before=exposed(a,xs[i],side,flat=True)
                after=exposed(board,obj,side,flat=True)
                bound=roundoff(before,after)
                assert max(t['max_nm'] for t in bound.values())<=1
                if i==cc:
                    assert before.Area()==after.Area() and not any(t['vertices'] for t in bound.values())
                measure=dict(before_um2=before.Area()/1e6,after_um2=after.Area()/1e6,boundary=bound)
                after.BooleanSubtract(before)
                assert not after.Area()
                proof['unfractured']=dict(measure,additional_um2=after.Area()/1e6)
        region.BooleanSubtract(previous)
        return dict(net=obj.GetNetname(),before_um2=previous.Area()/1e6,after_um2=current,
                    additional_um2=region.Area()/1e6,**proof)
    row=compare(b,ys[i])
    assert row==compare(alt,zs[i])
    verified[key]=row
    if row['additional_um2']:diff[key]=row
areas['object_delta']=verified
areas['additional']=diff
# Keep an independent check even when the raw plane-loss mask no longer
# intersects the remote TX1 stroke at all.
def tx1(board):
    line,=[v for v in board.GetTracks() if uid(v).startswith('95abe245')]
    hole,=[v for v in board.GetTracks() if uid(v).startswith('93c6bc30')]
    assert line.GetNetname()==hole.GetNetname()=='USB_TX1_N' and line.GetLayer()==B
    assert geom(line)==geom(old[uid(line)]) and geom(hole)==geom(old[uid(hole)])
    assert tuple(hole.GetPosition())==(10415000,17060000) and hole.GetDrillValue()==200000 and not hole.FlashLayer(I4)
    plane=reference(board,I4)
    def clipped():
        cut=shadow(line,B)
        cut.BooleanSubtract(plane)
        outside=pcb.SHAPE_POLY_SET(cut)
        outside.BooleanSubtract(own_disk(hole,I4))
        assert not outside.Area()
        return cut
    cut=clipped()
    plane.Unfracture()
    flat=clipped()
    assert flat.OutlineCount()==1
    pts=flat.COutline(0)
    return cut,flat,flat.Area()/1e6,{tuple(pts.CPoint(j)) for j in range(pts.PointCount())}
original,flat0,area0,vertices0=tx1(a)
def measure_tx1(board):
    result,flat1,area1,vertices1=tx1(board)
    delta=pcb.SHAPE_POLY_SET(result)
    delta.BooleanSubtract(original)
    flat_delta=pcb.SHAPE_POLY_SET(flat1)
    flat_delta.BooleanSubtract(flat0)
    assert not delta.Area() and not flat_delta.Area() and area1==area0 and len(vertices1)==len(vertices0)
    bounds=roundoff(flat0,flat1)
    assert all(v['max_nm']<=1 for v in bounds.values()),bounds
    assert vertices1==vertices0
    assert not flat1.HoleCount(0) and not flat0.HoleCount(0)
    face=sorted(vertices0^vertices1)
    errors=[abs((u-10415000)*math.cos(math.pi/12)-(v-17060000)*math.sin(math.pi/12)-350500) for u,v in face]
    assert max([0]+errors)<=1
    return dict(raw_before_um2=original.Area()/1e6,raw_after_um2=result.Area()/1e6,raw_new_um2=delta.Area()/1e6,
                flat_before_um2=area0,flat_new_um2=flat_delta.Area()/1e6,boundary=bounds,identical_vertex_count=len(vertices1)==len(vertices0),flat_after_um2=area1,face_vertices_nm=face,boundary_error_nm=errors)
areas['usb_tx1']=measure_tx1(b)
assert areas['usb_tx1']==measure_tx1(alt)
areas['sha256']=sha(q)
save(q.parent/'projection.json',areas)
assert not areas['additional'],areas['additional']
print('projections',len(areas['native_projection']),len(dropped))
