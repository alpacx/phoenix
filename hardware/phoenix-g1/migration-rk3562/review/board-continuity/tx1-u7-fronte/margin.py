"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
p=ROOT/'pmu-u431-c465'/NAME
q=ROOT/'tx1-u7-fronte'/NAME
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
folder=W/'tx1-u7-fronte-film'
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
g7=(11.522,17.395)
g9=(10.822,20.462)
g2=(13.685,19.27)
c1=(10.55,18.944)
c2=(10.70,21.107)
c3=(13.662,20.017)
vb='VBUS_RAW'
pg='VBUS_PROTECTED'
vp,vn='USB_TX1_P','USB_TX1_N'
dp,dm='USB_DP','USB_DM'
cc1,cc2='USB_CC1','USB_CC2'
v1,v2=(7.11,18.69),(9.263,18.36)
for tag,n,labels in [('tx-p',vp,'J1.A2 U7.1'),('tx-n',vn,'J1.A3 U7.2')]:
    test_path(tag,n,F,'*',labels,labels.split(),95)
    assert all(t.GetLayer()==F and not via(t) for t in new.values() if t.GetNetname()==n)
test_path('dp',dp,F,'* b7d7ea31 25a62936 2b13c725 294ecc89 715258e2','J1.A6 J1.B6 U9.1',['J1.A6','J1.B6','U9.1'],92)
test_path('dm',dm,F,'* 8d673f05','J1.A7 U9.2',['J1.A7',(8.635,20.26),'U9.2'],90)
test_path('dm-b7',dm,F,'6f2d52f9 68bed52e','J1.B7',['J1.B7',(7.05,19.435)],92)
test_path('dm-link',dm,I2,'d099ed9e','',[(7.05,19.435),(8.635,20.26)],95)
test_path('u7-return','GND',F,'* c64fd915','U7.3 U7.8 C1105.2',['U7.3','U7.8',g7,'C1105.2',(13.8,17.75)],175)
test_path('u9-return','GND',F,'*','U9.3 U9.8',['U9.3','U9.8',g9],145)
test_path('u9-west','GND',F,'*','U9.3',[(9.3,20.3),g9,'U9.3'],95)
test_path('raw-ports',vb,F,'* c6010b39','J1.A4 J1.B9',['J1.A4',v2,v1,'J1.B9'],145)
test_path('raw-collector',vb,I2,'* 160adbb7','',[(3.8,18.2),v1,v2],300)
test_path('vbus-protected',pg,I2,'*','',[(12.5,11),(12.5,22.75)],748)
test_path('cc1-a5',cc1,F,'* 2122ec11 48e05b32','J1.A5',['J1.A5',c1],95)
test_path('cc1-mid',cc1,I2,'*','',[c1,c2],95)
test_path('cc1-clamp',cc1,F,'*','U9.4',[c2,'U9.4'],95)
test_path('cc1-out',cc1,B,'* a8d95152','',[c2,(12.2,21.45)],95)
test_path('cc2-mid',cc2,B,'*','',[(7.164,20.75),c3],95)
test_path('cc2-clamp',cc2,F,'*','U9.5',[c3,'U9.5',(13.15,22.25)],95)
test_path('main-enable','USB_MAIN_ENABLE',B,'*','',[(8.27,17.23),(5.95,19.55)],95)
assert all(gb[k]==ga[k] for k in ga) and len(ga)==304 and len(gb)==307
assert set(gb.values())-set(ga.values())=={g7,g9,g2}
assert not worse
assert refs=={'U7','U9'}
assert all(v[0]>.34 for v in courts.values())
assert all(v['radial_annulus_um']>=125 for v in vias.values())
assert all(not x['outside_local_antipads_um2'] for x in coverage.values())
assert all(not row['current']['outside_local_antipads_um2'] for pl in planes.values() for row in pl['hits'].values())
assert all(row['net'] in (vb,cc1,cc2) for pl in planes.values() for row in pl['hits'].values())
assert all(c['hole_residual_gap_required'][0]>=0 for c in contacts.values())
assert all(x['copper']['residual_um']>=0 for x in tracks.values())
for site in (g7,g9,g2):
    item,=[v for v in barrels if xy(v.GetPosition())==site]
    assert item.GetNetname()=='GND'
    assert all(item.FlashLayer(l) and reference(b,l).Contains(item.GetPosition()) for l in [I1,I4])
for site in (v1,v2):
    item,=[v for v in barrels if xy(v.GetPosition())==site]
    assert item.GetNetname()==vb and (item.GetWidth(F),item.GetDrillValue())==(600000,300000)
    assert {l for l in layers if item.FlashLayer(l)}=={F,I2}
from check_board import records
ra,rb=records(p.read_text()),records(q.read_text())
assert {i for i in ra.keys()|rb.keys() if ra.get(i)!=rb.get(i)}==changes.keys()|poses.keys()
assert nets=={vp,vn,dp,dm,cc1,cc2,'GND','USB_RX1_P','USB_RX1_N',vb,pg,'USB_MAIN_ENABLE',''}
for i,c in changes.items():
    for item in c.values():
        if not item:continue
        for pt in ('start','end','at'):
            if pt in item:
                x,y=item[pt]
                assert (5.94<=x<=14.11 and 15.9<=y<=22.3) or (item['net']==pg and 12.5<=x<=12.67 and 11<=y<=22.75),(i,x,y)
assert all(ra[x]==rb[x] for x in ra if x.startswith(('0fc2156','b6b1607','f74f0b8','3025db8','4751da8','13b3d7d')))
# Check the Mac AON envelopes against every moved footprint, via and plotted stroke.
# The lateral displacement allowance is added on both sides.
def protected(key,radius,layer,path=None):
    k,=[i for i in old if i.startswith(key)]
    assert ra[k]==rb[k] and new[k].GetLayer()==layer and new[k].GetNetname()=='+3V3_AON'
    obj=film.Primitive('reserved','track',path or plotted(new[k]).vertices,radius,False)
    vals=[]
    for o in changed:
        if via(o):
            pos=filmxy(xy(o.GetPosition()))
            vals.append((distance(obj,film.Primitive('hole','drill',[pos],o.GetDrillValue()/2e6,False))-.25,uid(o),'drill'))
            if o.FlashLayer(layer):
                vals.append((distance(obj,flash(layer,o.GetNetname(),xy(o.GetPosition()),'ViaPad'))-.2,uid(o),'via'))
        elif route_layer(o)==layer:
            vals.append((distance(obj,plotted(o))-.2,uid(o),'copper'))
    for o in pads:
        if route_layer(o)==layer:
            vals.append((distance(obj,flash(layer,o.GetNetname() or 'N/C',xy(o.GetPosition()),'SMDPad'))-.2,uid(o),'pad'))
    assert min(vals)[0]>0,(key,min(vals))
    return dict(uuid=k,points=obj.vertices,radius_mm=radius,min_residual_mm=min(vals))
areas['aon_reserves']=[protected('4751da8',.175,I3),protected('4751da8',.180,I3,[(9.85,-21.35),(9.85,-22.25)]),
    protected('84c6573',.15,I3),protected('9f46061',.180,I3),protected('f6771a9',.134,F)]
def seg(label):
    return new[str(uuid5(NAMESPACE_URL,'phoenix/tx1-u7-fronte/'+label))]
def measure(group):
    return round(sum(math.dist(xy(o.GetStart()),xy(o.GetEnd())) for o in group),7)
def run(prefix):
    return [t for i in range(50) if (t:=new.get(str(uuid5(NAMESPACE_URL,'phoenix/tx1-u7-fronte/'+prefix+'/'+str(i))))) is not None]
def known(source,keys):
    result=[]
    for key in keys.split():
        t,=[o for k,o in source.items() if k.startswith(key)]
        result.append(t)
    return result
# Report actual centreline values. No time, impedance or ESD margin is inferred.
pair={}
for label,n in [('p',vp),('n',vn)]:
    path=[*run(label+'-land'),*run(label+'-pair'),*run(label+'-approach'),*run(label+'-esd')]
    assert len(path)==6 and all(o.GetNetname()==n for o in path)
    assert all(xy(t.GetEnd())==xy(u.GetStart()) for t,u in zip(path,path[1:]))
    assert all(o.GetLayer()==F for o in path)
    assert not any(coverage[uid(o)]['raw_um2'] for o in path)
    widths={w:measure([t for t in path if t.GetWidth()==w*1000]) for w in [200,250,300]}
    pair[n]=dict(length_mm=measure(path),width_contribution_mm=widths,trace_ids=[uid(t) for t in path])
    assert abs(pair[n]['length_mm']-lengths[n][1])<.00001
p1,n1=[plotted(seg(k+'-pair/0')) for k in ('p','n')]
pair['central_spacing_mm']=distance(p1,n1)
pair['delta_mm']=abs(pair[vp]['length_mm']-pair[vn]['length_mm'])
pair['min_spacing_mm']=min(distance(plotted(t),plotted(u)) for t in new.values() if t.GetNetname()==vp for u in new.values() if u.GetNetname()==vn)
assert abs(pair['central_spacing_mm']-.25)<.000001 and pair['min_spacing_mm']>=.20-.000001 and pair['delta_mm']<.000001
areas['tx1']=pair
def compare(name,original,after,old_vias,new_vias):
    areas.setdefault('routes',{})[name]=dict(before=measure(original),after=measure(after),
        before_transitions=old_vias,after_transitions=new_vias,after_strokes=[uid(t) for t in after])
compare('A6-to-U9.1',known(old,'3a68563 7d8c096 3516e49 8741a3e 5f5d582 0f37ac4 f8ff26e 1ed26ce f07d4b6 f76cdd5 1ff4e7f'),run('dp'),2,0)
neg_old=known(old,'99e5047 f4e6e80 684bb2f 252612c 1a66891 42a7d85')
compare('A7-to-U9.2',known(old,'8d673f0 d099ed9')+neg_old,known(new,'8d673f0')+run('dm'),3,0)
compare('B7-to-U9.2',known(old,'6f2d52f 68bed52')+neg_old,known(new,'6f2d52f 68bed52 d099ed9')+run('dm'),2,2)
compare('A5-to-U9.4',known(old,'48e05b3 2122ec1 a9b2025 71e5fb2 fb8b01f 7284835 2bc51ed'),
    known(new,'48e05b3 2122ec1')+run('cc1-in')+run('cc1-link')+run('cc1-pad'),0,2)
compare('B5-to-U9.5',known(old,'cd40213 fbd8e1c 1e61ba2 726e3d9 57ae9e7 80ee623 3c4d3d6 39a1bab 25b359f 03b68c5 18a406c bb32242 10279e9 d49a00e b12a893'),
    known(new,'cd40213 fbd8e1c 1e61ba2')+run('cc2-b')+run('cc2-out')[:2]+run('cc2-pad'),2,2)
compare('U9.3-GND',known(old,'cd8627a 3239294 9b5b364 c64fd91'),[seg('g9/0')],1,1)
compare('U9.8-GND',known(old,'3239294 9b5b364 c64fd91'),run('g9'),1,1)
compare('U7.3-GND',known(old,'8b3c324 8c46a67 9bdd7d1 554bd62 69c56c8 19f21f8 4fd52d8 499d0b5'),run('g7')[:2],1,1)
compare('U7.8-GND',known(old,'aae2d7a 2d883ee 9bdd7d1 554bd62 69c56c8 19f21f8 4fd52d8 499d0b5'),[seg('g7/1')],1,1)
compare('protected-rail',known(old,'d7c424f'),run('rail'),0,0)
assert all(areas['routes'][k]['after']<areas['routes'][k]['before'] for k in ('A6-to-U9.1','A7-to-U9.2','U9.3-GND','U9.8-GND','U7.3-GND','U7.8-GND'))
print('TX1',pair['delta_mm'],pair['central_spacing_mm'],pair['min_spacing_mm'])
print('paths',[(k,v['before'],v['after']) for k,v in areas['routes'].items()])

save(q.parent/'margini.json',dict(parent=sha(p),trial=sha(q),edits=changes,components=poses,planes=planes,returns=returns,
    drills=dict(removed=hole_list(drill_a-drill_b),added=hole_list(drill_b-drill_a)),
    projected_groups=areas,lengths_mm=lengths,courtyard_mm=courts,vias=vias,tracks=tracks,contacts=contacts,erosion=erosion))
