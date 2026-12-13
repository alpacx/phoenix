"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
p=ROOT/'rx1-u7-ponte'/NAME
q=ROOT/'rx1-u6-corridoio'/NAME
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
    return dict(raw_um2=outside,outside_single_24gons_um2=nominal,outside_local_antipads_um2=sh.Area()/1e6)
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
folder=W/'rx1-u6-corridoio-film'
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
    assert d<2 or (l in (I1,I4) and prim.net=="GND")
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
pnet,nnet='USB_RX1_P','USB_RX1_N'
vp,vn='USB_TX1_P','USB_TX1_N'
mp,mn='MUX_TX1_P','MUX_TX1_N'
cc,cc2,en='CC_OUT1_N','CC_OUT2_N','USB_MAIN_ENABLE'
aon,g='+3V3_AON','GND'
uc,vb='USB_CC2','VBUS_PROTECTED'
pa,na=(7.152,17.32),(7.164,17.999)
pz,nz=(10.39,18.412),(11.14,18.954)
p1,n1=(19.987076,18.70),(20.18,19.46)
eh,el=(13.77,17.698),(13.39,19.68)
g5,g2=(13.31,18.24),(14.055,19.895)
c2=(13.50,20.35)
c1o,c2o=(15.2,18.137),(14.38,18.168)
c1=(15.054,16.267)
assert refs=={'C1107','R603'} and nets=={pnet,nnet,en,cc,cc2,uc,vb,g,aon}
assert all(v[0]>.04 for v in courts.values())
assert all(v['radial_annulus_um']>=125 for v in vias.values())
assert all(t.GetWidth()>=200000 and t.GetLayer() not in (I1,I4) for t in changed if not via(t))
assert len(ga)==309 and len(gb)==311 and ga.keys()<=gb.keys() and len(ca.keys()-cb.keys())==1 and next(iter(ca.keys()-cb.keys())).startswith('a8f2e61')
assert {i[:7] for i in ga if ga[i]!=gb[i]}=={'1bf83ee','d62fbb5'}
assert not worse
assert all(cb[i][0]<1.39 for i in cb if new[i].GetNetname() in (pnet,nnet))
assert all(cb[i][0]<.72 for i in cb.keys()-ca.keys() if new[i].GetNetname()==en)
for site in (g5,g2,(14.842,17.57),(15.85,16.159)):
    t,=[t for t in barrels if xy(t.GetPosition())==site]
    assert uid(t) in gb
# Recompute the local projection from scratch on each board. Keep the
# pre-existing dark area only if its full geometry and all sources agree.
def beyond(board,t):
    l=t.GetLayer()
    cut=shadow(t,l)
    cut.BooleanSubtract(reference(board,ref_layer[l]))
    disks={}
    for v in board.GetTracks():
        if via(v) and v.GetNetname()==t.GetNetname():
            disk=own_disk(v,ref_layer[l])
            if disk.BBox().Intersects(shadow(t,l).BBox()):
                disks[uid(v)]=geom(v)
                cut.BooleanSubtract(disk)
    return cut,disks
def no_new_loss(allowed):
    assert all(not x['outside_local_antipads_um2'] for x in coverage.values())
    for pl in planes.values():
        for k,r in pl['hits'].items():
            if not r['current']['outside_local_antipads_um2']:continue
            assert k in old and k not in changes and k[:7] in allowed and r['net']==allowed[k[:7]]
            assert r['loss_um2']<.02 and geom(old[k])==geom(new[k])
            l=old[k].GetLayer()
            r['previous']=measure_ref(old[k],l,reference(a,ref_layer[l]))
            assert r['previous']['outside_local_antipads_um2']==r['current']['outside_local_antipads_um2']
            v1,d1=beyond(a,old[k])
            v2,d2=beyond(b,new[k])
            assert d1==d2 and d1 and v1.Area()/1e6==v2.Area()/1e6==r['current']['outside_local_antipads_um2']
            r['local_disks']=sorted(d1)
            for x,y,key in [(v2,v1,'added_outside_um2'),(v1,v2,'recovered_outside_um2')]:
                diff=pcb.SHAPE_POLY_SET(x)
                diff.BooleanSubtract(y)
                r[key]=diff.Area()/1e6
                assert r[key]==0,(k,key,r)
no_new_loss({'678f3ab':'WIFI_VBAT','7a83897':'WIFI_VBAT'})
from check_board import records
ra,rb=records(p.read_text()),records(q.read_text())
assert {i for i in ra.keys()|rb.keys() if ra.get(i)!=rb.get(i)}==changes.keys()|poses.keys()
assert all(ra[x]==rb[x] for x in ra if x.startswith(('0fc2156','b6b1607','f74f0b8','3025db8','4751da8','13b3d7d','59974ad','24fe73d')))
for c in changes.values():
    for item in c.values():
        if not item:continue
        for pt in ('start','end','at'):
            if pt in item:
                x,y=item[pt]
                assert 10.06<=x<=21.02 and 15.2<=y<=23.45,(x,y,item)
# Check the Mac AON envelopes against every moved footprint, via and plotted stroke.
# The lateral displacement allowance is added on both sides.
def protected(key,radius,layer,path=None):
    k,=[i for i in old if i.startswith(key)]
    assert ra[k]==rb[k] and new[k].GetLayer()==layer and new[k].GetNetname()=='+3V3_AON'
    obj=film.Primitive('reserved','track',path or plotted(new[k]).vertices,radius,False)
    vals=[]
    for o in changed:
        if o.GetNetname()==aon:continue
        if via(o):
            pos=filmxy(xy(o.GetPosition()))
            vals.append((distance(obj,film.Primitive('hole','drill',[pos],o.GetDrillValue()/2e6,False))-.25,uid(o),'drill'))
            if o.FlashLayer(layer):
                vals.append((distance(obj,flash(layer,o.GetNetname(),xy(o.GetPosition()),'ViaPad'))-.2,uid(o),'via'))
        elif route_layer(o)==layer:
            vals.append((distance(obj,plotted(o))-.2,uid(o),'copper'))
    for o in pads:
        if o.GetNetname()==aon:continue
        if route_layer(o)==layer:
            vals.append((distance(obj,flash(layer,o.GetNetname() or 'N/C',xy(o.GetPosition()),'SMDPad'))-.2,uid(o),'pad'))
    assert min(vals)[0]>0,(key,min(vals))
    return dict(uuid=k,points=obj.vertices,radius_mm=radius,min_residual_mm=min(vals))
areas['aon_reserves']=[protected('4751da8',.175,I3),protected('4751da8',.180,I3,[(9.85,-21.35),(9.85,-22.25)]),
    protected('84c6573',.15,I3),protected('9f46061',.180,I3),protected('f6771a9',.134,F)]
areas['aon_reserves']+=[protected(k,r,F) for k,r in (
    ('56940b3',.165),('3b15e5f',.172),('0cbdbfa',.16),('b71abff',.23),
    ('7e824d6',.235),('adba67e',.185),('8b5c238',.185),('5dd59bb',.13),
    ('584ada6',.15),('33db89d',.15),('470d7f7',.16),('1781111',.23))]
areas['aon_reserves'].append(protected('893c825',.22,I3))
def seg(label):
    return new[str(uuid5(NAMESPACE_URL,'phoenix/rx1-u6-corridoio/'+label))]
def measure(group):
    return round(sum(math.dist(xy(o.GetStart()),xy(o.GetEnd())) for o in group),7)
def run(prefix):
    return [t for i in range(50) if (t:=new.get(str(uuid5(NAMESPACE_URL,'phoenix/rx1-u6-corridoio/'+prefix+'/'+str(i))))) is not None]
def known(source,keys):
    result=[]
    for key in keys.split():
        t,=[o for k,o in source.items() if k.startswith(key)]
        result.append(t)
    return result
def marks(items):
    return ' '.join(uid(t)[:8] for t in items)
areas['aon_reserves']+=[protected(k,.15,I3) for k in ('f34f8bf','fadcfe3','1d21fb0','850d911','82f4df0')]
paths={}
def prior(prefix):
    return [t for i in range(50) if (t:=new.get(str(uuid5(NAMESPACE_URL,'phoenix/rx1-u7-ponte/'+prefix+'/'+str(i))))) is not None]
v0,=known(old,'a8f2e61')
v1=seg('cc1-north')
assert v0.GetNetname()==v1.GetNetname()==cc and xy(v1.GetPosition())==c1
assert cb[uid(v1)][0]<ca[uid(v0)][0]
areas['cc_return']=dict(previous=[uid(v0),ca[uid(v0)]],current=[uid(v1),cb[uid(v1)]])
for tag,n,start,end,clamp,x,y,z in [('p',pnet,'J1.B11','U6.15','U7.4',pa,pz,p1),('n',nnet,'J1.B10','U6.14','U7.5',na,nz,n1)]:
    launch=prior(tag+'-in')
    first=prior(tag+'-mid')
    stub=prior(tag+'-esd')
    second=run(tag+'-mid')
    mux=run(tag+'-mux')
    assert launch and first and stub and second and mux
    route=launch+first+second+mux
    assert {uid(t) for t in route+stub}=={k for k,t in new.items() if not via(t) and t.GetNetname()==n}
    assert all(t.GetWidth()==200000 and t.GetNetname()==n for t in route+stub)
    assert all(o.GetLayer()==F for o in launch+stub+mux) and all(o.GetLayer()==B for o in first+second)
    assert xy(launch[0].GetStart())==xy(land(start).GetPosition()) and xy(mux[0].GetStart())==xy(land(end).GetPosition())
    assert xy(stub[-1].GetEnd())==xy(land(clamp).GetPosition())
    assert xy(launch[-1].GetEnd())==x and xy(first[-1].GetEnd())==y and xy(second[-1].GetEnd())==xy(mux[-1].GetEnd())==z
    for part in (launch+first+second,first+stub,mux):
        assert all(xy(t.GetEnd())==xy(u.GetStart()) for t,u in zip(part,part[1:]))
    states=[t for t in barrels if t.GetNetname()==n]
    assert len(states)==3 and {xy(t.GetPosition()) for t in states}=={x,y,z}
    assert all({l for l in layers if t.FlashLayer(l)}=={F,B} and t.GetWidth(F)==450000 and t.GetDrillValue()==200000 for t in states)
    test_path(tag+'-in',n,F,marks(launch),start,[start,x],95)
    test_path(tag+'-mid',n,B,marks(first+second),'',[x,y,z],95)
    test_path(tag+'-esd',n,F,marks(stub),clamp,[y,clamp],95)
    test_path(tag+'-mux',n,F,marks(mux),end,[z,end],95)
    paths[n]=dict(length=measure(route),segments=[measure(group) for group in (launch,first,second,mux)],
        clamp_branch_mm=measure(stub),to_clamp_mm=measure(launch+first+stub),
        transitions={uid(t):[xy(t.GetPosition()),cb[uid(t)][0],gb[cb[uid(t)][1]]] for t in states},strokes=[uid(t) for t in route])
    assert abs(measure(route+stub)-lengths[n][1])<.00001
assert abs(paths[pnet]['length']-paths[nnet]['length'])<.000002 and abs(paths[pnet]['to_clamp_mm']-paths[nnet]['to_clamp_mm'])<.000002
assert all(k not in changes for k,t in old.items() if t.GetNetname() in (vp,vn,mp,mn))
min_gap={}
for side,s,t in [(F,vp,vn),(B,vp,vn),(F,pnet,nnet),(B,pnet,nnet)]:
    def traces(sig):
        return [plotted(o) for o in new.values() if not via(o) and o.GetLayer()==side and o.GetNetname()==sig]
    value=min(distance(x,y) for x in traces(s) for y in traces(t))
    assert value>=.199999
    min_gap[name(side)+' '+s]=value
areas['pairs']=dict(paths=paths,gap=min_gap)
test_path('cc1-b',cc,B,'*','R603.2',['R603.2',c1],95)
test_path('cc1-f',cc,F,'*','U6.25',['U6.25',c1o],95)
test_path('cc1-top',cc,F,'*','U14.1',['U14.1',c1],95)
test_path('cc1-x',cc,I3,'*','',[c1,c1o],95)
test_path('cc2-x',cc2,I3,'*','',[(14.1,17.25),c2o],95)
test_path('cc2-f',cc2,F,'* '+marks(known(new,'1e166b2')),'U6.26',['U6.26',c2o],95)
test_path('en-west',en,B,'*','',[(11.4,19.51),el],95)
test_path('en-cross',en,I3,'*','',[el,eh],95)
test_path('en-north',en,B,'*','',[(13.8,16.45),eh],95)
test_path('cc2-usb-b',uc,B,'*','',[(10.06,19.93),c2],95)
test_path('cc2-usb-f',uc,F,'*','',[(13.15,20.529),c2],95)
test_path('pull',aon,B,'*','R603.1 C1107.1',['R603.1','C1107.1',(17.1,15.77)],95)
test_path('bypass',aon,B,marks(run('bypass')),'C1107.1',['C1107.1',(17.1,15.77)],145)
test_path('g7',g,B,marks(run('g-bypass')),'C1107.2',['C1107.2',(17.75,16.95)],105)
test_path('g5',g,F,'* '+marks(known(new,'a277133')),'C1105.2',['C1105.2',(12.48,17.625),g5],175)
test_path('g46',g,B,marks(run('g46')),'C1646.2',['C1646.2',(20.945,19.325)],145)
test_path('vbus',vb,I2,'*','',[(12.5,15.2),(12.5,22.75)],745)
rail=known(old,'2b67854 6f6b8b6 a5b9ac7 0929deb 8a5472b')
assert all(t.GetWidth()==1500000 and t.GetNetname()==vb for t in run('rail')+rail)
areas['collector']=dict(before=measure(rail),after=measure(run('rail')),width_mm=1.5)
print('matching',paths[pnet]['length'],paths[nnet]['length'],min_gap)
# Recheck the differential route, modified support circuits and adjacent fills on the selector.
overlay=ROOT/'overlay'/NAME
if (q.parent/'selector.json').is_file():
    assert sha(overlay)==read(q.parent/'selector.json')['sha256']
alt=load(overlay)
alt_ground,alt_distances=ground(alt)
assert alt_ground==gb
assert all(alt_distances[i][0]==cb[i][0] for i in cb if new[i].GetNetname() in (vp,vn,en,cc,pnet,nnet,uc))
alt_tracks={uid(t):t for t in alt.GetTracks()}
alt_pads={uid(t):t for t in alt.GetPads()}
assert all(geom(alt_tracks[uid(t)])==geom(t) for t in changed)
assert all(xy(alt_pads[uid(t)].GetPosition())==xy(t.GetPosition()) for t in pads)
def reference_test(board,items):
    grounds={l:reference(board,l) for l in (I1,I4)}
    assert all(plane.OutlineCount()==1 for plane in grounds.values())
    result={}
    for o in items:
        if via(o):continue
        side=route_layer(o)
        row=measure_ref(o,side,grounds[ref_layer[side]])
        assert row['outside_local_antipads_um2']==0,(uid(o),o.GetNetname(),row)
        result[uid(o)]=row
    return result
pair_items=[t for t in [*b.GetTracks(),*b.GetPads()] if t.GetNetname() in (vp,vn,mp,mn,pnet,nnet)]
areas['native_pair_projection']=reference_test(b,pair_items)
barrels=[t for t in alt_tracks.values() if via(t)]
areas['selector_projection']=reference_test(alt,[alt_tracks[uid(t)] for t in changed]+[alt_pads[uid(t)] for t in pads]+
    [t for t in [*alt.GetTracks(),*alt.GetPads()] if t.GetNetname() in (vp,vn,mp,mn,pnet,nnet)])
assert areas['native_pair_projection'].items()<=areas['selector_projection'].items()
# Measure the real B.Cu turn in the alternative current selector.
def selector_fit():
    folder=W/'selector-film'
    folder.mkdir(exist_ok=True)
    subprocess.run(['kicad-cli','pcb','export','gerbers','--no-protel-ext','--layers',name(B),'-o',str(folder)+'/',str(overlay)],check=True)
    native_art,native_index=art[B],index[B]
    art[B]=artwork(folder,name(B))
    index[B]=[(bounds(v),v) for v in art[B]]
    answer={}
    for o in changed+pads:
        v=alt_tracks.get(uid(o)) or alt_pads[uid(o)]
        net=v.GetNetname()
        if via(v):
            site=xy(v.GetPosition())
            prim=film.Primitive(net,'drill',[filmxy(site)],v.GetDrillValue()/2e6,False)
            answer[uid(v)+'/bore']=gap(B,prim,250)
            if v.FlashLayer(B):
                answer[uid(v)+'/pad']=gap(B,flash(B,net,site,'ViaPad'))
        elif route_layer(v)==B:
            prim=flash(B,net,xy(v.GetPosition()),'SMDPad') if isinstance(v,pcb.PAD) else plotted(v)
            answer[uid(v)]=gap(B,prim)
    for o in known(alt_tracks,'940be4d 3db4086 13b6115 b84dd6a'):
        answer[uid(o)]=gap(B,plotted(o))
    assert min(row['residual_um'] for row in answer.values())>=0
    art[B],index[B]=native_art,native_index
    return answer
areas['selector_rear_margins']=selector_fit()
areas['selector_turn_projection']=reference_test(alt,known(alt_tracks,'940be4d 3db4086 13b6115 b84dd6a a82f979 cdaff12'))

save(q.parent/'margini.json',dict(parent=sha(p),trial=sha(q),edits=changes,components=poses,planes=planes,returns=returns,
    drills=dict(removed=hole_list(drill_a-drill_b),added=hole_list(drill_b-drill_a)),
    projected_groups=areas,lengths_mm=lengths,courtyard_mm=courts,vias=vias,tracks=tracks,contacts=contacts,erosion=erosion))
