"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
p=ROOT/'partitore-ddr-nord'/NAME
q=ROOT/'mdi3-lancio-phy'/NAME
a,b=load(p),load(q)
F,B,I1,I2,I3,I4=pcb.F_Cu,pcb.B_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu
layers=[F,I1,I2,I3,I4,B]
all_layers=[F,I1,I2,I3,I4,B]
ref_layer={F:I1,I2:I1,I3:I4,B:I4}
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
def measure_ref(o,l,plane):
    sh=shadow(o,l)
    sh.BooleanSubtract(plane)
    outside=sh.Area()/1e6
    if outside:
        for t in barrels:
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
            if k[:8] in keys:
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
print("coverage",max(v["outside_local_antipads_um2"] for v in coverage.values()))
# Measure plotted strokes, flashes and planar regions on the routing layers.
folder=W/'mdi3-lancio-phy-film'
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
def gap(l,prim,req=200):
    def limit(z):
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
    return dict(hole_to_copper=holes,rings=rings,land_residual_gap_required=min(lands),
                drill_residual_gap_required=nearest_hole(prim,own=via_hole(t)),
                nearest_ground_mm=cb.get(uid(t)),radial_annulus_um=(t.GetWidth(F)-t.GetDrillValue())/2000)
def read_part(o,prim,land=False):
    return dict(net=o.GetNetname(),layer=name(route_layer(o)),copper=gap(route_layer(o),prim),
                hole_residual_gap_required=nearest_hole(prim,land),coverage=coverage.get(uid(o)) if route_layer(o)==I4 else coverage[uid(o)])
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
def hole_list(rows):
    return sorted([s,e,r*2,k,count] for (s,e,r,k),count in rows.items())
def land(key):
    ref,num=key.split('.')
    return b.FindFootprintByReference(ref).FindPadByNumber(num)
erosion={}
def test_path(tag,net,l,segments,labels,witness,minimum):
    objects=[t for k,t in new.items() if not via(t) and t.GetLayer()==l and t.GetNetname()==net and
             (k[:8] in segments.split() or (k in changes and '*' in segments))]
    assert objects
    objects+=[land(label) for label in labels.split()]
    shape=pcb.SHAPE_POLY_SET()
    for t in objects:
        assert t.GetNetname()==net
        part=pcb.SHAPE_POLY_SET()
        t.TransformShapeToPolygon(part,l,0,25,pcb.ERROR_INSIDE)
        shape.BooleanAdd(part)
    probes=[vec(v) if type(v)!=str else land(v).GetPosition() for v in witness]
    def supports(um):
        poly=pcb.SHAPE_POLY_SET(shape)
        poly.Deflate(um*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        return any(all(poly.COutline(i).PointInside(x) and poly.Contains(x) for x in probes) for i in range(poly.OutlineCount()))
    lo,hi=0,1001
    while hi-lo>1:
        mid=(lo+hi)//2
        if supports(mid):lo=mid
        else:hi=mid
    print(tag,lo,flush=True)
    assert lo>=minimum,(tag,lo,minimum)
    erosion[tag]=dict(net=net,layer=name(l),erosion_radius_um=lo,required_um=minimum,witness=witness,items=sorted(uid(t) for t in objects))
print('residui',sorted([(r['copper']['residual_um'],k[:7],r['net'],r['copper']['foreign_net']) for k,r in (tracks | contacts).items()])[:10],flush=True)
print('holes',min([(r['hole_residual_gap_required'][0],k[:7],r['net']) for k,r in (tracks | contacts).items()]),flush=True)
assert all(row['copper']['residual_um']>=0 and row['hole_residual_gap_required'][0]>=0 for row in [*tracks.values(),*contacts.values()])
for row in vias.values():
    assert min(row['land_residual_gap_required'][0],row['drill_residual_gap_required'][0])>=0
    assert min(x['residual_um'] for x in [*row['rings'].values(),*row['hole_to_copper'].values()])>=0
assert ga.keys()<=gb.keys()
print("hits",[(v['net'],v['loss_um2'],v['current']['outside_local_antipads_um2']) for pl in planes.values() for v in pl['hits'].values()])
print("worse",[(new[i].GetNetname(),ca[i][0],cb[i][0]) for i in worse])
v='+1V0_PHY'
g='GND'
phy='+3V3_PHY'
tap='ETH_CENTER_TAP'
cfg='PHY_CFG_LDO1'
reset='PHY_RESET_N'
scl,sda='I2C0_SCL','I2C0_SDA'
pnet,nnet='ETH_MDI3_P','ETH_MDI3_N'
assert refs=={'C501','C513','C531','R529'}
assert nets=={v,g,phy,tap,cfg,reset,scl,sda,'CHASSIS',pnet,nnet}
assert all(vv[0]>.01 for vv in courts.values())
assert all(t.GetWidth()>=200000 and t.GetLayer() not in (I1,I4) for t in changed if not via(t))
assert len(ga)==312 and len(gb)==313 and not worse and ca.keys()<=cb.keys()
assert {i[:7] for i in ga if ga[i]!=gb[i]}=={'c247f44'}
assert len(pads)==8 and len(drill_a-drill_b)==6 and len(drill_b-drill_a)==9
assert all(vv['radial_annulus_um']>=125 for vv in vias.values())
assert all(not x['outside_local_antipads_um2'] for x in coverage.values())
assert all(not r['current']['outside_local_antipads_um2'] for pl in planes.values() for r in pl['hits'].values())
from check_board import records
ra,rb=records(p.read_text()),records(q.read_text())
assert {i for i in ra.keys()|rb.keys() if ra.get(i)!=rb.get(i)}==(changes.keys()|poses.keys())
def tag(label):
    return str(uuid5(NAMESPACE_URL,'phoenix/mdi3-lancio-phy/'+label))
def run(prefix):
    return [t for i in range(50) if (t:=new.get(tag(prefix+'/'+str(i)))) is not None]
def known(source,keys):
    result=[]
    for key in keys.split():
        t,=[o for k,o in source.items() if k.startswith(key)]
        result.append(t)
    return result
def marks(items):
    return ' '.join(uid(t)[:8] for t in items)
def group(n,side,source=new):
    return [t for t in source.values() if not via(t) and t.GetNetname()==n and t.GetLayer()==side]
def drill_sites(n):
    return {i:[xy(t.GetPosition()),[name(l) for l in layers if t.FlashLayer(l)],cb[i][0],gb[cb[i][1]]]
            for i,t in new.items() if via(t) and t.GetNetname()==n}
def label_test(label,net,l,group,pad_text,witness,minimum=95):
    return test_path(label,net,l,marks(group),pad_text,witness,minimum)
def measure(group):
    return round(sum(math.dist(xy(o.GetStart()),xy(o.GetEnd())) for o in group),9)
def pos(key):
    return xy(land(key).GetPosition())
def check_chain(items,start,end,via_at=None):
    # Rebuild the copper centreline without relying on UUID sort or track direction.
    left=items[:]
    node=start
    total=0.
    passed=False
    while left:
        chosen=[]
        for t in left:
            x,y=xy(t.GetStart()),xy(t.GetEnd())
            if node in (x,y):
                chosen.append((t,y if node==x else x))
        assert len(chosen)==1,(node,chosen)
        t,nxt=chosen[0]
        left.remove(t)
        total+=math.dist(node,nxt)
        node=nxt
        if node==via_at:
            assert not passed
            passed=total
    assert node==end and (via_at is None or passed)
    assert abs(measure(items)-total)<1e-8
    return total,passed
paths={}
for net,label,phy_pin,clamp,jack in [(pnet,'p','U5.9','U23.4','J2.P8'),(nnet,'n','U5.10','U23.5','J2.P9')]:
    site=drill_sites(net)
    assert list(site)==[tag('t'+label)]
    loc,flash_sides,dg,ground_site=site[tag('t'+label)]
    assert flash_sides==['F.Cu','B.Cu'] and dg<1.01
    front=group(net,F)
    back=group(net,B)
    assert all(t.GetWidth()==200000 for t in front+back)
    assert not any(t.GetNetname()==net and not via(t) and t.GetLayer() not in (F,B) for t in new.values())
    front_mm,_=check_chain(front,pos(phy_pin),loc)
    back_mm,stub_mm=check_chain(back,pos(clamp),pos(jack),loc)
    assert abs(back_mm-measure(group(net,B,old)))<1e-8
    paths[net]=dict(transition=site,front=front_mm,jack_to_clamp=back_mm,stub=stub_mm,main=front_mm+back_mm-stub_mm,phy_to_clamp=front_mm+stub_mm)
    label_test('mdi3-'+label+'-phy',net,F,front,phy_pin,[phy_pin,loc])
    label_test('mdi3-'+label+'-jack',net,B,back,clamp+' '+jack,[clamp,loc,jack])
for key in ('front','main','stub','jack_to_clamp','phy_to_clamp'):
    assert abs(paths[pnet][key]-paths[nnet][key])<.000005
areas['lengths_and_vias_mm']=paths
# Check the transitions around the high-current feed independently of total length.
va,vb=(64.17,34.55),(64.69,35.71)
gc=(63.758,35.163)
assert {xy(x.GetPosition()) for x in known(new,'e080ef9 ef325ad')}=={va,vb}
for t in known(new,'e080ef9 ef325ad'):
    assert via(t) and t.GetWidth(F)==600000 and t.GetDrillValue()==300000
for side,start,end,feed,label in [(I3,(64.96,33.20),(65.01,35.85),'power-internal','inner'),(B,(64.86,33.94),(65.01,35.85),'power-bottom','lower')]:
    label_test(label+'-trunk',v,side,run(feed),'',[start,end],750)
    label_test(label+'-feed',v,side,run(feed)+run(label+'-tie'),'',[(65.0,34.57),va,vb],290)
label_test('pump',v,F,known(new,'c58b43a')+run('power-phy')+run('power-tie'),'U5.8',['U5.8',va,vb])
label_test('bypass',v,B,run('cap513'),'C513.1',[vb,'C513.1'],190)
label_test('reset',reset,B,run('reset'),'C501.1',['C501.1',(69.35,30.98)])
label_test('center',tap,F,run('tap'),'J2.P1 C531.1',['J2.P1','C531.1'],145)
label_test('shield','CHASSIS',I3,run('shield'),'',[(76.4,13.02),(76.4,26.98)],190)
label_test('configuration',cfg,F,group(cfg,F),'R529.1',['R529.1',(63.75,36.4)])
label_test('configuration-inner',cfg,I2,run('cfgi'),'',[(63.75,36.4),(63.15,35.35)])
for key,side,source in [('1e8335b',I2,(68.8,26.8)),('fcfaa22',B,(71.11,30.6))]:
    label_test('phy-'+key,phy,side,known(new,key),'',[source,(72.815,32.204)])
for key,side,net,x,y in [('sclf',F,scl,(71.30,25.40),(73.16,27.87)),('scli',I2,scl,(73.16,27.87),(75.55,30.8)),('sdai',I2,sda,(71.875,26.925),(72.875,29.775))]:
    label_test(key,net,side,run(key),'',[x,y])
for k,side,pin,site,limit in [('g512',F,'C512.2',gc,130),('g522',B,'C522.2',gc,130),('g513',B,'C513.2',(66.48,34.75),145),
    ('g501',B,'C501.2',(68.36,31.2),125),('g531',F,'C531.2',(71.50,27.89),145),('g529',F,'R529.2',(75.20,37.5),120)]:
    assert min(math.dist(site,pt) for pt in gb.values())<.000002
    label_test(k,g,side,run(k),pin,[pin,site],limit)
assert lengths[tap][1]<lengths[tap][0] and lengths[reset][1]<lengths[reset][0]
# Preserve the existing mechanical keepout and record a conservative residual to its enclosing circle.
cent=(70.2,34.)
box=next(z.GetBoundingBox() for z in b.Zones() if z.GetZoneName()=='H8105 mechanical reservation')
rr=max(abs(u-vv) for pt in [xy(box.GetOrigin()),xy(box.GetEnd())] for u,vv in zip(pt,cent))
assert rr<2.711
areas['mounting_H8105_mm']={}
for net in [pnet,nnet]:
    gap=min(film.point_segment(cent,xy(t.GetStart()),xy(t.GetEnd()))-t.GetWidth()/2e6-2.711 for t in group(net,F))
    assert gap>0,(gap,net)
    areas['mounting_H8105_mm'][net]=gap
# Reopen the independent current selection. Require copper under both faces
# of MDI3 and every changed stroke or pad on this variant too.
overlay=ROOT/'overlay'/NAME
assert sha(overlay)==read(q.parent/'selector.json')['sha256']
alt=load(overlay)
alt_ground,alt_distances=ground(alt)
assert alt_ground==gb and all(alt_distances[i][0]==cb[i][0] for i in cb if new[i].GetNetname() in nets)
alt_tracks={uid(t):t for t in alt.GetTracks()}
alt_pads={uid(t):t for t in alt.GetPads()}
assert all(geom(alt_tracks[uid(t)])==geom(t) for t in changed)
assert all(xy(alt_pads[uid(t)].GetPosition())==xy(t.GetPosition()) for t in pads)
def projection(board):
    planes={l:reference(board,l) for l in (I1,I4)}
    assert all(plane.OutlineCount()==1 for plane in planes.values())
    result={}
    selected=[t for t in board.GetTracks() if uid(t) in changes or t.GetNetname() in (pnet,nnet)]
    selected+=[t for t in board.GetPads() if uid(t) in contacts or t.GetNetname() in (pnet,nnet)]
    for o in selected:
        if via(o):continue
        sides=[F,B] if isinstance(o,pcb.PAD) and o.GetAttribute()==pcb.PAD_ATTRIB_PTH else [route_layer(o)]
        for side in sides:
            row=measure_ref(o,side,planes[ref_layer[side]])
            assert row['outside_local_antipads_um2']==0,(uid(o),o.GetNetname(),row)
            result[uid(o)+'-'+name(side)]=row
    return result
areas['native_projection']=projection(b)
barrels=[t for t in alt_tracks.values() if via(t)]
areas['selector_projection']=projection(alt)
assert areas['native_projection']==areas['selector_projection']

save(q.parent/'margini.json',dict(parent=sha(p),trial=sha(q),edits=changes,components=poses,planes=planes,returns=returns,
    drills=dict(removed=hole_list(drill_a-drill_b),added=hole_list(drill_b-drill_a)),
    projected_groups=areas,lengths_mm=lengths,courtyard_mm=courts,vias=vias,tracks=tracks,contacts=contacts,erosion=erosion))
