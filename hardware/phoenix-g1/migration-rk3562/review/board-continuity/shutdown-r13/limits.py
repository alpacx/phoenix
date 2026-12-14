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
# Keep the LAN and memory interfaces in scope even when only their references change.
assert {x['after']['ref'] for x in m['components'].values()}=={'C1682','R1507','C1615','C1613','C1606','C1625'}
assert not any((o['after'] or o['before'])['net'].startswith(('LPDDR4_', 'WIFI_ANT', 'USB_D','USB2','USB3')) for o in changed.values())
assert all(os['loss_mm2'] < .911 and os['gain_mm2']>.137 for os in m['planes'].values())
assert not any(v['net'].startswith(('USB','LPDDR4_','WIFI_ANT')) for pl in m['planes'].values() for v in pl['hits'].values())
for pl in m['planes'].values():
    for k,item in pl['hits'].items():
        assert item['net'] in {'ETH_MDC','RESET_N','THERMAL_SHUTDOWN','EXP_I2C_SCL','DEBUG_TX'}
        if item['net']=='ETH_MDC':
            assert k.startswith('f3a79e5d') and item['loss_um2']<23.3
        else:
            assert item['current']['outside_local_antipads_um2']<.33
assert all(v['coverage']['outside_local_antipads_um2']<(.33 if v['net']=='DEBUG_TX' else .001) for v in m['tracks'].values())
assert m['returns']['common_ground']==321 and m['returns']['previous_common_ground']==320
debug,=m['returns']['worse']
assert debug.startswith('5ae63cb2') and m['returns']['worse'][debug][1][0]<1.463
for key,limit in [('eee09f13',1.691),('fc677e6e',1.814)]:
    change,=[x for k,x in m['returns']['changed'].items() if k.startswith(key)]
    assert change[1][0]<limit and change[1][0]<change[0][0]
for nn,lim in [('THERMAL_SHUTDOWN',.816),('RESET_N',.733)]:
    assert max(x['nearest_ground_mm'][0] for k,x in m['vias'].items() if new[k].GetNetname()==nn)<lim
assert len(r['cuts'])==sum(x[1]=='THERMAL_SHUTDOWN' for x in r['add'])
assert all(new[k].GetWidth() >= {'VDD_CPU':800000,'VDD_LOGIC':300000,'USB_AVDD_1V8':300000,'VDDA_0V9':300000,'+1V1_LPDDR4':900000,'+3V3_PMU':350000}.get(new[k].GetNetname(),76200 if new[k].GetNetname().startswith('EXP_') else 200000) for k in m['tracks'])
assert all(new[row[0]].GetWidth()>=200000 for row in r['add'] if row[2]=='t')
a=load(ROOT/r['source']/NAME)
def contact(br):
    pad=br.FindFootprintByReference('U1').FindPadByNumber('AG15')
    ts=[o for o in br.GetTracks() if uid(o).startswith(('a6fdb4bb','ab6ad9c3','3bfa8770'))]
    target,=[o for o in br.GetTracks() if uid(o).startswith('7f5ccf14')]
    assert len(ts)==3
    shape=pcb.SHAPE_POLY_SET()
    for o in sorted(ts,key=uid)+[pad]:
        part=pcb.SHAPE_POLY_SET()
        o.TransformShapeToPolygon(part,pcb.F_Cu,0,25,pcb.ERROR_INSIDE)
        shape.BooleanAdd(part)
    for rad in range(99,-1,-1):
        reduced=pcb.SHAPE_POLY_SET(shape)
        reduced.Deflate(rad*1000,pcb.CORNER_STRATEGY_ROUND_ALL_CORNERS,25)
        if any(all(reduced.COutline(i).PointInside(x) and reduced.Contains(x) for x in (pad.GetPosition(),target.GetPosition()))
                   for i in range(reduced.OutlineCount())):return rad
def mdc(br):
    obj,=[t for t in br.GetTracks() if uid(t).startswith('f3a79e5d')]
    assert obj.GetNetname()=='ETH_MDC' and obj.GetLayer()==pcb.In2_Cu
    area=shadow(obj,pcb.In2_Cu)
    area.BooleanSubtract(reference(br,pcb.In1_Cu))
    return area.Area()/1e6
ag15=[contact(br) for br in (a,b)]
assert ag15[0]<ag15[1] and ag15[1]>=94
mdc_area=[mdc(br) for br in (a,b)]
print('AG15',ag15,'MDC',mdc_area)
assert mdc_area[1]-mdc_area[0]<24
out=dict(sha256=sha(s/NAME),residual_min_um=minimum,protected_uuids_examined=len(held),protected_uuids_changed=[],
         reserved_min_mm=reserved,verified_sections=erosion,ag15_witness_um=ag15,mdc_in2_without_ground_um2=mdc_area)
save(s/'vincoli.json',out)
print(out['residual_min_um'])
