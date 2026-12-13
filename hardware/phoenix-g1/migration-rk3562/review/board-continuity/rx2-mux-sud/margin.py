"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
p=ROOT/'rx1-u6-corridoio'/NAME
q=ROOT/'rx2-mux-sud'/NAME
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
pads=[x for i in poses for x in fb[i].Pads() if x.IsOnLayer(F) or x.IsOnLayer(B)]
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
folder=W/'rx2-mux-sud-film'
folder.mkdir(exist_ok=True)
subprocess.run(['kicad-cli','pcb','export','gerbers','--no-protel-ext','--layers',','.join(map(name,layers)),'-o',str(folder)+'/',str(q)],check=True)
art={l:artwork(folder,name(l)) for l in layers}
def centre(prim):
    # U6 uses seven-point closed FreePoly macros with unequal vertex weights.
    # Their Gerber D03 location is the midpoint of the two extrema on each axis.
    if prim.kind=='SMDPad' and prim.closed and len(prim.vertices)==7:
        return tuple(round((max(axis)+min(axis))/2,5) for axis in zip(*prim.vertices))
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
# The six PTHs in U6.31 are integral to this existing exposed-pad pattern.
# Compare the actual hole centres and diameters, mask, paste and layer sets
# with the official parent. Apply the general land clearance to every other pair.
def package_geometry(board):
    f=board.FindFootprintByReference('U6')
    origin=f.GetPosition()
    def relative(item):
        pos=item.GetPosition()
        return (pos.x-origin.x,pos.y-origin.y)
    lands={uid(u):[u.GetNumber(),u.GetNetname(),relative(u),tuple(u.GetSize()),u.GetShape(),
                   u.GetOrientationDegrees(),sorted(u.GetLayerSet().Seq())] for u in f.Pads()}
    ep=f.FindPadByNumber('31')
    assert ep.GetNetname()=='GND' and relative(ep)==(0,0) and tuple(ep.GetSize())==(3200000,1200000)
    assert f.GetLayer()==F and f.GetOrientationDegrees()==0
    holes={}
    for t in board.GetTracks():
        if not via(t):continue
        x,y=relative(t)
        if abs(x)<=1600000 and abs(y)<=600000:
            assert t.GetNetname()=='GND' and t.FlashLayer(F)
            assert abs(x)+t.GetWidth(F)//2<=1600000 and abs(y)+t.GetWidth(F)//2<=600000
            holes[uid(t)]=[(x,y),t.GetWidth(F),t.GetDrillValue(),[name(l) for l in layers if t.FlashLayer(l)]]
    assert len(holes)==6 and {x[0] for x in holes.values()}=={(x,y) for x in (-1200000,0,1200000) for y in (-350000,350000)}
    assert len([x for x in lands.values() if not x[0]])==2
    return dict(pads=lands,barrels=holes)
ep_layout=package_geometry(a)
assert package_geometry(b)==ep_layout
areas['preserved_exposed_pad']=ep_layout
ep_ids=ep_layout['barrels']
ep_holes={via_hole(new[k]) for k in ep_ids}
ep_centre=filmxy(xy(b.FindFootprintByReference('U6').GetPosition()))
assert len(ep_holes)==6 and ep_centre==(17,-20.276)
def thermal_pad(v):
    return v.kind=='SMDPad' and v.net=='GND' and centre(v)==ep_centre
def nearest_hole(prim,land=False,own=None):
    vals=[]
    for h in drill_b:
        if h==own:continue
        if land and h in ep_holes and thermal_pad(prim):continue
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
            if uid(t) in ep_ids and l==F and thermal_pad(v):continue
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
pnet,nnet='USB_RX2_P','USB_RX2_N'
xp,xn='USB_RX1_P','USB_RX1_N'
tp,tn='MUX_TX2_P','MUX_TX2_N'
mp,mn='MUX_TX1_P','MUX_TX1_N'
cc,cc2,en='CC_OUT1_N','CC_OUT2_N','USB_MAIN_ENABLE'
aon,g='+3V3_AON','GND'
uc,uc1='USB_CC2','USB_CC1'
vb='VBUS_PROTECTED'
vs='CC_VBUS_SENSE'
ctl='USB_CC_ENABLE_N'
mode='USB_ORIENTATION'
muxe='USB_MUX_ENABLE_N'
lp='+1V1_LPDDR4'
vp,vn='USB_TX1_P','USB_TX1_N'
wp,wn='USB_TX2_P','USB_TX2_N'
assert refs=={'U6','C1663','C601','C602'}
assert nets=={vp,vn,mp,mn,tp,tn,pnet,nnet,xp,xn,aon,lp,cc,cc2,uc,uc1,ctl,en,muxe,mode,vs,vb,g,
             'SOC_USB_TX_P','SOC_USB_TX_N','SOC_USB_RX_P','SOC_USB_RX_N',''}
assert all(v[0]>.033 for v in courts.values())
assert all(v['radial_annulus_um']>=125 for v in vias.values())
assert all(t.GetWidth()>=200000 and t.GetLayer() not in (I1,I4) for t in changed if not via(t))
assert len(ga)==len(gb)==311 and ga.keys()==gb.keys() and ca.keys()<=cb.keys()
assert {i[:7] for i in ga if ga[i]!=gb[i]}=={'473a7e7','4fe8338','d62fbb5'}|{i[:7] for i in ep_ids}
limits={'80a8e28':.762,'68f4b8b':1.590,'b0c2ba7':1.681,'8cc9c1a':1.641}
assert {i[:7] for i in worse}==set(limits)
assert all(cb[i][0]<=limits[i[:7]] for i in worse)
assert all(cb[i][0]<1.74 for i in cb if new[i].GetNetname() in (pnet,nnet))
assert len(pads)==37 and len(vias)==22 and len(drill_a-drill_b)==18 and len(drill_b-drill_a)==20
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
no_new_loss({'94ba8e7':'VBUS_RAW'})
from check_board import records
ra,rb=records(p.read_text()),records(q.read_text())
# The EN barrels keep identical board records, but the live rings follow
# the transition from In3 to the front. Check both profiles explicitly.
enable={i for i in changes if i.startswith(('18f8c88','80a8e28'))}
assert len(enable)==2
for i in enable:
    assert ra[i]==rb[i] and old[i].GetNetname()==en
    assert geom(old[i])['flashed']==['In3.Cu','B.Cu'] and geom(new[i])['flashed']==['F.Cu','B.Cu']
    assert dict(geom(old[i]),flashed=geom(new[i])['flashed'])==geom(new[i])
assert {i for i in ra.keys()|rb.keys() if ra.get(i)!=rb.get(i)}==(changes.keys()|poses.keys())-enable
assert all(ra[x]==rb[x] for x in ra if x.startswith(('0fc2156','b6b1607','f74f0b8','3025db8','4751da8','13b3d7d','59974ad','24fe73d')))
for c in changes.values():
    for item in c.values():
        if not item:continue
        for pt in ('start','end','at'):
            if pt in item:
                x,y=item[pt]
                assert 7<=x<=21.2 and .9<=y<=25.6,(x,y,item)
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
    assert min(vals)[0]>0 or (key=='0816832' and path is None and min(vals)[0]>=-1e-10),(key,min(vals))
    return dict(uuid=k,points=obj.vertices,radius_mm=radius,min_residual_mm=min(vals))
areas['aon_reserves']=[protected('4751da8',.175,I3),protected('4751da8',.180,I3,[(9.85,-21.35),(9.85,-22.25)]),
    protected('84c6573',.15,I3),protected('9f46061',.180,I3),protected('f6771a9',.134,F)]
areas['aon_reserves']+=[protected(k,r,F) for k,r in (
    ('56940b3',.165),('3b15e5f',.172),('0cbdbfa',.16),('b71abff',.23),
    ('7e824d6',.235),('adba67e',.185),('8b5c238',.185),('5dd59bb',.13),
    ('584ada6',.15),('33db89d',.15),('470d7f7',.16),('1781111',.23))]
areas['aon_reserves'].append(protected('893c825',.22,I3))
def seg(label):
    return new[str(uuid5(NAMESPACE_URL,'phoenix/rx2-mux-sud/'+label))]
def measure(group):
    return round(sum(math.dist(xy(o.GetStart()),xy(o.GetEnd())) for o in group),7)
def run(prefix):
    return [t for i in range(50) if (t:=new.get(str(uuid5(NAMESPACE_URL,'phoenix/rx2-mux-sud/'+prefix+'/'+str(i))))) is not None]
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
# Keep the published lengths and end points available also in the south.
areas['aon_reserves']+=[protected('b6b1607',.175,I3),protected('f74f0b8',.175,I3),
    protected('12a910a',.225,F),protected('c9d39b2',.22,F),protected('66ca3ae',.20,F),
    protected('0816832',.10,F),protected('0816832',.21,F,[(18,-21.98),(18,-23.19)])]
p0,n0=(11.888,24.889),(12.458,24.568)
pr,nr=(17.6,17.65),(18.139,18.188)
pt,nt=(16.282,18.356),(17.070,18.247)
eh,el=(13.77,17.698),(13.39,19.68)
z0,z1,z2=(13.56,24.89),(14.6,22.8),(14.6,21.616)
def group(n,side):
    return [t for t in new.values() if not via(t) and t.GetNetname()==n and t.GetLayer()==side]
def drill_sites(n):
    return {i:[xy(t.GetPosition()),[name(l) for l in layers if t.FlashLayer(l)],cb[i][0],gb[cb[i][1]]]
            for i,t in new.items() if via(t) and t.GetNetname()==n}
def label_test(tag,net,l,group,pad_text,witness,minimum=95):
    return test_path(tag,net,l,marks(group),pad_text,witness,minimum)
def wire(n):
    strokes=[t for k,t in new.items() if not via(t) and t.GetNetname()==n]
    assert all(t.GetWidth()==200000 for t in strokes)
    return dict(strokes=[uid(t) for t in strokes],transitions=drill_sites(n),total=measure(strokes),
                by_layer={name(l):measure(group(n,l)) for l in (F,I2,I3,B)})
for n in (vp,vn,mp,mn,wp,wn,tp,tn,pnet,nnet,xp,xn):
    paths[n]=wire(n)
for a1,a2 in ((vp,vn),(mp,mn),(wp,wn),(tp,tn)):
    assert abs(paths[a1]['total']-paths[a2]['total'])<.000002,(a1,a2)
    assert len(paths[a1]['transitions'])==len(paths[a2]['transitions'])
for tag,n,start,end,clamp,x,y in [('p',pnet,'J1.A11','U6.19','U8.4',p0,pr),('n',nnet,'J1.A10','U6.18','U8.5',n0,nr)]:
    tail=run('rx2'+tag)
    arm=group(n,B)
    inner=group(n,I3)
    front=[t for t in group(n,F) if uid(t) not in {uid(o) for o in tail}]
    assert len(front) and len(arm) and len(inner) and len(tail)
    assert len(paths[n]['strokes'])==len(tail+arm+inner+front)
    assert {tuple(row[0]):set(row[1]) for row in drill_sites(n).values()}=={x:{'F.Cu','B.Cu','In3.Cu'},y:{'F.Cu','In3.Cu'}}
    label_test('rx2-'+tag+'-front',n,F,front,start,[start,x])
    label_test('rx2-'+tag+'-clamp',n,B,arm,clamp,[clamp,x])
    label_test('rx2-'+tag+'-inner',n,I3,inner,'',[x,y])
    label_test('rx2-'+tag+'-mux',n,F,tail,end,[y,end])
    paths[n].update(connector_to_U6=measure(front+inner+tail),connector_to_ESD=measure(front+arm),
                    parts=[measure(span) for span in (front,inner,tail,arm)])
for tag,n,start,end,clamp,x,m,z in [('p',xp,'J1.B11','U6.15','U7.4',(7.152,17.32),(10.39,18.412),(19.987076,18.7)),
                                     ('n',xn,'J1.B10','U6.14','U7.5',(7.164,17.999),(11.14,18.954),(20.18,19.46))]:
    tail=run('rx1'+tag)
    arm=[t for t in group(n,F) if 9<=t.GetStart().x/1e6<13]
    front=[t for t in group(n,F) if t.GetStart().x<9000000]
    rear=group(n,B)
    assert len(paths[n]['strokes'])==len(tail+arm+rear+front)
    assert len(drill_sites(n))==3
    label_test('rx1-'+tag+'-front',n,F,front,start,[start,x])
    label_test('rx1-'+tag+'-clamp',n,F,arm,clamp,[clamp,m])
    label_test('rx1-'+tag+'-rear',n,B,rear,'',[x,m,z])
    label_test('rx1-'+tag+'-mux',n,F,tail,end,[z,end])
    paths[n].update(connector_to_U6=measure(front+rear+tail),parts=[measure(span) for span in (front,rear,tail,arm)])
for n1,n2 in ((pnet,nnet),(xp,xn)):
    assert abs(paths[n1]['connector_to_U6']-paths[n2]['connector_to_U6'])<.000002,(n1,n2)
assert abs(paths[pnet]['connector_to_ESD']-paths[nnet]['connector_to_ESD'])<.000002
for tag,n,lane,pad1,pad2,x in [('p',mp,vp,'U6.17','C601',(18.12,15.016)),('n',mn,vn,'U6.16','C602',(18.68,15.585))]:
    label_test('tx1-'+tag+'-in',lane,F,group(lane,F),pad2+'.2',[pad2+'.2',x])
    label_test('tx1-'+tag+'-out',n,F,group(n,F),pad1+' '+pad2+'.1',[pad1,pad2+'.1'])
for tag,n,pad1,pad2,x,y in [('p',tp,'U6.21','C603.1',pt,(14.95,26.1)),('n',tn,'U6.20','C604.1',nt,(15.08,25.05))]:
    label_test('tx2-'+tag+'-mux',n,F,group(n,F),pad1,[pad1,x])
    label_test('tx2-'+tag+'-inner',n,I2,group(n,I2),'',[x,y])
    label_test('tx2-'+tag+'-out',n,B,group(n,B),pad2,[pad2,y])
min_gap={}
for side,s,t in [(F,vp,vn),(B,vp,vn),(F,mp,mn),(B,wp,wn),(F,tp,tn),(I2,tp,tn),(B,tp,tn),(F,xp,xn),(B,xp,xn),(F,pnet,nnet),(I3,pnet,nnet),(B,pnet,nnet)]:
    value=min(distance(plotted(u),plotted(v)) for u in group(s,side) for v in group(t,side))
    assert value>=.199999
    min_gap[name(side)+' '+s]=value
areas['pairs']=dict(paths=paths,gap=min_gap)
# Width and local attachment of the supply, ground and supporting functions.
test_path('main-enable',en,F,'*','',[eh,el],95)
test_path('via-supply',vb,I2,marks(run('source')),'',[(7,10.6),(9.8,10.7)],335)
test_path('protected-trunk',vb,I2,marks(run('feed')),'',[(12.5,16.75),(12.256,19.01)],745)
test_path('protected-tap',vb,I2,marks(run('tap')),'',[(12.5,22.75),z1],245)
test_path('protected-local',vb,I3,'*','',[z0,z1,z2],145)
test_path('protected-pin',vb,F,'*','U6.30',[z2,'U6.30'],95)
test_path('cc1-f',uc1,F,'*','U6.2',[(15.665,22.043),'U6.2'],95)
test_path('cc1-b',uc1,B,'*','',[(15.665,22.043),(15.85,22.8)],95)
test_path('cc2-f',uc,F,'*','U6.1',[(14.3,22.2),'U6.1'],95)
test_path('cc1-out',cc,F,'*','U6.25',[(15.2,18.137),'U6.25'],95)
test_path('cc2-out',cc2,F,'*','U6.26',[(14.8,18.8),'U6.26'],95)
test_path('cc-control-f',ctl,F,'*','U6.29',[(14,20.9),'U6.29'],95)
test_path('cc-control-b',ctl,B,'* '+marks(known(new,'c509055')),'',[(14,20.9),(16.7,25.05)],95)
test_path('mux-ctrl-f',muxe,F,'*','U6.12',['U6.12',(19.789,20.661)],95)
test_path('mux-ctrl-inner',muxe,I2,'*','',[(21.2,19.9),(19.789,20.661)],95)
test_path('orient-f',mode,F,'*','U6.11',['U6.11',(19.36,21.412)],95)
test_path('orient-b',mode,B,'* '+marks(known(new,'d4327d6')),'R602.2',['R602.2',(19.36,21.412)],95)
test_path('sense-f',vs,F,'*','U6.5',['U6.5',(16.8,22.008)],95)
test_path('sense-b',vs,B,'* '+marks(known(new,'0481af9')),'',[(16.8,22.008),(17.3,22.55)],95)
test_path('mux-power',aon,F,'* '+marks(known(new,'0816832 4a9d69a')),'U6.8 C606.1',['U6.8','C606.1',(18,23.45)],95)
test_path('memory-bypass',lp,B,'* '+marks(known(new,'0fc4d69')),'C1663.1',['C1663.1',(19.7,17.3),(22,17.7)],245)
test_path('memory-return',g,B,marks(run('cap-ground')),'C1663.2',['C1663.2',(17.586,16.204)],145)
test_path('bypass-return',g,B,marks(run('bypass')+known(new,'1c2a3bb')),'C1107.2',['C1107.2',(17.586,16.204)],105)
test_path('g5',g,F,'* '+marks(known(new,'a277133')),'C1105.2',['C1105.2',(12.48,17.625),(13.236,18.24)],175)
test_path('g4',g,F,'* '+marks(known(new,'861b7d4 ef4a94f')),'C1104.2',['C1104.2',(15.324,22.655)],95)
test_path('ep',g,F,'*','U6.31 U6.3 U6.4 U6.13 U6.28',['U6.3','U6.4','U6.13','U6.28','U6.31']+[xy(new[k].GetPosition()) for k in ep_ids],95)
areas['collector']={key:dict(length=measure(run(key)),width=run(key)[0].GetWidth()/1e6) for key in ('source','feed','tap','supply','port')}
# Recheck the differential route, modified support circuits and adjacent fills on the selector.
overlay=ROOT/'overlay'/NAME
if (q.parent/'selector.json').is_file():
    assert sha(overlay)==read(q.parent/'selector.json')['sha256']
alt=load(overlay)
alt_ground,alt_distances=ground(alt)
assert alt_ground==gb
assert all(alt_distances[i][0]==cb[i][0] for i in cb if new[i].GetNetname() in (vp,vn,en,cc,pnet,nnet,uc,xp,xn,tp,tn,wp,wn))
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
pair_items=[t for t in [*b.GetTracks(),*b.GetPads()] if t.GetNetname() in (vp,vn,mp,mn,wp,wn,tp,tn,pnet,nnet,xp,xn)]
areas['native_pair_projection']=reference_test(b,pair_items)
barrels=[t for t in alt_tracks.values() if via(t)]
areas['selector_projection']=reference_test(alt,[alt_tracks[uid(t)] for t in changed]+[alt_pads[uid(t)] for t in pads]+
    [t for t in [*alt.GetTracks(),*alt.GetPads()] if t.GetNetname() in (vp,vn,mp,mn,wp,wn,tp,tn,pnet,nnet,xp,xn)])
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
