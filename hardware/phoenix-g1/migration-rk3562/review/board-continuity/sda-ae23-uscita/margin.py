"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
p=ROOT/'scl-u10-r414'/NAME
q=ROOT/'sda-ae23-uscita'/NAME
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
folder=W/'sda-ae23-uscita-film'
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
assert all(row['copper']['residual_um']>=0 and row['hole_residual_gap_required'][0]>=0 for row in [*tracks.values(),*contacts.values()])
for row in vias.values():
    assert min(row['land_residual_gap_required'][0],row['drill_residual_gap_required'][0])>=0
    assert min(x['residual_um'] for x in [*row['rings'].values(),*row['hole_to_copper'].values()])>=0
assert ga.keys()==gb.keys()
print("hits",[(v['net'],v['loss_um2'],v['current']['outside_local_antipads_um2']) for pl in planes.values() for v in pl['hits'].values()])
print("worse",[(new[i].GetNetname(),ca[i][0],cb[i][0]) for i in worse])
# Candidate checks
sda='I2C0_SDA'
g='GND'
phy='+3V3_PHY'
ep=(47.75,25.075)
tx=(53.36,24.256)
md=(50.79,24.12)
mv=(55.268,28.82)
r0=(57.605,23.773)
v=(54.472,28.728)
lpo=(56.843,23.007)
test_path('sda-ae23',sda,F,'*','U1.AE23',['U1.AE23',ep],95)
test_path('sda-in2',sda,I2,'*','',[ep,tx],95)
test_path('sda-est',sda,F,'*','',[tx,r0],95)
test_path('exp-sda','EXP_I2C_SDA',F,'*','U1.AE15',['U1.AE15',(41.56,28.72)],35)
test_path('exp-scl','EXP_I2C_SCL',F,'*','U1.AF16',['U1.AF16',(44.21,27.02)],35)
test_path('exp-spi','EXP_SPI_CLK',F,'*','U1.AE16',['U1.AE16',(43.138,27.18)],35)
test_path('tx-in2','PHY_TXD1',I2,'*','',[(47.96,25.616),md],95)
test_path('tx-est','PHY_TXD1',F,'*','',[md,(57.47,24.531)],95)
test_path('mdc-in2','ETH_MDC',I2,'*','',[(48.17,26.04),mv],95)
test_path('mdc-est','ETH_MDC',F,'*','',[mv,(55.605,27.28)],95)
test_path('phy-in2',phy,I2,'*','',[(54.629,27.315),v],95)
test_path('phy-b',phy,B,'*','',[v,(54.665001,30.625)],95)
test_path('c2004','+3V3_IO',B,'*','C2004.1',[(54.1,27.85),'C2004.1',(53.85,28.6)],95)
test_path('c2004-gnd',g,B,'*','C2004.2',['C2004.2',(52.55,28.8)],140)
test_path('cpu','VDD_CPU',I2,'*','',[(56.286,23.722),(58.363,22.561)],95)
test_path('sense','CPU_FB_SENSE',F,'*','U10.A4',['U10.A4',(58.382,23.534)],95)
test_path('wifi','WIFI_CLK',I3,'*','',[(55.68,23.357),(59.625,23.246)],95)
test_path('source','WIFI_LPO_SRC',F,'*','R2003.1',[(56.1,23.1),'R2003.1'],95)
test_path('lpo-f','WIFI_LPO',F,'*','R2003.2',['R2003.2',lpo],95)
test_path('lpo-b','WIFI_LPO',B,'*','',[(56.504,23.5),lpo],95)
test_path('ag15',g,F,'*','U1.AG15',['U1.AG15',(43.678,27.205)],40)
test_path('ae14',g,F,'*','U1.AE14',['U1.AE14',(42.5,25.5),(43.,25.)],55)
test_path('tx-phy','PHY_TXD1',I3,'*','',[(57.47,24.531),(57.46,25.33)],95)
for net,tag,islands2004 in [('+3V3_IO','c2004-feed',['C2004.1']),('GND','c2004-return',['C2004.2'])]:
    group=[k[:8] for k in changes for t in [(new if k in new else old)[k]]
           if not via(t) and t.GetLayer()==B and t.GetNetname()==net]
    areas[tag]=cut_group(B,group,net,islands2004)
    print(tag,areas[tag])
assert ga==gb and len(ga)==303
assert len(worse)==1 and all(i.startswith('ab7ad60') and cb[i][0]<2.186 for i in worse)
assert len(vias)==7 and len(drill_a-drill_b)==3 and len(drill_b-drill_a)==4
assert all(xy(t.GetPosition()) in ((47.75,25.075),(53.36,24.256),(50.79,24.12),(55.268,28.82),lpo,v,(57.47,24.531))
           and t.GetWidth(F)==450000 and t.GetDrillValue()==200000 for t in changed if via(t))
assert all(cb[i][0] < (2.186 if new[i].GetNetname()=='WIFI_LPO' else 1.637) for i in vias)
assert refs=={'C2004','R2003'}
escape={'EXP_I2C_SDA','EXP_I2C_SCL','EXP_SPI_CLK'}
assert nets==escape | {g,sda,phy,'ETH_MDC','PHY_TXD1','+3V3_IO','WIFI_LPO','WIFI_LPO_SRC','VDD_CPU','CPU_FB_SENSE','WIFI_CLK'}
assert all(t.GetLayer() in (F,B,I2,I3) and t.GetWidth()>=(76200 if t.GetNetname() in escape else 200000)
           for t in changed if not via(t))
assert all(t.GetWidth()==200000 for t in changed if not via(t) and t.GetNetname() in (phy,'VDD_CPU','ETH_MDC','PHY_TXD1',sda))
assert all(k not in changes for k,t in old.items() if not via(t) and t.GetNetname() in (phy,'VDD_CPU') and t.GetWidth()>200000)
assert lengths[sda][1]-lengths[sda][0] < 11.87
assert lengths['ETH_MDC'][1]-lengths['ETH_MDC'][0] < 2.30
assert all(lengths[n][1]<lengths[n][0] for n in ('VDD_CPU','CPU_FB_SENSE','WIFI_CLK','PHY_TXD1',phy,*escape))
assert all(not row['current']['outside_local_antipads_um2'] for pl in planes.values() for row in pl['hits'].values())
for i,row in coverage.items():
    if row['outside_local_antipads_um2']:
        record=tracks.get(i,contacts.get(i))
        assert record['layer']=='B.Cu' and record['net'] in ('GND','+3V3_IO')
for area in areas.values():
    assert area['after']['without_ground_um2']<area['before']['without_ground_um2']
test_path('c2004-input','+3V3_IO',B,'*','C2004.1',[(54.1,27.85),'C2004.1'],163)
test_path('ae13-ae14',g,F,'*','U1.AE13 U1.AE14',['U1.AE13','U1.AE14',(43.,25.)],110)

save(q.parent/'margini.json',dict(parent=sha(p),trial=sha(q),edits=changes,components=poses,planes=planes,returns=returns,
    drills=dict(removed=hole_list(drill_a-drill_b),added=hole_list(drill_b-drill_a)),
    projected_groups=areas,lengths_mm=lengths,courtyard_mm=courts,vias=vias,tracks=tracks,contacts=contacts,erosion=erosion))
