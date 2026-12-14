"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
plan=read(W/'route.json')
p=ROOT/plan['source']/NAME
q=ROOT/plan['stage']/NAME
a,b=load(p),load(q)
F,B,I1,I2,I3,I4=pcb.F_Cu,pcb.B_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu
layers=[F,I1,I2,I3,I4,B]
all_layers=[F,I1,I2,I3,I4,B]
# The 600 um In4 rail is checked against its same-layer GND edges and
# the continuous reference on In1. Neighbouring B and In3 projections
# remain subject to the actual filled In4 mask before and after the edit.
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
areas={}
planes={}
coverage={}
for plane,sides in [(I1,(F,I2)),(I4,(I3,B))]:
    before,after=[reference(br,plane) for br in (a,b)]
    assert before.OutlineCount()==after.OutlineCount()==1
    loss=pcb.SHAPE_POLY_SET(before)
    loss.BooleanSubtract(after)
    gain=pcb.SHAPE_POLY_SET(after)
    gain.BooleanSubtract(before)
    hits={}
    for o in [*b.GetTracks(),*b.GetPads(),*b.GetDrawings()]:
        if via(o):continue
        side=next((l for l in sides if o.IsOnLayer(l)),None)
        if side is None or not o.GetBoundingBox().Intersects(loss.BBox()):continue
        sh=shadow(o,side)
        sh.BooleanIntersection(loss)
        if sh.Area():
            hits[uid(o)]=dict(net=o.GetNetname(),loss_um2=sh.Area()/1e6,current=measure_ref(o,side,after))
    for o in changed+pads:
        if via(o) or route_layer(o) not in sides:continue
        cv=measure_ref(o,route_layer(o),after)
        if cv["outside_local_antipads_um2"]:print("cut",uid(o)[:8],o.GetNetname(),cv)
        coverage[uid(o)]=cv
    planes[name(plane)]=dict(loss_mm2=loss.Area()/1e12,gain_mm2=gain.Area()/1e12,hits=hits)
in4=[o for o in changed if not via(o) and o.GetLayer()==I4]
assert not in4
assert all(not x['outside_local_antipads_um2'] for v in planes.values() for hit in v['hits'].values() for x in [hit['current']])
print("coverage",max((v["outside_local_antipads_um2"] for v in coverage.values()),default=None))
# Measure plotted strokes, flashes and planar regions on the routing layers.
folder=W/(plan['stage']+'-film')
folder.mkdir(exist_ok=True)
subprocess.run(['kicad-cli','pcb','export','gerbers','--no-protel-ext','--layers',','.join(map(name,layers)),'-o',str(folder)+'/',str(q)],check=True)
art={l:artwork(folder,name(l)) for l in layers}
def centre(prim):
    return tuple(round(sum(v[i] for v in prim.vertices)/len(prim.vertices),5) for i in (0,1))
def filmxy(pos):
    return (pos[0],-pos[1])
def bounds(v):
    x,y=zip(*v.vertices)
    return min(x)-v.radius,min(y)-v.radius,max(x)+v.radius,max(y)+v.radius
from check_board import edges
art[I4]=list(art[I4])+[film.Primitive("GND","edge",[(x/1e6,-y/1e6) for x,y in edge],0,False) for edge in sorted(edges(b,I4))]
art[I1]=list(art[I1])+[film.Primitive("GND","edge",[(x/1e6,-y/1e6) for x,y in edge],0,False) for edge in sorted(edges(b,I1))]
index={l:[(bounds(v),v) for v in art[l]] for l in layers}
def nearby(l,prim):
    x0,y0,x1,y1=bounds(prim)
    # Candidates beyond the padded rectangle cannot set a minimum below 2 mm.
    group=[v for (u,w,x,y),v in index[l] if (v.net!=prim.net or (prim.net=='N/C' and v is not prim)) and x>x0-2 and y>y0-2 and u<x1+2 and w<y1+2]
    if l in (I1,I4) and prim.net=='GND':
        # The nearest foreign conductor on a reference plane can be more than 2 mm away.
        return [v for v in art[l] if v.net!=prim.net]
    return group
def distance(p,q):
    if len(p.vertices)==1:
        return film.distance(p.vertices[0],p.vertices[0],q)-p.radius
    if len(q.vertices)==1:
        return film.distance(q.vertices[0],q.vertices[0],p)-q.radius
    def directed(x,y):
        pts=x.vertices
        ends=pts[1:]+pts[:1] if x.closed else pts[1:]
        return min(film.distance(s,e,y) for s,e in zip(pts,ends))-x.radius
    return min(directed(p,q),directed(q,p)) if p.closed else directed(p,q)
u1={tuple(round(x,5) for x in filmxy(xy(pad.GetPosition()))) for pad in b.FindFootprintByReference('U1').Pads()}
j3={tuple(round(x,5) for x in filmxy(xy(pad.GetPosition()))) for pad in b.FindFootprintByReference('J3').Pads()}
def gap(l,prim,req=200):
    def limit(z):
        if req==200 and (z.net.startswith("LPDDR4_") or prim.net.startswith("LPDDR4_")):return 76.2
        if req==200 and l==F and z.kind=='SMDPad' and centre(z) in j3:
            return 170
        if req==200 and l==F and z.kind=='SMDPad' and centre(z) in u1:
            return 76.2
        return req
    d,o=min(((distance(prim,z),z) for z in nearby(l,prim)),key=lambda row:row[0]*1000-limit(row[1]))
    req=limit(o)
    if d>=2:
        # A long open area can put the closest projected stroke outside the fast query.
        d,o=min(((distance(prim,z),z) for z in art[l] if z.net!=prim.net), key=lambda row:row[0]*1000-limit(row[1]))
        req=limit(o)
    g=round(d*1000,6)
    return dict(gap_um=g,required_um=req,residual_um=round(g-req,6),foreign_net=o.net,kind=o.kind,nearest_plot_centre=centre(o))
def flash(l,n,pt,k):
    pt=tuple(round(x,5) for x in filmxy(pt))
    matches=[o for o in art[l] if o.kind==k and o.net==n and centre(o)==pt]
    assert len(matches)==1,(n,pt,k,len(matches))
    return matches[0]
def plotted(t):
    l,n=t.GetLayer(),t.GetNetname()
    ends=[filmxy(xy(x)) for x in (t.GetStart(),t.GetEnd())]
    r=t.GetWidth()/2e6
    objects=[o for o in art[l] if o.net==n and o.kind=='track' and (o.vertices==ends or o.vertices==ends[::-1]) and abs(r-o.radius)<1e-8]
    assert len(objects)==1,(uid(t),n,ends,len(objects))
    return objects[0]
def hole(position,r):
    return (position,position,r,'PTH')
drill_a,drill_b=export_drills(p),export_drills(q)
def via_hole(t):
    pos=filmxy(xy(t.GetPosition()))
    h=hole(pos,t.GetDrillValue()/2e6)
    if h in drill_b or h in drill_a:return h
    # Excellon output is rounded to 1 um per axis.
    matches=[d for d in (drill_a.keys()|drill_b.keys()) if d[2:]==h[2:] and d[0]==d[1] and
             all(abs(z-y)<=.000500001 for z,y in zip(d[0],pos))]
    assert len(matches)==1,h
    return matches[0]
def drills(ts):
    return Counter(via_hole(t) for t in ts.values() if via(t))
assert drill_a-drills(old)==drill_b-drills(new)
assert not drills(new)-drill_b and not drills(old)-drill_a
pth={via_hole(t):t.GetNetname() for t in barrels}
for x in b.GetPads():
    if x.GetAttribute()==pcb.PAD_ATTRIB_PTH:
        # Excellon rounds 0.90998 mm to 0.910 mm. Require one round PTH with
        # matching centre and tool within the file's own 1 um resolution.
        if x.GetParentFootprint().GetReference()=='J2':
            pos=filmxy(xy(x.GetPosition()))
            size=x.GetDrillSize()
            assert size.x==size.y
            hits=[h for h in drill_b if h[3]=='PTH' and h[0]==h[1] and
                  max(abs(f-z) for f,z in zip(h[0],pos))<=.000500001 and
                  abs(2*h[2]-size.x/1e6)<=.000500001]
            assert len(hits)==1 and hits[0] not in pth
            pth[hits[0]]=x.GetNetname()
        else:
            pth[hole(filmxy(xy(x.GetPosition())),x.GetDrillSize().x/2e6)]=x.GetNetname()
def nearest_hole(prim,land=False,own=None):
    vals=[]
    for h in drill_b:
        if h==own:continue
        s,e,r,kind=h
        same=pth.get(h)==prim.net
        if same and not (land or own):continue
        req=100 if same and land else 250
        um=round((film.distance(s,e,prim)-r)*1000,6)
        vals.append((round(um-req,6),um,req,s,e))
    return min(vals)
# Reserve only the local B escape and an In2 transition at M6. No
# clock wire or hole is added by this measurement. The launch must still
# clear the native films, including the newly moved K8 return. GND pours
# would be cut by a future barrel, so do not claim a return-plane test
# of the unbuilt clock. Drill-to-drill and SMD-pad gaps are independent.
def clock_window():
    net='EMMC_CLK'
    route=[(37.25,6.75),(37.335485,6.885177),(37.412089,7.020620),
           (37.554624,7.156330),(37.7,7.25),(37.998,7.25)]
    a=b.FindFootprintByReference('U8001').FindPadByNumber('M6')
    assert xy(a.GetPosition())==route[0] and a.GetNetname()==net
    track=film.Primitive(net,'track',[filmxy(point) for point in route],.100,False)
    tip=filmxy(route[-1])
    ring=film.Primitive(net,'ring',[tip],.225,False)
    hole=film.Primitive(net,'drill',[tip],.100,False)
    tr=gap(B,track)
    rings={name(l):gap(l,ring) for l in (B,I2)}
    drills={name(l):gap(l,hole,250) for l in (F,I2,I3,B)}
    pads=min((round(distance(hole,o)*1000-(100 if o.net==net else 250),6),o.net,name(l))
             for l in (B,F) for o in art[l] if o.kind=='SMDPad')
    holes={part.kind:nearest_hole(part) for part in (track,hole,ring)}
    limiting=min([tr['residual_um'],pads[0]]+[v['residual_um'] for v in [*rings.values(),*drills.values()]]+[v[0] for v in holes.values()])
    assert limiting>2, (tr,rings,drills,pads,holes)
    return dict(copper_B=tr,lands=pads,rings=rings,drill=drills,other_drills=holes,
                minimum_um=limiting,axis_mm=route,width_um=200,barrel_um=[450,200],routed=False)
returns['M6_window']=clock_window()
print('M6',returns['M6_window'])
def read_via(t):
    n=t.GetNetname()
    site=xy(t.GetPosition())
    rad=t.GetDrillValue()/2e6
    prim=film.Primitive(n,'drill',[filmxy(site)],rad,False)
    holes={name(l):gap(l,prim,250) for l in layers }
    rings={name(l):gap(l,flash(l,n,site,'ViaPad')) for l in layers if t.FlashLayer(l)}
    lands=[]
    for l in (F,B):
        for v in art[l]:
            if v.kind!='SMDPad':continue
            g=round(distance(prim,v)*1000,6)
            req=100 if v.net==n else 250
            lands.append((round(g-req,6),g,req,v.net,name(l)))
    # Compare both the design centre and the actual rounded machine coordinates.
    drill=via_hole(t)
    true=film.Primitive(n,'drill',[drill[0]],drill[2],False)
    shift=math.dist(drill[0],filmxy(site))*1000
    exact_holes={name(l):gap(l,true,250) for l in layers}
    true_lands=[]
    for l in (F,B):
        for v in art[l]:
            if v.kind!='SMDPad':continue
            g=round(distance(true,v)*1000,6)
            req=100 if v.net==n else 250
            true_lands.append((round(g-req,6),g,req,v.net,name(l)))
    plotted=dict(centre=drill[0],shift_um=shift,minimum_annulus_um=t.GetWidth(F)/2000-drill[2]*1000-shift,
        hole_to_copper=exact_holes,land_residual_gap_required=min(true_lands),
        drill_residual_gap_required=nearest_hole(true,own=drill))
    return dict(excellon=plotted,hole_to_copper=holes,rings=rings,land_residual_gap_required=min(lands),
                drill_residual_gap_required=nearest_hole(prim,own=via_hole(t)),
                nearest_ground_mm=cb.get(uid(t)),radial_annulus_um=(t.GetWidth(F)-t.GetDrillValue())/2000)
def read_part(o,prim,land=False):
    return dict(net=o.GetNetname(),layer=name(route_layer(o)),copper=gap(route_layer(o),prim),
                hole_residual_gap_required=nearest_hole(prim,land),coverage=coverage.get(uid(o)) if route_layer(o) in (I1,I4) else coverage[uid(o)])
vias={uid(t):read_via(t) for t in changed if via(t)}
tracks={uid(t):read_part(t,plotted(t)) for t in changed if not via(t)}
contacts={uid(o):dict(read_part(o,flash(route_layer(o),o.GetNetname() or 'N/C',xy(o.GetPosition()),'SMDPad'),True),
                    pad=o.GetParentFootprint().GetReference()+'.'+o.GetNumber()) for o in pads}
def component_clearance(board,ref):
    side=board.FindFootprintByReference(ref).GetLayer()
    def segments(poly):
        assert poly.OutlineCount()==1
        contour=poly.COutline(0)
        pts=[xy(contour.CPoint(i)) for i in range(contour.PointCount())]
        return list(zip(pts,pts[1:]+pts[:1]))
    ring=board.FindFootprintByReference(ref).GetCourtyard(side)
    nearby=[]
    for fp in board.GetFootprints():
        if fp.GetReference()==ref or fp.GetLayer()!=side:
            continue
        other=fp.GetCourtyard(side)
        if not other.OutlineCount():
            continue
        overlap=pcb.SHAPE_POLY_SET(ring)
        overlap.BooleanIntersection(other)
        assert not overlap.Area()
        gap=min(film.segment_distance(a,b,c,d) for a,b in segments(ring) for c,d in segments(other))
        nearby.append((gap,fp.GetReference()))
    return min(nearby)


courts={ref:component_clearance(b,ref) for ref in sorted(refs)}
print("courts",courts)
for i,v in vias.items():
    print(i[:8],v['radial_annulus_um'],v['drill_residual_gap_required'],v['land_residual_gap_required'],min(x['residual_um'] for x in v['rings'].values()))
    assert v['radial_annulus_um']>=100
assert all(c[0]>0 for c in courts.values())
assert all(t.GetDrillValue()==new[i].GetDrillValue() and t.GetWidth(F)==new[i].GetWidth(F)
           for i,t in old.items() if via(t) and i in new)

from check_board import records
ra,rb=records(p.read_text()),records(q.read_text())
assert {i for i in ra.keys()|rb.keys() if ra.get(i)!=rb.get(i)} == (changes.keys()|poses.keys())
ops=read(W/'actions.json')
assert refs=={r[1] for r in ops if r[0]=='place'}
for ch in poses.values():
    ref=ch['after']['ref']
    assert ch['before']['layer']=='B.Cu'
    assert ref=='R8002' and ch['after']['layer']=='F.Cu'
    assert ch['before']['value']==ch['after']['value']
    assert ch['before']['pads'].keys()==ch['after']['pads'].keys()
assert ga.keys() <= gb.keys()
retired=ca.keys()-cb.keys()
assert not retired
returns['retired']={i:ca[i] for i in sorted(retired)}
for idx,act in enumerate(ops):
    if act[0] not in ('via','functional'):continue
    via_id=str(uuid5(NAMESPACE_URL,'phoenix/rk3562/'+plan['stage']+'/'+str(idx))) if act[0]=='via' else next(i for i in new if i.startswith(act[1]))
    assert [j for j,l in enumerate(layers) if new[via_id].FlashLayer(l)]==act[3]
assert len(gb)==len(ga)+sum(r[0]=='via' and r[1]=='GND' for r in ops)
assert len(cb)==len(ca)-len(retired)+sum(r[0]=='via' and r[1]!='GND' for r in ops)
def wifi_window():
    # A collinear subsegment of the existing stroke over the +3V3_SYS interruption.
    def one(tab,prefix):
        t,=[item for i,item in tab.items() if i.startswith(prefix)]
        return t
    src=one(old,'5141b0bd')
    dst=one(new,'5141b0bd')
    assert all(t.GetWidth()==200000 and t.GetNetname()=='WIFI_D1' and t.GetLayer()==B for t in (src,dst))
    rail=one(new,'4015aed2')
    assert uid(rail) not in changes and rail.GetNetname()=='+3V3_SYS' and rail.GetLayer()==I4
    assert tuple(src.GetEnd())==tuple(dst.GetEnd())
    assert uid(src)==uid(dst) and uid(src) not in changes
    x,y=shadow(src,B),shadow(dst,B)
    x.BooleanSubtract(reference(a,I4))
    y.BooleanSubtract(reference(b,I4))
    d,e=pcb.SHAPE_POLY_SET(x),pcb.SHAPE_POLY_SET(y)
    d.BooleanSubtract(y)
    e.BooleanSubtract(x)
    print('WIFI_D1',x.Area(),y.Area(),d.Area(),e.Area(),x.BBox().GetX())
    assert x.Area()==y.Area() and x.Area()>0
    assert d.Area()==0 and e.Area()==0 and x.BBox().GetX()>51900000-1000
    return uid(dst),dict(previous_stroke=uid(src),crossing=uid(rail),previous_um2=x.Area()/1e6,
                 current_um2=y.Area()/1e6,removed_um2=d.Area()/1e6,added_um2=e.Area()/1e6)
window,proof=wifi_window()
# Measure the original part of 994946ee, the new capsule and the complete
# stroke independently, on both boards. Only openings due to the actual
# via of this same net are separated from the missing plane polygons.
def back_io(br,tab):
    key,=[i for i in tab if i.startswith('994946ee')]
    barrel,=[i for i in tab if i.startswith('8f440928')]
    pre,post=old[key],tab[key]
    assert pre.GetNetname()==post.GetNetname()=='+3V3_IO'
    assert pre.GetLayer()==post.GetLayer()==B and pre.GetWidth()==post.GetWidth()==250000
    assert tuple(pre.GetStart())==tuple(post.GetStart())==(47400000,39200000)
    assert tuple(post.GetEnd())==tuple(pre.GetEnd())==(52184000,38368000)
    assert key not in changes and barrel not in changes
    def component(o):
        return math.dist(tuple(o.GetEnd()),tuple((old if o is pre else tab)[barrel].GetPosition()))/1e3
    d0,d1=component(pre),component(post)
    assert d1==d0<225
    ext=pcb.PCB_TRACK(br)
    ext.SetLayer(B)
    ext.SetNet(post.GetNet())
    ext.SetWidth(post.GetWidth())
    ext.SetStart(vec((52,38.4)))
    ext.SetEnd(post.GetEnd())
    def uncovered(o,board,items):
        raw=shadow(o,B)
        raw.BooleanSubtract(reference(board,I4))
        external=pcb.SHAPE_POLY_SET(raw)
        for t in items.values():
            if via(t) and t.GetNetname()==o.GetNetname():
                external.BooleanSubtract(own_disk(t,I4))
        return raw,external
    def difference(x,y):
        a=pcb.SHAPE_POLY_SET(x)
        a.BooleanSubtract(y)
        return a.Area()/1e6
    px,reference_area=uncovered(pre,a,old)
    orig_raw,orig=uncovered(pre,br,tab)
    full_raw,full=uncovered(post,br,tab)
    added_raw,added=uncovered(ext,br,tab)
    assert not added.Area()
    assert not difference(full,orig) and not difference(orig,full)
    assert not difference(full,reference_area) and not difference(orig,reference_area)
    assert difference(reference_area,full)==0
    assert not difference(orig_raw,px)
    return key,dict(previous_raw_um2=px.Area()/1e6,current_raw_um2=full_raw.Area()/1e6,
           previous_um2=reference_area.Area()/1e6,current_um2=full.Area()/1e6,
           extension_raw_um2=added_raw.Area()/1e6,extension_external_um2=added.Area()/1e6,
           removed_um2=difference(reference_area,full),added_um2=difference(full,reference_area),
           terminal_to_via_um=[d0,d1],barrel=barrel,layer='B.Cu')
rear,back_proof=back_io(b,new)
assert all(not v['outside_local_antipads_um2'] or
    (i==rear and v['outside_local_antipads_um2']==back_proof['current_um2']) for i,v in coverage.items())

# Check the complete pre-existing gap under a remote IO supply stroke. The tiny
# raw refill delta must be entirely inside the original via's own antipad.
def unmasked(board,item,barrel):
    assert item.GetLayer()==I2 and barrel.FlashLayer(I1)
    raw=shadow(item,I2)
    raw.BooleanSubtract(reference(board,I1))
    out=pcb.SHAPE_POLY_SET(raw)
    out.BooleanSubtract(own_disk(barrel,I1))
    return raw,out
def io_gap(br,tab):
    strip,=[t for i,t in new.items() if i.startswith('958a7905')]
    barrel,=[t for i,t in new.items() if i.startswith('9db49d32')]
    assert uid(strip) not in changes and uid(barrel) not in changes
    assert strip.GetNetname()==barrel.GetNetname()=='+3V3_IO'
    assert all(geom(t)==geom(tab[uid(t)]) for t in (strip,barrel))
    x,u=unmasked(a,old[uid(strip)],old[uid(barrel)])
    y,v=unmasked(br,tab[uid(strip)],tab[uid(barrel)])
    def diff(px,py):
        z=pcb.SHAPE_POLY_SET(px)
        z.BooleanSubtract(py)
        return z
    added=diff(y,x)
    raw=added.Area()/1e6
    added.BooleanSubtract(own_disk(barrel,I1))
    metrics=dict(strip=uid(strip),via=uid(barrel),previous_raw_um2=x.Area()/1e6,current_raw_um2=y.Area()/1e6,
                 raw_added_um2=raw,external_added_um2=added.Area()/1e6,previous_external_um2=u.Area()/1e6,
                 current_external_um2=v.Area()/1e6,external_gain_um2=diff(u,v).Area()/1e6,
                 external_loss_um2=diff(v,u).Area()/1e6)
    io_vias=lambda items:{i:geom(t) for i,t in items.items() if via(t) and t.GetNetname()=='+3V3_IO'}
    diff_vias=edits(io_vias(old),io_vias(tab),lambda v:v)
    assert not diff_vias
    moved,=[i for i in tab if i.startswith('8f440928')]
    assert xy(tab[moved].GetPosition())==(52.295,38.377)
    assert [l for l in layers if tab[moved].FlashLayer(l)]==[F,B]
    # The moved barrel cannot mask the pre-existing gap near 958a7905.
    assert not own_disk(tab[moved],I1).BBox().Intersects(shadow(strip,I2).BBox())
    assert not own_disk(old[moved],I1).BBox().Intersects(shadow(strip,I2).BBox())
    before=measure_ref(old[uid(strip)],I2,reference(a,I1))
    after=measure_ref(tab[uid(strip)],I2,reference(br,I1))
    assert before['outside_local_antipads_um2']==after['outside_local_antipads_um2']
    metrics['beyond_all_own_um2']=after['outside_local_antipads_um2']
    print('IO',metrics)
    assert added.Area()==diff(u,v).Area()==diff(v,u).Area()==0 and u.Area()==v.Area()
    return metrics
io=io_gap(b,new)
print('Uncovered at losses',[(i,row) for pl in planes.values() for i,row in pl['hits'].items() if row['current']['outside_local_antipads_um2']])
# Refill may intersect a pre-existing window. Compare exactly the same unchanged
# item before and after. Subtract the old raw opening FIRST, then clip to the
# individual owned via antipads on this plane. Also compare both independently
# clipped polygons, recording any nanometre-level rounding slivers.
def retained_loss_windows(board,tab,pads_now):
    before_pads={uid(t):t for t in a.GetPads()}
    previous=grouped(t for t in old.values() if via(t))
    current=grouped(t for t in tab.values() if via(t))
    def diff(px,py):
        z=pcb.SHAPE_POLY_SET(px)
        z.BooleanSubtract(py)
        return z
    metrics={}
    for pl in planes.values():
        for i,row in pl['hits'].items():
            area=row['current']['outside_local_antipads_um2']
            if not area:continue
            if i==io['strip']:
                assert area==io['beyond_all_own_um2']
                continue
            assert i[:8] in ('9508a571','f3a79e5d','cf079f34') and i not in changes
            if i in before_pads:
                u,v=before_pads[i],pads_now[i]
                assert position(u.GetParentFootprint())==position(v.GetParentFootprint())
                assert tuple(u.GetSize())==tuple(v.GetSize()) and u.GetShape()==v.GetShape()
            else:
                u,v=old[i],tab[i]
                assert geom(u)==geom(v)
            side=route_layer(u)
            ref=ref_layer[side]
            net=u.GetNetname()
            assert side==route_layer(v) and net==v.GetNetname()==row['net']
            def unowned(mask,inventory):
                poly=pcb.SHAPE_POLY_SET(mask)
                for t in inventory.get(net,()):
                    poly.BooleanSubtract(own_disk(t,ref))
                return poly
            x,y=shadow(u,side),shadow(v,side)
            assert diff(x,y).Area()==diff(y,x).Area()==0
            x.BooleanSubtract(reference(a,ref))
            y.BooleanSubtract(reference(board,ref))
            d0,d1=unowned(x,previous),unowned(y,current)
            added=diff(y,x)
            direct=unowned(added,current)
            assert direct.Area()==0 and d1.Area()<=d0.Area() and d1.Area()/1e6==area
            secondary=diff(d1,d0).Area()/1e6
            assert secondary==0
            metrics[i]=dict(net=net,layer=name(side),plane=name(ref),
                raw_um2=[o.Area()/1e6 for o in (x,y)],external_um2=[o.Area()/1e6 for o in (d0,d1)],
                raw_added_um2=added.Area()/1e6,raw_removed_um2=diff(x,y).Area()/1e6,
                raw_added_external_um2=direct.Area()/1e6,clipped_added_um2=secondary,
                clipped_removed_um2=diff(d0,d1).Area()/1e6)
    return metrics
loss_windows=retained_loss_windows(b,new,{uid(t):t for t in b.GetPads()})
returns['inherited_windows']={window:proof,io['strip']:io,rear:back_proof,**loss_windows}

returns['perimeter_mm']={i:[ca.get(i),cb[i]] for i in cb if new[i].GetNetname() in ['ETH_RESET_GPIO_N','ETH_TXCLK','WIFI_REG_ON','+3V3_IO','EXP_I2C_SDA','EXP_SPI_CLK','EXP_GPIO0','EXP_GPIO2','EXP_GPIO3','EXP_SPI_CS1_N','EXP_UART_TX','EXP_SPI_MISO','EXP_SPI_CS0_N','EXP_SPI_MOSI']}
returns['mdi_mm']={i:[ca.get(i),cb[i]] for i in cb if new[i].GetNetname().startswith(('ETH_MDI0','ETH_MDI1','ETH_MDI2','ETH_MDI3'))}
# Every new or displaced trace retains at least the full 200 um.
assert all(via(t) or (t.GetWidth()>=200000 and t.GetLayer() in ref_layer) for t in changed)
assert all(row['radial_annulus_um']>=125 for row in vias.values())
# Bound every increase in geometric distance to a ground via common to In1 and In4.
print('Worse',worse)
ceilings={'37e6fb0f':1.559}
for key,limit in {'cf0be9c6':1.667,'3e3c8ceb':.991,'4fe15165':1.157,'fc677e6e':.935,'ef2d147b':1.91,'1e7042c6':1.015,'eee09f13':1.699}.items():
    k,=[i for i in cb if i.startswith(key)]
    assert cb[k][0]<=limit
for key,limit in [('8f440928',.659),('ceec5abc',1.795),('b74636bc',1.069)]:
    via_id,=[i for i in cb if i.startswith(key)]
    assert cb[via_id][0]<=limit
assert all(x[0]<=1.001 for i,x in cb.items() if i.startswith('00edbe7f'))
assert all(x[0]<1.83 for i,x in cb.items() if new[i].GetNetname()=='EXP_GPIO2')
for i,x in cb.items():
    if i.startswith(('40b10549','32de36ad')):
        assert x[0]<=(1.483 if i.startswith('40b10549') else 1.730)
assert set(i[:8] for i in worse)<=ceilings.keys(),worse
assert all(cb[i][0]<=ceilings[i[:8]] and cb[i][1]==ca[i][1] for i in worse)
assert len(cb.keys()-ca.keys())==2
assert all(cb[i][0]<{'EMMC_CMD':1.130,'EMMC_IO_1V8':.771}[new[i].GetNetname()] for i in cb.keys()-ca.keys())
returns['emmc_mm']={i:[ca.get(i),cb[i]] for i in cb if new[i].GetNetname().startswith(('EMMC_','SOC_EMMC_'))}
pmic_nets=['PMIC_SW4','PMIC_SW5','PMIC_VDC','PMIC_PWRON_N','PMIC_SCL','VDDA0V9_PMU','RESET_N','VDD_NPU','+3V3_SYS','+3V3_SD','+3V3_IO','+1V8_SYS']
returns['pmic_mm']={i:[ca.get(i),cb[i]] for i in cb if new[i].GetNetname() in pmic_nets}
print('Via changes',[(i,ca[i],cb[i]) for i in changes.keys() & cb.keys() & ca.keys()])
assert all((cb[i][0]<ca[i][0] or i[:8] in ceilings) and cb[i][0]<2 for i in changes.keys() & cb.keys() & ca.keys())
assert max(cb[i][0] for i in cb if new[i].GetNetname() in ['ETH_MDI1_P','ETH_MDI1_N']) < 1.99
assert all(cb[i][0]<2 for i in cb if i in changes)
assert all(cb[i][0]<.646 for i in cb if i.startswith('33fdd01a'))
returns['upper_bounds_mm']=ceilings
# On both variants check all four MDI pairs end-to-end, including J2 on both faces.
pnet,nnet='ETH_MDI0_P','ETH_MDI0_N'
overlay=ROOT/'overlay'/NAME
assert sha(overlay)==read(q.parent/'selector.json')['sha256']
alt=load(overlay)
alt_ground,alt_distances=ground(alt)
assert alt_ground==gb and all(alt_distances[i][0]==cb[i][0] for i in cb if new[i].GetNetname() in nets)
alt_tracks={uid(t):t for t in alt.GetTracks()}
alt_pads={uid(t):t for t in alt.GetPads()}
assert retained_loss_windows(alt,alt_tracks,alt_pads)==loss_windows
assert io_gap(alt,alt_tracks)==io
assert back_io(alt,alt_tracks)==(rear,back_proof)
assert all(geom(alt_tracks[uid(t)])==geom(t) for t in changed)
assert all(xy(alt_pads[uid(t)].GetPosition())==xy(t.GetPosition()) for t in pads)
# Repeat the predecessor's projection checks on every surviving object
# as well as all replaced series, including same-layer SMT terminals.
parent_metrics=read(p.parent/'margini.json')
assert parent_metrics['sha256']==sha(p)
old_projection=parent_metrics['areas']['native_projection']
assert old_projection==parent_metrics['areas']['selector_projection']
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
            assert row['outside_local_antipads_um2']==(proof['current_um2'] if uid(o)==window else back_proof['current_um2'] if uid(o)==rear else 0),(uid(o),o.GetNetname(),row)
            result[uid(o)+'-'+name(side)]=row
    return result
areas['native_projection']=projection(b)
dropped=set(old_projection)-set(areas['native_projection'])
assert all(k[:36] in changes and k[:36] not in new for k in dropped)
for k in old_projection.keys() & areas['native_projection'].keys():
    assert areas['native_projection'][k]['outside_local_antipads_um2']<=old_projection[k]['outside_local_antipads_um2']
areas['inherited_count']=len(old_projection)
areas['replaced_projections']=sorted(dropped)
barrels=[t for t in alt_tracks.values() if via(t)]
by_net=grouped(barrels)
areas['selector_projection']=projection(alt)
for ref in (alt,b):
    # The selector must also reproduce the exact inherited window, not just its area.
    mask=shadow(new[window],B)
    mask.BooleanSubtract(reference(a,I4))
    clip=shadow(new[window],B)
    clip.BooleanSubtract(reference(ref,I4))
    assert mask.Area()/1e6==clip.Area()/1e6==proof['previous_um2']
    for x,y in ((mask,clip),(clip,mask)):
        delta=pcb.SHAPE_POLY_SET(x)
        delta.BooleanSubtract(y)
        assert delta.Area()==0
assert areas['native_projection']==areas['selector_projection']
# The pre-existing VBAT_PG crossing on B must be identical on both options.
vbat,=[o for i,o in old.items() if i.startswith('414011fe')]
assert uid(vbat) not in changes and vbat.GetNetname()=='WIFI_VBAT_PG'
def inherited_window(obj,side):
    data=[]
    for board,table in ((a,old),(b,new),(alt,alt_tracks)):
        assert geom(obj)==geom(table[uid(obj)])
        raw=shadow(table[uid(obj)],side)
        raw.BooleanSubtract(reference(board,ref_layer[side]))
        data.append(raw)
    deltas=[]
    for one in data[1:]:
        diffs=[]
        for x,y in [(data[0],one),(one,data[0])]:
            test=pcb.SHAPE_POLY_SET(x)
            test.BooleanSubtract(y)
            diffs.append(test.Area()/1e6)
        deltas.append(diffs)
        assert not any(diffs)
    return dict(raw_um2=[o.Area()/1e6 for o in data],bidirectional_diffs_um2=deltas)
returns['inherited_windows'][uid(vbat)]=inherited_window(vbat,B)
# The MOSI crossing on In3 is just south of the modified In4 corner.
# Compare the actual polygons in both directions. An area comparison alone
# would not detect a translation.
mosi,=[t for i,t in new.items() if i.startswith('bcb47104')]
assert uid(mosi) not in changes and mosi.GetNetname()=='EXP_SPI_MOSI' and mosi.GetLayer()==I3
returns['inherited_windows'][uid(mosi)]=inherited_window(mosi,I3)
for prefix in ('9508a571','f3a79e5d','cf079f34'):
    obj,=[t for t in [*new.values(),*b.GetPads()] if uid(t).startswith(prefix)]
    assert uid(obj) not in changes and uid(obj) not in contacts
    layer=route_layer(obj)
    if isinstance(obj,pcb.PAD):
        masks=[]
        for board in (a,b,alt):
            item,=[p for p in board.GetPads() if uid(p)==uid(obj)]
            assert item.GetNetname()==obj.GetNetname() and xy(item.GetPosition())==xy(obj.GetPosition())
            clipped=shadow(item,layer)
            clipped.BooleanSubtract(reference(board,ref_layer[layer]))
            masks.append(clipped)
        for mask in masks[1:]:
            for x,y in ((masks[0],mask),(mask,masks[0])):
                diff=pcb.SHAPE_POLY_SET(x)
                diff.BooleanSubtract(y)
                assert diff.Area()==0
        returns['inherited_windows'][uid(obj)]=dict(raw_um2=[o.Area()/1e6 for o in masks],bidirectional_diffs_um2=[[0,0],[0,0]])
    else:returns['inherited_windows'][uid(obj)]=inherited_window(obj,layer)
print('VBAT_PG',returns['inherited_windows'][uid(vbat)])
# Repeat the predecessor's drill-to-edge and CS0 checks using this plot.
g2=p.parent
controls=read(g2/'vincoli.json')['extra_checks']
prev_stitch=controls['ground_stitch']
assert prev_stitch not in changes
stitch=read_via(new[prev_stitch])
cs0ids,=[x['only'] for x in read(g2/'vincoli.json')['sections'] if x['label']=='91 EXP_SPI_CS0_N']
assert all(i not in changes for i in cs0ids)
cs0gap=min(gap(I3,plotted(new[i]))['residual_um'] for i in cs0ids)
assert cs0gap>=controls['cs0_residual_um']
returns['gpio2_held']=dict(edge_stitch=stitch,cs0=cs0gap)
save(q.parent/'margini.json',dict(sha256=sha(q),areas=areas,edits=changes,components=poses,planes=planes,returns=returns,tracks=tracks,vias=vias,contacts=contacts,courtyards=courts,lengths={n:[length(a,n),length(b,n)] for n in sorted(nets|set(parent_metrics['lengths'])|{'ETH_TXCLK','PHY_TXCLK','ETH_RESET_GPIO_N','+3V3_SYS','+1V8_SYS','EXP_GPIO2','EXP_GPIO3','EXP_UART_TX','EXP_SPI_CS1_N','EXP_SPI_MISO'})}))
