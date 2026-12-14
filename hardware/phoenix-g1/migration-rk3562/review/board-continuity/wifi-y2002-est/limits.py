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
osc=('WIFI_XIN','WIFI_XOUT','WIFI_XTAL_OUT')
assert m['returns']['previous_common_ground']==317 and m['returns']['common_ground']==320
assert len(m['returns']['worse'])==0 and m['returns']['previous_non_ground']==567
assert {x['after']['ref'] for x in m['components'].values()}=={'U22','Y2002','C2002','C2008','C2009','R2004','R516'}
for key in osc:
    route=[t for t in new.values() if t.GetNetname()==key]
    assert route and all(not via(t) and t.GetLayer()==pcb.B_Cu and t.GetWidth()==200000 for t in route)
    assert m['lengths'][key][1] < {'WIFI_XIN':7.13,'WIFI_XOUT':4.44,'WIFI_XTAL_OUT':8.14}[key]
assert all(new[k].GetWidth()>=200000 for k in m['tracks'])
assert not any((o['after'] or o['before'])['net'].startswith(('LPDDR4_','WIFI_ANT','ETH_MDI2','ETH_MDI3','USB','SOC_USB','ADDON_USB')) for o in changed.values())
assert all(x['loss_mm2'] < 2.51 and x['gain_mm2'] > 3.717 for x in m['planes'].values())
assert not any(o['net'].startswith(('LPDDR4_', 'USB', 'WIFI_ANT','ETH_MDI','SOC_USB','ADDON_USB')) for pl in m['planes'].values() for o in pl['hits'].values())
assert all(o['coverage']['outside_local_antipads_um2']<{'WIFI_VBAT':15543,'WIFI_REG_ON':.05}.get(o['net'],.001) for o in m['tracks'].values())
assert all(o['coverage']['outside_local_antipads_um2']==0 for o in m['contacts'].values())
match={}
for key in ('ETH_MDI0','ETH_MDI1'):
    pos,neg=m['lengths'][key+'_P'],m['lengths'][key+'_N']
    delta=[round(p-n,6) for p,n in zip(pos,neg)]
    assert abs(delta[1]-delta[0])<.000002 and 0<delta[1]<=delta[0]
    match[key]=delta
assert all(m['lengths'][n][1]<m['lengths'][n][0] for n in ('+3V3_IO','+3V3_PHY','WIFI_VBAT','PHY_RESET_N'))
for k,t in new.items():
    if k in m['tracks'] and t.GetNetname()=='WIFI_VBAT':
        assert t.GetWidth()>=(1000000 if t.GetLayer()==pcb.In3_Cu else 400000)
    if k in m['tracks'] and t.GetNetname()=='+3V3_IO':
        assert t.GetWidth()>=250000
# Include actual land extents, even on B.Cu opposite a front courtyard.
def clearance(pad):
    box=pad.GetBoundingBox()
    return separation(tuple(xy(box.GetOrigin()))+tuple(xy(box.GetEnd())),(70.2,34,70.2,34))-2.711
reserved['H8105_pads']=min(clearance(pad) for ref in r['moves'] for pad in b.FindFootprintByReference(ref).Pads())
assert reserved['H8105_pads']>.35
a=load(ROOT/r['source']/NAME)
for f in b.GetFootprints():
    other=a.FindFootprintByReference(f.GetReference())
    assert f.GetValue()==other.GetValue() and uid(f)==uid(other)
    if f.GetReference() not in r['moves']:
        assert f.GetLayer()==other.GetLayer() and f.GetOrientationDegrees()==other.GetOrientationDegrees()
        assert tuple(f.GetPosition())==tuple(other.GetPosition())
    else:
        assert (f.GetLayer()!=other.GetLayer())==(f.GetReference() in r['to_back'])
for n in ('ETH_MDI0_N','ETH_MDI0_P','ETH_MDI1_N','ETH_MDI1_P'):
    assert {uid(o) for o in a.GetTracks() if via(o) and o.GetNetname()==n}=={uid(o) for o in new.values() if via(o) and o.GetNetname()==n}
    assert not any(new[i].GetNetname()==n for i in m['vias'])
out=dict(sha256=sha(s/NAME),residual_min_um=minimum,protected_uuids_examined=len(held),protected_uuids_changed=[],
         reserved_min_mm=reserved,verified_sections=erosion,mdi_planar_p_minus_n_mm=match,
         oscillator_nets_b_cu_no_via=osc,flipped_to_rear=r['to_back'])
save(s/'vincoli.json',out)
print(out['residual_min_um'],reserved['H8105'],reserved['H8105_pads'])
