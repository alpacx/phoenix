"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
p=ROOT/'sdio-d0-u26'/NAME
q=ROOT/'sdio-d3-t26'/NAME
a,b=load(p),load(q)
F,B,I1,I2,I3,I4=pcb.F_Cu,pcb.B_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu
layers=[F,I2,I3,B]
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
assert refs==set(['R516', 'C1612', 'C2005', 'R2014', 'C1001', 'C1628', 'C1639', 'C515', 'FB2001', 'C2006']),refs
assert nets==set(['+3V3_IO', 'WIFI_CMD', 'WIFI_D3', 'WIFI_VBAT', '+3V58_WIFI', '+3V3_PHY', 'VDD_LOGIC', 'WIFI_HOST_WAKE', 'GND', 'WIFI_D1', 'PHY_RESET_N', 'WIFI_D0', 'I2C0_SDA', '+5V_MAIN']),nets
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
assert ga.keys()<=gb.keys() and len(gb)==len(ga)+0
assert sorted(i[:8] for i in ca if i not in cb)==[]
worse={i:[ca[i],cb[i]] for i in ca if i in cb and cb[i][0]>ca[i][0]+1e-8}
assert not worse,worse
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
    if nominal and o.GetNetname()=='WIFI_VBAT':
        # Exact common aperture of the two supply barrels, isolated from other nets.
        flat=pcb.SHAPE_POLY_SET(plane)
        flat.Unfracture()
        h,=[flat.CHole(0,i) for i in range(flat.HoleCount(0)) if flat.CHole(0,i).PointInside(vec((54.236,19.876)))]
        vs=[t for t in barrels if h.PointInside(t.GetPosition())]
        assert {uid(t)[:8] for t in vs}=={'d95dbb58','84a79118'}
        assert all(t.GetNetname()==o.GetNetname() and uid(t) in changes for t in vs)
        assert h.BBox().GetWidth()<=1410000 and h.BBox().GetHeight()<=860000
        mask=pcb.SHAPE_POLY_SET()
        mask.AddOutline(h)
        sh=shadow(o,l)
        sh.BooleanSubtract(plane)
        mask.Inflate(2,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,1)
        sh.BooleanSubtract(mask)
    if nominal and o.GetNetname()=='+3V3_PHY':
        # Exact common aperture of the two supply barrels, isolated from other nets.
        flat=pcb.SHAPE_POLY_SET(plane)
        flat.Unfracture()
        h,=[flat.CHole(0,i) for i in range(flat.HoleCount(0)) if flat.CHole(0,i).PointInside(vec((62.685,24.712)))]
        vs=[t for t in barrels if h.PointInside(t.GetPosition())]
        assert {uid(t)[:8] for t in vs}=={'296002c9','cf5ff126'}
        assert all(t.GetNetname()==o.GetNetname() and uid(t) in changes for t in vs)
        assert h.BBox().GetWidth()<=1410000 and h.BBox().GetHeight()<=860000
        mask=pcb.SHAPE_POLY_SET()
        mask.AddOutline(h)
        sh=shadow(o,l)
        sh.BooleanSubtract(plane)
        mask.Inflate(2,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,1)
        sh.BooleanSubtract(mask)
    return dict(raw_um2=outside,outside_single_24gons_um2=nominal,outside_local_antipads_um2=sh.Area()/1e6)
def cut_group(side,keys,net,pads):
    def measure(br,src):
        sh=pcb.SHAPE_POLY_SET()
        for k,t in src.items():
            if k[:8] in keys:
                assert t.GetLayer()==side and t.GetNetname()==net
                sh.BooleanAdd(shadow(t,side))
        for key in pads:
            ref,num=key.split('.')
            pad=br.FindFootprintByReference(ref).FindPadByNumber(num)
            assert pad.IsOnLayer(side) and pad.GetNetname()==net
            sh.BooleanAdd(shadow(pad,side))
        projected=sh.Area()/1e6
        sh.BooleanSubtract(reference(br,ref_layer[side]))
        return dict(total_um2=projected,without_ground_um2=sh.Area()/1e6)
    return dict(before=measure(a,old),after=measure(b,new))
def group_ids(layer,net,cond):
    return [k[:8] for k,t in new.items() if k in changes and not via(t) and t.GetNetname()==net and t.GetLayer()==layer and cond(t)]
logic='7650439d 17768c61 0850d907 428d9261 5d653a72 7132ee45 35d30820'.split()+group_ids(B,'GND',lambda t:53.94<xy(t.GetStart())[0]<55 and xy(t.GetStart())[1]<22.3 and xy(t.GetStart())[1]>21.7)
ioeast='82960a53 d716f9e8 923befb5 617e1952 590221c6 e796c392 1a871592 a89cdff5'.split()
fiveF='480aad89 c2a77ab6 9eac0610'.split()
five3='66528084 a7652e68 b327a33c c45d639f e0103ffa f255ed96 f6fb0512 fb8f06a0'.split()+group_ids(I3,'+5V_MAIN',lambda t:True)
logic_feed=['339692ae']+group_ids(B,'VDD_LOGIC',lambda t:True)
areas=dict(logic_ground=cut_group(B,logic,'GND',['C1612.2']),logic_supply=cut_group(B,logic_feed,'VDD_LOGIC',['C1612.1']),
           east_io=cut_group(B,ioeast,'+3V3_IO',['C2005.1']),five_front=cut_group(F,fiveF,'+5V_MAIN',['C1001.1']),
           five_internal=cut_group(I3,five3,'+5V_MAIN',[]))
exceptions=set(logic_feed+logic+ioeast+fiveF+five3+'339692ae 4c270112 69beef06 595d7f01 d7ace3a1'.split())
for tag,value in areas.items():print(tag,value,flush=True)

assert all(v['after']['without_ground_um2']<v['before']['without_ground_um2'] for v in areas.values())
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
            hits[uid(o)]=dict(net=o.GetNetname(),layer=name(side),loss_um2=sh.Area()/1e6)
            if uid(o)[:8] in ('0b213f04','20826cea','76bae510','e399ed6c','906376ff'):
                # Remote rounding at the same object's own antipad inside In1.
                assert o.GetNetname() in ('VBUS_PROTECTED','VCCA_1V8') and plane==I1 and uid(o) not in changes
                assert sh.Area()<40000
                v1,v2=[measure_ref(o,side,shape) for shape in (before,after)]
                assert v1['outside_single_24gons_um2']==v2['outside_single_24gons_um2']==0
                assert abs(v1['raw_um2']-v2['raw_um2'])<.05
                hits[uid(o)]['prior']=v1
                hits[uid(o)]['current']=v2
                continue
            assert o.GetNetname() in ['WIFI_D0', 'WIFI_D1', '+3V3_IO', '+3V3_PHY', 'WIFI_HOST_WAKE', 'WIFI_D3', 'WIFI_CMD', 'I2C0_SDA', 'WIFI_VBAT'],hits
            assert measure_ref(o,side,after)['outside_local_antipads_um2']==0
    for o in changed+pads:
        if via(o) or route_layer(o) not in sides:continue
        cv=measure_ref(o,route_layer(o),after)
        coverage[uid(o)]=cv
        if uid(o)[:8] in exceptions:
            continue
        assert cv['outside_local_antipads_um2']==0,(uid(o),cv)
    planes[name(plane)]=dict(loss_mm2=loss.Area()/1e12,gain_mm2=gain.Area()/1e12,hits=hits)
print("coverage",max(v["outside_local_antipads_um2"] for v in coverage.values()))
# Measure plotted strokes, flashes and planar regions on the routing layers.
folder=W/'sdio-d3-t26-film'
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
    holes={name(l):gap(l,prim,250) for l in layers}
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
                hole_residual_gap_required=nearest_hole(prim,land),coverage=coverage[uid(o)])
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
    assert min(v['drill_residual_gap_required'][0],v['land_residual_gap_required'][0])>0
    assert all(x['residual_um']>0 for x in [*v['rings'].values(),*v['hole_to_copper'].values()])
for i,t in {**tracks,**contacts}.items():
    assert min(t['copper']['residual_um'],t['hole_residual_gap_required'][0])>0,(i,t)

assert all(new[i].GetWidth()>=200000 for i in tracks)
assert all(c[0]>0 for c in courts.values())
assert len(drill_b-drill_a)==20 and len(drill_a-drill_b)==18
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
d0=(50.891,22.515)
d1=(50.872,23.434)
wake=(50.132,23.112)
g0=(50.79,24.28)
d3=(54.108,21.358)
cmd=(53.44,22.497)
g1=(54.055,22.069)
vb0=(54.236,19.876)
vb1=(54.814,19.876)
g2=(57.785,20.365)
sda=(58.493,20.502)
end3=(62.016,23.91)

p1=(62.685,24.712)
p2=(63.242,24.72)
test_path('D3_F','WIFI_D3',F,'*','U1.T26',['U1.T26',d3],99)
test_path('D3_I3','WIFI_D3',I3,'*','',[d3,end3],99)
test_path('D3_B','WIFI_D3',B,'*','U25.15',[end3,'U25.15'],99)
test_path('D0_F','WIFI_D0',F,'*','U1.U26',['U1.U26',d0],99)
test_path('D0_I2','WIFI_D0',I2,'* 8c87b9e0 c800392b','',[d0,(53.345,23.431)],99)
test_path('D1_B','WIFI_D1',B,'* f02b5a9f a92ceb5a','R2011.1',['R2011.1',d1],99)
test_path('D1_I2','WIFI_D1',I2,'*','',[d1,(51.962,22.802)],99)
test_path('CMD_F','WIFI_CMD',F,'*','U1.T27',['U1.T27',cmd],99)
test_path('CMD_B','WIFI_CMD',B,'*','R2014.1',[cmd,'R2014.1'],99)
test_path('CMD_I3','WIFI_CMD',I3,'* 2e9cde16 b155fa3a 590ca1e5 4641a6e1','',[cmd,(61.54,24.378)],99)
test_path('WAKE_F','WIFI_HOST_WAKE',F,'* 1b4ab4c8 f12dbd1c','',[(49.475,22.325),wake],99)
test_path('WAKE_I2','WIFI_HOST_WAKE',I2,'*','',[wake,(48.81,23.74)],99)
test_path('SDA_I3','I2C0_SDA',I3,'*','',[sda,(65.375,21.125)],99)
test_path('SDA_B','I2C0_SDA',B,'*','',[sda,(58.3,23.15)],99)
test_path('filter','+3V58_WIFI',F,'*','FB2001.1',[(51.0,20.25),'FB2001.1'],249)
test_path('filter_I3','+3V58_WIFI',I3,'*','',[(49.356,22.65),(49.7,24.2)],499)
test_path('battery_I3','WIFI_VBAT',I3,'*','',[vb0,vb1,(64.744,23.3)],499)
test_path('battery_F','WIFI_VBAT',F,'*','FB2001.2 C2001.1',['FB2001.2',vb0,vb1,'C2001.1'],399)
test_path('5V_I3','+5V_MAIN',I3,'*','',[(53.35,19.05),(61.1,18.2)],499)
test_path('5V_F','+5V_MAIN',F,'* 97e1a6d2','C1001.1 C1002.1',['C1001.1',(64.5,20.5),'C1002.1'],199)
test_path('return_F','GND',F,'*','C515.2 R524.2',['C515.2',(64.556,24.732),'R524.2'],99)
test_path('C515_G','GND',F,'* 2fe72c53 0f0c904d','C515.2 C1001.2',['C515.2','C1001.2'],249)
test_path('PHY_F','+3V3_PHY',F,'*','C515.1',['C515.1',(62.334,24.797)],449)
test_path('PHY_run','+3V3_PHY',F,'*','',[(62.334,24.797),(62.881,24.34)],524)
test_path('PHY_pair','+3V3_PHY',F,'*','',[p1,p2,(62.334,24.797)],299)
test_path('PHY_I2','+3V3_PHY',I2,'*','',[(64.32,23.714),p2,p1,(62.32,25.79)],524)
test_path('reset','PHY_RESET_N',F,'* df531b60','R516.1',['R516.1',(67.14,24.862)],99)
test_path('pull_return','GND',F,'*','R516.2',['R516.2',(66.035,23.64)],99)
test_path('logic','VDD_LOGIC',B,'*','C1612.1',['C1612.1',(53.32,19.34)],174)
test_path('logic_return','GND',B,'* ef94f7d2','C1612.2 U25.26',['C1612.2',g1,'U25.26'],149)
test_path('control','+3V3_IO',B,'*','R2014.2',['R2014.2',(54.794,22.425)],124)
test_path('io_source','+3V3_IO',B,'*','C1639.1 C1628.1',['C1639.1','C1628.1',(48.065001,25.87),(49.7,26.35)],249)
test_path('C1639_G','GND',B,'*','C1639.2',['C1639.2',(48.53,23.55)],249)
test_path('C1628_G','GND',B,'*','C1628.2',['C1628.2',(48.046,23.724)],249)
test_path('C2005','+3V3_IO',B,'*','C2005.1',['C2005.1',(51.98,25.75)],249)
test_path('C2005_feed','+3V3_IO',B,'*','C2005.1',['C2005.1',(52.2,25.95)],199)
test_path('C2005_G','GND',B,'*','C2005.2',['C2005.2',(50.727,25.702),(50.25,25.8)],149)
test_path('C2006','+3V3_IO',B,'* de8021f2','C2006.1',['C2006.1',(52.3,25.5)],199)
test_path('C2006_G','GND',B,'*','C2006.2',['C2006.2',(53.471,24.843)],149)
test_path('osc','GND',F,'*','',[(49.5,23.5),g0],149)
test_path('C2001_G','GND',F,'*','C2001.2',['C2001.2',g2],199)
save(q.parent/'margini.json',dict(parent=sha(p),trial=sha(q),edits=changes,components=poses,planes=planes,returns=returns,
    drills=dict(removed=hole_list(drill_a-drill_b),added=hole_list(drill_b-drill_a)),
    projected_groups=areas,lengths_mm=lengths,courtyard_mm=courts,vias=vias,tracks=tracks,contacts=contacts,erosion=erosion))
