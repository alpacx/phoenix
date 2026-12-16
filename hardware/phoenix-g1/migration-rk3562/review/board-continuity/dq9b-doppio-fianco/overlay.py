"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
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
def cut_group(side,keys,net,pads):
    # Clip each item against ground before union to avoid propagating
    # sub-micron polygon rounding from a remote changed bend into the crossing.
    def measure(br,src):
        sh,cut=pcb.SHAPE_POLY_SET(),pcb.SHAPE_POLY_SET()
        plane=reference(br,ref_layer[side])
        def include(obj):
            projected=shadow(obj,side)
            sh.BooleanAdd(projected)
            projected.BooleanSubtract(plane)
            if projected.Area():cut.BooleanAdd(projected)
        for k,t in sorted(src.items()):
            if k in keys:
                assert t.GetLayer()==side and t.GetNetname()==net
                include(t)
        for key in pads:
            ref,num=key.split('.')
            pad=br.FindFootprintByReference(ref).FindPadByNumber(num)
            assert pad.IsOnLayer(side) and pad.GetNetname()==net
            include(pad)
        return dict(total_um2=sh.Area()/1e6,without_ground_um2=cut.Area()/1e6)
    return dict(before=measure(a,old),after=measure(b,new))
def group_ids(layer,net,cond):
    return [k[:8] for k,t in new.items() if k in changes and not via(t) and t.GetNetname()==net and t.GetLayer()==layer and cond(t)]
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
for k in old_projection.keys() & areas['native_projection'].keys():
    assert areas['native_projection'][k]['outside_local_antipads_um2']<=old_projection[k]['outside_local_antipads_um2']
areas['selector_projection']=projection(alt)
x,y=areas.values(); save(q.parent/'diff.json',{k:[x.get(k),y.get(k)] for k in x.keys()|y.keys() if x.get(k)!=y.get(k)})
assert areas['native_projection']==areas['selector_projection']
for key,item in areas['native_projection'].items():
    assert item['outside_local_antipads_um2']<=old_projection.get(key,{}).get('outside_local_antipads_um2',0)
assert all(not hit['outside_local_antipads_um2'] for key,hit in areas['native_projection'].items() if key[:36] in changes)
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
    return cut,flat.Area()/1e6,{tuple(pts.CPoint(j)) for j in range(pts.PointCount())}
original,area0,vertices0=tx1(a)
def measure_tx1(board):
    result,area1,vertices1=tx1(board)
    delta=pcb.SHAPE_POLY_SET(result)
    delta.BooleanSubtract(original)
    assert not delta.Area() and area1<=area0 and len(vertices1)==len(vertices0)
    face=sorted(vertices0^vertices1)
    errors=[abs((u-10415000)*math.cos(math.pi/12)-(v-17060000)*math.sin(math.pi/12)-350500) for u,v in face]
    assert max([0]+errors)<=1
    return dict(raw_before_um2=original.Area()/1e6,raw_after_um2=result.Area()/1e6,raw_new_um2=delta.Area()/1e6,
                flat_before_um2=area0,flat_after_um2=area1,face_vertices_nm=face,boundary_error_nm=errors)
areas['usb_tx1']=measure_tx1(b)
assert areas['usb_tx1']==measure_tx1(alt)
areas['sha256']=sha(q)
save(q.parent/'projection.json',areas)
print('projections',len(areas['native_projection']),len(dropped))
