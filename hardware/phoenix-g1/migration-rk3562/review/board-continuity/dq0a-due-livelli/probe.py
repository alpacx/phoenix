"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
from uuid import uuid5,NAMESPACE_URL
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
for pl,v in planes.items():
 for i,h in v["hits"].items():
  if h["current"]["outside_local_antipads_um2"]:print("loss",pl,i,h)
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
u2={tuple(round(x,5) for x in filmxy(xy(pad.GetPosition()))) for pad in b.FindFootprintByReference("U2").Pads()}
u1={tuple(round(x,5) for x in filmxy(xy(pad.GetPosition()))) for pad in b.FindFootprintByReference('U1').Pads()}
j3={tuple(round(x,5) for x in filmxy(xy(pad.GetPosition()))) for pad in b.FindFootprintByReference('J3').Pads()}
def gap(l,prim,req=200):
    def limit(z):
        if req==200 and (z.net.startswith("LPDDR4_") or prim.net.startswith("LPDDR4_")):return 76.2
        if req==200 and l==F and z.kind=='SMDPad' and centre(z) in j3:
            return 170
        if req==200 and l==F and z.kind=='SMDPad' and centre(z) in u2:return 100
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
    jointly_plotted=next((pair for pair in ({'1af35fe5','e84b7e0e'},{'1291d7f4','97dd546a'}) if uid(t)[:8] in pair),set())
    if uid(t)[:8] in jointly_plotted:
        # These two pre-existing, identical supply strokes must remain paired
        # on the PCB, and each must have its own matching Gerber primitive.
        for table in (old,new):
            x,y=[o for k,o in table.items() if k[:8] in jointly_plotted]
            assert x.GetNetname()==y.GetNetname()=='+1V1_LPDDR4'
            assert x.GetWidth()==y.GetWidth()==500000 and x.GetLayer()==y.GetLayer()==I2
            assert x.GetStart()==y.GetStart() and x.GetEnd()==y.GetEnd()
        assert len(objects)==2 and len({id(o) for o in objects})==2
        return objects[sorted(jointly_plotted).index(uid(t)[:8])]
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
# Retain the M6 envelope, including the In2 ring, and the original plotted
# centreline. The copper already exists on B and turns up to F at the via.
a_board=a
def clock_window():
    net='EMMC_CLK'
    route=[(37.25,6.75),(37.335485,6.885177),(37.412089,7.020620),
           (37.554624,7.156330),(37.7,7.25),(37.998,7.25)]
    a=b.FindFootprintByReference('U8001').FindPadByNumber('M6')
    pad=xy(a.GetPosition())
    assert pad==(37.25,6.7356) and a.GetNetname()==net
    assert a.GetSize().x==a.GetSize().y==250000
    assert math.dist(pad,route[0])+.100<.125
    original={i for i,t in old.items() if t.GetNetname()==net}
    revised={i for i,t in new.items() if t.GetNetname()==net}
    assert original==revised
    changed_clk=original & changes.keys()
    assert len(changed_clk)==3
    moved,=[i for i in changed_clk if via(new[i])]
    assert moved.startswith('27b0e44d')
    for i in changed_clk-{moved}:
        assert old[i].GetWidth()==new[i].GetWidth()==200000 and old[i].GetLayer()==new[i].GetLayer()
        assert old[moved].GetPosition() in (old[i].GetStart(),old[i].GetEnd())
        assert new[moved].GetPosition() in (new[i].GetStart(),new[i].GetEnd())
        assert min(xy(new[i].GetStart())[0],xy(new[i].GetEnd())[0])>41.7
    assert all(geom(new[i])==geom(old[i]) for i in original-changed_clk)
    assert length(b,net)==length(a_board,net)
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
    print("window-min",limiting,flush=True)
    assert limiting>2, (tr,rings,drills,pads,holes)
    return dict(copper_B=tr,lands=pads,rings=rings,drill=drills,other_drills=holes,
                minimum_um=limiting,axis_mm=route,width_um=200,barrel_um=[450,200],land_mm=pad,routed=True)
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
assert len(refs)==len(poses) and len(contacts)==len(pads)
for edit in poses.values():
    a0,b0=edit['before'],edit['after']
    assert all(a0[k]==b0[k] for k in ('layer','ref','value'))
    assert {k:v[:2]for k,v in a0['pads'].items()}=={k:v[:2]for k,v in b0['pads'].items()}
assert ga.keys() <= gb.keys()
retired=ca.keys()-cb.keys()
assert not retired
returns['retired']={i:ca[i] for i in sorted(retired)}
for idx,act in enumerate(ops):
    if act[0] not in ('via','functional','external'):continue
    via_id=str(uuid5(NAMESPACE_URL,'phoenix/rk3562/'+plan['stage']+'/'+str(idx))) if act[0]=='via' else next(i for i in new if i.startswith(act[1]))
    assert [j for j,l in enumerate(layers) if new[via_id].FlashLayer(l)]==act[3]
assert len(gb)==len(ga)+sum(r[0]=='via' and r[1]=='GND' for r in ops)
assert len(cb)==len(ca)-len(retired)+sum(op[0]=='via' and op[1]!='GND' for op in ops)
save(q.parent/'margini.json',dict(sha256=sha(q),edits=changes,components=poses,planes=planes,coverage=coverage,tracks=tracks,vias=vias,courtyards=courts,contacts=contacts,returns=returns))

def lowest(it):
 return min(it,default=None)
def residual(x):
 return x['residual_um'] if type(x)==dict else x[0]
rows={}
for side,table in [('tracks',tracks),('contacts',contacts)]:
 for col in ['copper','hole_residual_gap_required']:
  rows[side+'_'+col]=lowest((residual(v[col]),i) for i,v in table.items())
for k in ['hole_to_copper','rings','land_residual_gap_required','drill_residual_gap_required']:
 for mach in [False,True] if k!='rings' else [False]:
  def values(v):
   o=(v['excellon'] if mach else v)[k]
   return o.items() if isinstance(o,dict) else [('all',o)]
  rows[('plot_' if mach else '')+k]=lowest((residual(z),i,l)for i,v in vias.items() for l,z in values(v))
rows['annulus_over_100']=lowest((v['excellon']['minimum_annulus_um']-100,i) for i,v in vias.items())
rows['courtyard']=lowest((v[0]*1000,i,v[1]) for i,v in courts.items())
save(q.parent/'cam.json',dict(sha256=sha(q),counts=[len(tracks),len(vias),len(contacts)],minimum_residual_um=rows))

assert all(row is None or row[0]>=0 for row in rows.values())
print('Residual reference openings are itemised in guard.json and projection.json')
