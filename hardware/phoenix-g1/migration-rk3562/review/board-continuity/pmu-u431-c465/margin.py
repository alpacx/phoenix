"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
p=ROOT/'sd-c469-uscita'/NAME
q=ROOT/'pmu-u431-c465'/NAME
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
fillet,=[o for o in b.GetDrawings() if o.GetLayer()==F and o.GetNetname()=='+3V3_PMU']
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
    for o in changed+pads+[fillet]:
        if via(o) or route_layer(o) not in sides:continue
        cv=measure_ref(o,route_layer(o),after)
        if cv["outside_local_antipads_um2"]:print("cut",uid(o)[:8],o.GetNetname(),cv)
        coverage[uid(o)]=cv
    planes[name(plane)]=dict(loss_mm2=loss.Area()/1e12,gain_mm2=gain.Area()/1e12,hits=hits)
print("coverage",max(v["outside_local_antipads_um2"] for v in coverage.values()))
# Measure plotted strokes, flashes and planar regions on the routing layers.
folder=W/'pmu-u431-c465-film'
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
    group=[v for (u,w,x,y),v in index[l] if v.net!=prim.net and x>x0-2 and y>y0-2 and u<x1+2 and w<y1+2]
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
    assert d<2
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
    holes={name(l):gap(l,prim,250) for l in layers if l not in (I1,I4) or n!="GND"}
    rings={name(l):gap(l,flash(l,n,site,'ViaPad')) for l in layers if (l not in (I1,I4) or n!="GND") and t.FlashLayer(l)}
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
contacts={uid(o):dict(read_part(o,flash(route_layer(o),o.GetNetname(),xy(o.GetPosition()),'SMDPad'),True),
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
fillet_prim,=[v for v in art[F] if v.kind=='region' and v.net=='+3V3_PMU']
fillet_gap=gap(F,fillet_prim)
fillet_drill=nearest_hole(fillet_prim)
assert fillet_gap['residual_um']>=0 and fillet_drill[0]>=0
areas['fillet']=dict(uuid=uid(fillet),copper=fillet_gap,hole_residual_gap_required=fillet_drill,coverage=coverage[uid(fillet)])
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
    if tag=='pmu-with-fillet':
        objects.append(fillet)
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
L=(61.252,13.172)
P0=(61.910,13.350)
R=(62.525,13.127)
A=(60.597,13.315)
D0=(59.953,13.195)
X=(59.844,16.513)
pmu='+3V3_PMU'
sysrail='+3V3_SYS'
ddr='+1V1_LPDDR4'
audio='VCCIO_ACODEC'
test_path('pmu-contact',pmu,F,'*','U4.31',['U4.31',P0],45)
test_path('pmu-with-fillet',pmu,F,'*','U4.31',['U4.31',P0],70)
test_path('pmu-cap',pmu,B,'*','C465.1',[P0,'C465.1'],120)
test_path('pmu-trunk',pmu,I3,'*','',[P0,X],195)
test_path('pmu-east',pmu,B,'*','',[X,(65.5,17.2)],145)
test_path('pmu-test',pmu,F,'*','',[(5.4,37.2),(6.02,37.2)],120)
test_path('ldo-ground','GND',B,'*','C465.2 C482.2 C463.2',['C465.2','C482.2','C463.2',(61,10)],195)
test_path('wifi-ground','GND',B,'*','',[(59.4,15.4),(59.4,17.2),(58.50,15.70)],145)
test_path('vin-cap',sysrail,B,'*','C482.1',[L,'C482.1'],145)
test_path('vin-pin-30',sysrail,F,'*','U4.30',['U4.30',L],62)
test_path('vin-pin-33',sysrail,F,'* 31e6fea8','U4.33',['U4.33',R],72)
test_path('vin-pin-24',sysrail,F,'* 15d30107','U4.24',['U4.24',(59.33,13.61)],62)
test_path('sys-west',sysrail,I4,'* 7514e20a','',[(58.1,14.1),L],220)
test_path('sys-middle',sysrail,I2,'*','',[L,R],295)
test_path('sys-east',sysrail,I4,'* 2d7bd30f','',[R,(63.4,8.1)],220)
test_path('io-main','+3V3_IO',I2,'* 8f99cfc3 12c1fd22','',[(62,11.05),(63.466,13.35),(61.55,14.6)],420)
test_path('io-arm','+3V3_IO',I2,'*','',[(63.466,13.35),(67.9,19.2)],120)
test_path('audio-front',audio,F,'*','U4.28',['U4.28',A],45)
test_path('audio-cap',audio,B,'*','C463.1',[A,'C463.1'],145)
test_path('ddr-front',ddr,F,'* 7d1df5c1 4ea53d26','U4.26',['U4.26',D0],45)
test_path('ddr-trunk',ddr,I2,'* 33b87d3a','',[D0,(59.4,12.59)],145)
assert all(gb[k]==ga[k] for k in ga) and len(ga)==303 and len(gb)==304
assert refs=={'C465','C482'}
assert all(v[0]>.16 for v in courts.values())
assert len(vias)==8 and all(v['radial_annulus_um']>=125 for v in vias.values())
assert all(not x['outside_local_antipads_um2'] for x in coverage.values())
assert all(not row['current']['outside_local_antipads_um2'] for pl in planes.values() for row in pl['hits'].values())
assert all(row['net'] in (sysrail,pmu,ddr) for pl in planes.values() for row in pl['hits'].values())
assert len(worse)==1 and next(iter(worse)).startswith('51fcd7f')
assert max(v[1][0]-v[0][0] for v in worse.values())<.147
assert all(c['hole_residual_gap_required'][1]>=125 for c in contacts.values())
assert all(x['copper']['residual_um']>0 for x in tracks.values())
# Count the nine plated ground pins of the thermal pad as well as dedicated vias.
def ep_ground(br):
    pads=[p for p in br.FindFootprintByReference('U4').Pads() if p.GetNumber()=='69']
    grounded={uid(t) for t in br.GetConnectivity().GetConnectedItems(br.FindFootprintByReference('C435').FindPadByNumber('2'))}
    assert len(pads)==10 and all(uid(p) in grounded for p in pads)
    plated={uid(p):xy(p.GetPosition()) for p in pads if p.GetAttribute()==pcb.PAD_ATTRIB_PTH and p.GetDrillSize().x==300000 and all(p.IsOnLayer(l) and reference(br,l).Contains(p.GetPosition()) for l in [I1,I4])}
    assert len(plated)==9
    return plated
ep=ep_ground(a)
assert ep==ep_ground(b)
def nearest_return(o,sites):
    return min((math.dist(xy(o.GetPosition()),pt),i) for i,pt in sites.items())
effective={}
for i in vias:
    if new[i].GetNetname()=='GND':continue
    aft=nearest_return(new[i],gb|ep)
    bef=nearest_return(old[i],ga|ep) if i in old else None
    assert (bef and (aft[0]<=bef[0] or i.startswith('51fcd7f'))) or (not bef and aft[0]<2.40)
    effective[i]=dict(before=bef,after=aft)
returns.update(plated_ep_sites=ep,including_ep=effective)
# All changed items are local to the source, the test point or the IO elbow.
from check_board import records
ra,rb=records(p.read_text()),records(q.read_text())
assert {i for i in ra.keys()|rb.keys() if ra.get(i)!=rb.get(i)}==changes.keys()|poses.keys()
assert nets=={pmu,sysrail,audio,ddr,'GND','+3V3_IO'}
for i,c in changes.items():
    for item in c.values():
        if not item:continue
        for pt in ('start','end','at'):
            if pt in item:
                x,y=item[pt]
                assert (58.45<=x<=65.5 and 10<=y<=17.2) or (i.startswith('92496bd') and (x,y)==(67.9,19.2)) or (item['net']==pmu and 5.3<=x<=6.3 and 36.4<=y<=37.25),(i,x,y)
assert all(ra[x]==rb[x] for x in ra if x.startswith(('0fc2156','b6b1607','f74f0b8','3025db8','4751da8','13b3d7d')))
# Compare the real coverage against a larger hypothetical guard: 1.4 mm
# along the full 5 V diagonal, including both ends outside the Mac reservation.
bus,=[t for k,t in new.items() if k.startswith('0fc2156')]
assert bus.GetLayer()==I3 and bus.GetNetname()=='+5V_MAIN' and bus.GetWidth()==1000000
wide=film.Primitive('reserved','track',plotted(bus).vertices,.7,False)
reserve=[]
for o in changed:
    if via(o):
        pos=filmxy(xy(o.GetPosition()))
        reserve.append((distance(wide,film.Primitive('hole','drill',[pos],o.GetDrillValue()/2e6,False))-.25,uid(o),'drill'))
        if o.FlashLayer(I3):
            reserve.append((distance(wide,flash(I3,o.GetNetname(),xy(o.GetPosition()),'ViaPad'))-.2,uid(o),'via'))
    elif route_layer(o)==I3:
        reserve.append((distance(wide,plotted(o))-.2,uid(o),'copper'))
assert min(reserve)[0]>0
areas['reserved_5V_residual_mm']=sorted(reserve)
# The measured path from one plated SYS tap to the other uses the full width.
for pt,expected in [(L,{F,I2,I4,B}),(R,{F,I2,I4}),(P0,{F,I3,B}),(X,{I3,B}),(A,{F,B}),(D0,{F,I2})]:
    t,=[v for v in barrels if xy(v.GetPosition())==pt]
    assert set(l for l in layers if t.FlashLayer(l))==expected
    assert (t.GetWidth(F),t.GetDrillValue())==(450000,200000)
def lengths_by_layer(which,net,layer):
    seg=[row[which] for row in changes.values() if row[which] and row[which]['net']==net and row[which].get('layer')==name(layer)]
    if not seg:return
    return dict(planar_length_mm=round(sum(math.dist(r['start'],r['end']) for r in seg),6),
        length_over_width=round(sum(math.dist(r['start'],r['end'])/r['width'] for r in seg),6),
        minimum_width_mm=min(r['width'] for r in seg))
areas['power_geometry']={n:{name(l):{k:lengths_by_layer(k,n,l) for k in ('before','after')} for l in [F,I2,I3,I4,B]} for n in nets}
print('thermal pad and nearest distances',effective)
print('5 V margin',min(reserve))

save(q.parent/'margini.json',dict(parent=sha(p),trial=sha(q),edits=changes,components=poses,planes=planes,returns=returns,
    drills=dict(removed=hole_list(drill_a-drill_b),added=hole_list(drill_b-drill_a)),
    projected_groups=areas,lengths_mm=lengths,courtyard_mm=courts,vias=vias,tracks=tracks,contacts=contacts,erosion=erosion))
