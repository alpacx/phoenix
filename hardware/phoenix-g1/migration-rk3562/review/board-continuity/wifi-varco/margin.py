from check_c1643_banco import *
p=ROOT/'rset-locale'/NAME;q=ROOT/'wifi-varco'/NAME
a,b=load(p),load(q)
old={uid(t):t for t in a.GetTracks()};new={uid(t):t for t in b.GetTracks()}
def key(t):
 if isinstance(t,pcb.PCB_VIA):return (xy(t.GetPosition()),tuple(t.FlashLayer(l) for l in (pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu,pcb.B_Cu)))
 return (xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth())
changed={k for k,t in new.items() if k not in old or key(t)!=key(old[k])}
via=[t for k,t in new.items() if k in changed and isinstance(t,pcb.PCB_VIA)]
def ret(br):
 ref={l:reference(br,l) for l in (pcb.In1_Cu,pcb.In4_Cu)}
 vs=[t for t in br.GetTracks() if isinstance(t,pcb.PCB_VIA)]
 gs=[(xy(t.GetPosition()),uid(t)) for t in vs if t.GetNetname()=='GND' and all(t.FlashLayer(l) and sh.Contains(t.GetPosition()) for l,sh in ref.items())]
 return {uid(t):min((math.dist(xy(t.GetPosition()),pt),i) for pt,i in gs) for t in vs if t.GetNetname()!='GND'}
ca,cb=map(ret,(a,b))
planes={}
launches={}
for plane,related in ((pcb.In1_Cu,(pcb.F_Cu,pcb.In2_Cu)),(pcb.In4_Cu,(pcb.B_Cu,pcb.In3_Cu))):
 loss=pcb.SHAPE_POLY_SET(reference(a,plane));loss.BooleanSubtract(reference(b,plane));hits=[]
 for o in [*b.GetTracks(),*b.GetPads()]:
  if isinstance(o,pcb.PCB_VIA):continue
  for l in related:
   if not o.IsOnLayer(l):continue
   sh=shadow(o,l);sh.BooleanIntersection(loss)
   if sh.Area():
    print(o.GetNetname(),l,sh.Area()/1e12,flush=True)
   if sh.Area():hits.append((uid(o),o.GetNetname(),b.GetLayerName(l),sh.Area()/1e12))
 planes[b.GetLayerName(plane)]=dict(loss_mm2=loss.Area()/1e12,hits=sorted(hits))
folder=W/'nordest-film';folder.mkdir(exist_ok=True)
layers=[pcb.F_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.B_Cu]
subprocess.run(['kicad-cli','pcb','export','gerbers','--no-protel-ext','--layers',','.join(b.GetLayerName(l) for l in layers),'-o',str(folder)+'/',str(q)],check=True)
art={l:artwork(folder,b.GetLayerName(l)) for l in layers}
def pad_center(p):
    return tuple(round(sum(v[i] for v in p.vertices)/len(p.vertices),5) for i in (0,1))
u1={tuple(round(x,5) for x in (p.GetPosition().x/1e6,-p.GetPosition().y/1e6)) for p in b.FindFootprintByReference('U1').Pads()}
u2={tuple(round(x,5) for x in (p.GetPosition().x/1e6,-p.GetPosition().y/1e6)) for p in b.FindFootprintByReference('U2').Pads()}
def copper(l,n,s,e,r):
    groups={.0762:[],.100:[],.200:[]}
    for prim in art[l]:
        if prim.net==n:continue
        small=n.startswith('LPDDR4_') or prim.net.startswith('LPDDR4_') or (l==pcb.F_Cu and prim.kind=='SMDPad' and pad_center(prim) in u1)
        groups[.0762 if small else .100 if l==pcb.F_Cu and prim.kind=='SMDPad' and pad_center(prim) in u2 else .200].append(prim)
    vals=[]
    for req,group in groups.items():
        if group:
            gap=film.nearest(group,n,s,e,r)
            vals.append(dict(gap=gap,required_um=req*1000,residual_um=round(gap['gap_um']-req*1000,6)))
    return min(vals,key=lambda row:row['residual_um'])
vs=via
data=[]
for v in vs:
    n=v.GetNetname();site=xy(v.GetPosition());xyfilm=(site[0],-site[1]);r=v.GetDrillValue()/2e6
    drill_gaps={b.GetLayerName(l):film.nearest(art[l],n,site,site,r) for l in layers}
    annulus={b.GetLayerName(l):copper(l,n,site,site,v.GetWidth(l)/2e6) for l in layers if v.FlashLayer(l)}
    lands=[]
    for l in (pcb.B_Cu,pcb.F_Cu):
        for prim in art[l]:
            if prim.kind!='SMDPad':continue
            g=(film.distance(xyfilm,xyfilm,prim)-r)*1000;req=100 if prim.net==n else 250
            lands.append((round(g-req,6),round(g,6),req,prim.net,b.GetLayerName(l)))
    data.append(dict(uuid=uid(v),net=n,site=site,drill_mm=r*2,land_residual_gap_required=min(lands),hole_to_foreign=drill_gaps,annulus=annulus,nearest_common_ground=cb.get(uid(v))))
via_pts=[(xy(t.GetPosition()),t.GetNetname()) for t in b.GetTracks() if isinstance(t,pcb.PCB_VIA)]
rows=[]
for k in sorted(changed):
 t=new[k]
 if isinstance(t,pcb.PCB_VIA):continue
 l=t.GetLayer();rp=pcb.In1_Cu if l in (pcb.F_Cu,pcb.In2_Cu) else pcb.In4_Cu
 sh=shadow(t,l);sh.BooleanSubtract(reference(b,rp))
 gap=copper(l,t.GetNetname(),xy(t.GetStart()),xy(t.GetEnd()),t.GetWidth()/2e6)
 rows.append(dict(uuid=k,net=t.GetNetname(),layer=b.GetLayerName(l),width_mm=t.GetWidth()/1e6,length_mm=t.GetLength()/1e6,outside_ref_mm2=sh.Area()/1e12,gap=gap))
drills=export_drills(q);via_pts=[(xy(t.GetPosition()),t.GetNetname()) for t in new.values() if isinstance(t,pcb.PCB_VIA)]
pth_nets = {(round(pad.GetPosition().x / 1e6,5), round(-pad.GetPosition().y / 1e6,5)):pad.GetNetname()
            for pad in b.GetPads() if pad.GetAttribute()==pcb.PAD_ATTRIB_PTH}
for vpos,vnet in via_pts:pth_nets[(round(vpos[0],5),round(-vpos[1],5))]=vnet
for row in rows:
 t=new[row['uuid']];l=t.GetLayer();rp=pcb.In1_Cu if l in (pcb.F_Cu,pcb.In2_Cu) else pcb.In4_Cu
 ref=pcb.SHAPE_POLY_SET(reference(b,rp));ref.Unfracture()
 extended=pcb.SHAPE_POLY_SET(ref)
 for vpos,n in via_pts:
  if n!=t.GetNetname():continue
  for i in range(ref.HoleCount(0)):
   ring=ref.CHole(0,i)
   if ring.PointInside(vec(vpos)):
    hole=pcb.SHAPE_POLY_SET();hole.AddOutline(ring);extended.BooleanAdd(hole)
 sh=shadow(t,l);sh.BooleanSubtract(extended)
 row['unreferenced_outside_own_antipads_um2']=sh.Area()/1e6
 s,e=xy(t.GetStart()),xy(t.GetEnd());ps,pe=(s[0],-s[1]),(e[0],-e[1])
 gaps=[]
 for start,end,rad,kind in drills:
  if start==end and kind=='PTH' and pth_nets.get(start)==t.GetNetname():continue
  gap=(film.segment_distance(ps,pe,start,end)-rad-t.GetWidth()/2e6)*1000
  gaps.append((round(gap-250,6),start,end))
 row['nearest_foreign_drill_residual_um']=min(gaps)

save(q.parent/'margini.json',dict(parent=sha(p),trial=sha(q),previous_vias=len(ca),returns_worse={k:[ca[k],cb[k]] for k in ca.keys() & cb.keys() if cb[k][0]>ca[k][0]+1e-8},planes=planes,launches=launches,vias=data,tracks=rows))
v=read(q.parent/'margini.json')

assert not v['returns_worse']
lands={}
for ref in ('FB2001',):
 for pad in b.FindFootprintByReference(ref).Pads():
  x,y=xy(pad.GetPosition())
  dx,dy=xy(pad.GetSize())
  if abs(pad.GetOrientationDegrees())%180==90:dx,dy=dy,dx
  gaps=[]
  for t in new.values():
   if not isinstance(t,pcb.PCB_VIA):continue
   u,z=xy(t.GetPosition())
   gap=math.hypot(max(abs(u-x)-dx/2,0),max(abs(z-y)-dy/2,0))*1000-t.GetDrillValue()/2000
   gaps.append((round(gap-(100 if t.GetNetname()==pad.GetNetname() else 250),5),uid(t)))
  lands[ref+'.'+pad.GetNumber()]=min(gaps)
v['pad_drill_box_residual_um']=lands
save(q.parent/'margini.json',v)
def projection(board):
 d={}
 for rp,layers in [(pcb.In4_Cu,(pcb.In3_Cu,pcb.B_Cu)),(pcb.In1_Cu,(pcb.In2_Cu,pcb.F_Cu))]:
  ref=reference(board,rp)
  for n in ('WIFI_D1','+5V_MAIN','EXP_SPI_MOSI'):
   shape=pcb.SHAPE_POLY_SET()
   for t in board.GetTracks():
    if t.GetNetname()==n and not isinstance(t,pcb.PCB_VIA) and t.GetLayer() in layers:
     shape.BooleanAdd(shadow(t,t.GetLayer()))
   shape.BooleanSubtract(ref)
   raw=shape.Area()/1e12
   for t in board.GetTracks():
    if isinstance(t,pcb.PCB_VIA) and t.GetNetname()==n:
     disk=pcb.SHAPE_POLY_SET()
     t.TransformShapeToPolygon(disk,pcb.F_Cu,205000,25,pcb.ERROR_OUTSIDE)
     shape.BooleanSubtract(disk)
   d[n+' '+board.GetLayerName(rp)]=[raw,shape.Area()/1e12]
 return d
v['projection_mm2_raw_and_beyond_205um_from_via']=[projection(a),projection(b)]
save(q.parent/'margini.json',v)
assert min(x[0] for x in lands.values())>0
assert all(x['gap']['residual_um']>=0 and x['nearest_foreign_drill_residual_um'][0]>0 for x in rows)
assert all(x['land_residual_gap_required'][0]>0 and min(g['gap_um'] for g in x['hole_to_foreign'].values())>250 and min(g['residual_um'] for g in x['annulus'].values())>0 for x in data)
prior,now=v['projection_mm2_raw_and_beyond_205um_from_via']
for layer in ('In1.Cu','In4.Cu'):
 assert now['WIFI_D1 '+layer][1]==0
 assert now['EXP_SPI_MOSI '+layer][1]<=prior['EXP_SPI_MOSI '+layer][1]
