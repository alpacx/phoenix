"""Independent dimensional guard on Gerber/Excellon results and physical path witnesses."""
from check_c1643_banco import *
import re
r=read(W/'route.json')
s=ROOT/r['stage']
m=read(s/'margini.json')
assert sha(s/NAME)==m['sha256']
b=load(s/NAME)
new={uid(t):t for t in b.GetTracks()}
def via(o):return isinstance(o,pcb.PCB_VIA)
def land(key):
    ref,num=key.split('.')
    return b.FindFootprintByReference(ref).FindPadByNumber(num)
def low(rows):
    return min(rows,default=None)
def check_margins():
    out={}
    for section in ('tracks','contacts'):
        row=m[section].values()
        out[section+'_copper']=low(x['copper']['residual_um'] for x in row)
        out[section+'_drill']=low(x['hole_residual_gap_required'][0] for x in row)
    vias=m['vias'].values()
    for key in ('rings','hole_to_copper'):
        out[key]=low(y['residual_um'] for x in vias for y in x[key].values())
    for key in ('land_residual_gap_required','drill_residual_gap_required'):
        out[key]=low(x[key][0] for x in vias)
    out['annulus_beyond_100']=low(x['radial_annulus_um']-100 for x in vias)
    out['courtyard']=low(round(x[0]*1000,6) for x in m['courtyards'].values())
    assert all(v is None or v>=0 for v in out.values()),out
    return out

minimum=check_margins()
changed=m['edits']
tracked={i for i in changed if i in new}
assert tracked==set(m['vias'])|set(m['tracks'])
assert m['returns']['common_ground']>=m['returns']['previous_common_ground']
for i in m['vias']:
    if new[i].GetNetname()=='GND':
        assert all(new[i].FlashLayer(l) and reference(b,l).Contains(new[i].GetPosition()) for l in (pcb.In1_Cu,pcb.In4_Cu))
        assert uid(land('U4.69')) in {uid(o) for o in b.GetConnectivity().GetConnectedItems(new[i])}
# Cross-check identifiers in reservations against both deletions and edits.
rows=[row for row in (ROOT.parent.parent/'BACKLOG.md').read_text().splitlines() if row.startswith('| ') and
      ('| In lavorazione |' in row or '| Pronto per integrazione |' in row)]
held=set(re.findall(r'[0-9a-f]{8}-[0-9a-f-]{27}', '\n'.join(rows)))
assert not held.intersection(changed)
assert not set(r['moves']).intersection({'U1','U2','U5','J1','J2','J3','U8001'})
def extent(row):
    if 'at' in row:
        x,y=row['at']
        # Include the antipad of the via on both reference layers.
        rad=max(row['diameter']/2+.201,row['drill']/2+.251)/math.cos(math.pi/24)
        return x-rad,y-rad,x+rad,y+rad
    x,y=row['start'];u,v=row['end'];rad=row['width']/2
    return min(x,u)-rad,min(y,v)-rad,max(x,u)+rad,max(y,v)+rad
def extents():
    for ch in changed.values():
        for row in ch.values():
            if row:yield extent(row)
    for f in m['components'].values():
        for row in f.values():
            for n,net,(x,y) in row['pads'].values():
                yield x-1,y-1,x+1,y+1
bounds=list(extents())
def separation(box,window):
    x,y,u,v=box
    a,c,g,h=window
    return math.hypot(max(0,x-g,a-u),max(0,y-h,c-v))
reserved={}
for key,box in [('AON_West',(9.55,21.35,10.15,22.25)),('U2_G9',(31.75,4.90,34.60,7.10)),('U2_T9',(29.10,9.90,32.75,12.65))]:
    reserved[key]=min(separation(bb,box) for bb in bounds)
    assert reserved[key]>0
for short,width in [('b6b16073',.35),('f74f0b8a',.25),('3025db81',.40),('4751da88',.35)]:
    obj,=[t for i,t in new.items() if i.startswith(short)]
    assert uid(obj) not in changed
    axis=xy(obj.GetStart()),xy(obj.GetEnd())
    reserved['AON_'+short]=min((film.segment_distance(*axis,xy(t.GetStart()),xy(t.GetEnd()))-width/2-
               (t.GetWidth(pcb.In3_Cu)/2e6+.20 if via(t) else t.GetWidth()/2e6+.20)
               for t in (new[i] for i in tracked) if via(t) or t.GetLayer()==pcb.In3_Cu),default=None)
    assert reserved['AON_'+short] is None or reserved['AON_'+short]>=0
def keepout(t):
    radius=t.GetWidth(pcb.F_Cu)/2e6 if via(t) else t.GetWidth()/2e6
    return film.point_segment((70.2,34),xy(t.GetStart()),xy(t.GetEnd()))-radius-2.711
reserved['H8105']=min(keepout(new[i]) for i in tracked)
assert reserved['H8105']>=0
# Check the narrowest parts without allowing a parallel arm to mask a break.
# Coordinates in mm are via axes. Explicit internal witnesses lie on a trace.
erosion=[]
for row in r['sections']:
    net,layer,um=row['net'],row['layer'],row['radius_um']
    l=b.GetLayerID(layer)
    def pt(x):
        if isinstance(x,str):return land(x).GetPosition()
        if isinstance(x,dict):return vec(x['point'])
        return vec(x)
    points=row['ends']
    objs=[o for o in new.values() if o.GetNetname()==net and not via(o) and o.GetLayer()==l]
    if row['only']:
        objs=[o for o in objs if any(uid(o).startswith(key) for key in row['only'])]
        assert all(sum(uid(o).startswith(key) for o in objs)==1 for key in row['only'])
    for x in points:
        if isinstance(x,str):objs.append(land(x))
        elif isinstance(x,dict):
            assert any(o.HitTest(pt(x)) for o in objs)
        else:
            barrel,=[o for o in new.values() if via(o) and o.GetPosition()==pt(x) and o.GetNetname()==net]
            assert barrel.FlashLayer(l)
    shape=pcb.SHAPE_POLY_SET()
    for o in sorted(objs,key=uid):
        assert o.GetNetname()==net and o.IsOnLayer(l)
        part=pcb.SHAPE_POLY_SET()
        o.TransformShapeToPolygon(part,l,0,25,pcb.ERROR_INSIDE)
        shape.BooleanAdd(part)
    def holds(rad):
        reduced=pcb.SHAPE_POLY_SET(shape)
        reduced.Deflate(rad*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        return any(all(reduced.COutline(i).PointInside(pt(x)) and reduced.Contains(pt(x)) for x in points)
                   for i in range(reduced.OutlineCount()))
    ok=holds(um)
    print(row['label'],ok)
    assert ok,(row['label'],net,layer,points,um)
    erosion.append(dict(**row,verified_radius_um=um,uuids=sorted(uid(o) for o in objs)))
a=load(ROOT/r['source']/NAME)
assert {x['after']['ref'] for x in m['components'].values()}=={'C1629','C1630','C1631','C1632','C1634','C1643','C1639','C1606','C1641','C1682','C1681','TP1'}
assert not any((o['after'] or o['before'])['net'].startswith(('LPDDR4_','WIFI_', 'USB_D','USB2','USB3')) for o in changed.values())
assert all(os['loss_mm2'] < .74 and os['gain_mm2']>.354 for os in m['planes'].values())
exposure={'VDDA0V9_PMU':163,'+3V3_PMU':79,'PMIC_SDA':3.3}
for pl in m['planes'].values():
    for k,item in pl['hits'].items():
        assert item['net'] in {'VDDA0V9_PMU','+3V3_PMU','PMIC_SDA','VCCA1V8_PMU'}
        if k.startswith('d9ffe646'):
            assert item['net']=='+3V3_PMU' and item['current']['outside_local_antipads_um2']<2680
        else:
            assert item['current']['outside_local_antipads_um2']<exposure.get(item['net'],.001)
for v in [*m['tracks'].values(),*m['contacts'].values()]:
    assert v['coverage']['outside_local_antipads_um2']<exposure.get(v['net'],.001)
assert m['returns']['common_ground']==321 and m['returns']['previous_common_ground']==321
supply,=m['returns']['worse']
assert supply.startswith('baa19939') and m['returns']['worse'][supply][1][0]<.800
assert len(m['vias'])==2 and max(x['nearest_ground_mm'][0] for x in m['vias'].values())<1.042
widths={'VDD_CPU':800000,'VDD_LOGIC':300000,'USB_AVDD_1V8':300000,'VDDA_0V9':300000,'+1V1_LPDDR4':800000,'+3V3_PMU':350000}
for k in m['tracks']:
    obj=new[k]
    assert obj.GetWidth()>=widths.get(obj.GetNetname(),200000)
    if obj.GetLayer()==pcb.B_Cu and obj.GetNetname()=='+3V3_IO':assert obj.GetWidth()>=500000
    if obj.GetLayer()==pcb.B_Cu and obj.GetNetname()=='VCCA1V8_PMU':assert obj.GetWidth()>=350000
# Compare the two ends of the same DDR branch. No thermal or current model is implied.
def squares(rows):
    return sum(math.dist(x[4:6],x[6:8])/x[8] for x in rows if x[1]=='+1V1_LPDDR4')
ddr=[squares(r[s]) for s in ('delete','add')]
assert 2.34<ddr[1]<ddr[0]<2.36
def bank(br):
    ball=br.FindFootprintByReference('U1').FindPadByNumber('1L13')
    return {f:math.dist(xy(br.FindFootprintByReference(f).FindPadByNumber('1').GetPosition()),xy(ball.GetPosition())) for f in ('C1631','C1632')}
distances=[bank(br) for br in (a,b)]
assert max(distances[1].values())<.951 and min(distances[0].values())>9.75
# Quantify the changed ball-to-ball contacts separately from their traces.
def max_radius(br,labels,keys):
    pads=[br.FindFootprintByReference('U1').FindPadByNumber(label) for label in labels.split()]
    ts=[o for o in br.GetTracks() if uid(o).startswith(tuple(keys.split()))]
    assert len(ts)==len(keys.split())
    shape=pcb.SHAPE_POLY_SET()
    for o in sorted(ts,key=uid)+pads:
        assert o.GetNetname()==pads[0].GetNetname() and o.IsOnLayer(pcb.F_Cu)
        part=pcb.SHAPE_POLY_SET()
        o.TransformShapeToPolygon(part,pcb.F_Cu,0,25,pcb.ERROR_INSIDE)
        shape.BooleanAdd(part)
    lo,hi=0,126
    while lo+1<hi:
        rad=(lo+hi)//2
        reduced=pcb.SHAPE_POLY_SET(shape)
        reduced.Deflate(rad*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        if any(all(reduced.COutline(i).PointInside(x.GetPosition()) and reduced.Contains(x.GetPosition()) for x in pads)
                   for i in range(reduced.OutlineCount())):lo=rad
        else:hi=rad
    return lo
comparison={}
for labels,before,after,minimum_witness in [
    ('1K13 1J13','7fb9e9a5 2c314e3f 062998b6 5614505e','b72a15ff 6b41afbe 062998b6 ee807bce',89),
    ('1L11 1L12','1f863351','966b157d b7312c75 ce7fd13a',99),
    ('1H14 1M14','2ba04242 f29a72cf dc4b9898 8d0f2c09 1f89af2f b13f4774 f84eb62b 0861de24',
     '2ba04242 f29a72cf dc4b9898 8d0f2c09 1f89af2f 139c7a68 19a71e9c 3f6ed0e7',99)]:
    result=[max_radius(a,labels,before),max_radius(b,labels,after)]
    print(labels,result)
    assert result[1]>=minimum_witness
    comparison[labels]=result
out=dict(sha256=sha(s/NAME),residual_min_um=minimum,protected_uuids_examined=len(held),protected_uuids_changed=[],
         reserved_min_mm=reserved,verified_sections=erosion,ball_contact_comparison_um=comparison,
         decoupling_distances_mm=distances,ddr_branch_length_over_width=ddr)
save(s/'vincoli.json',out)
print(out['residual_min_um'])
