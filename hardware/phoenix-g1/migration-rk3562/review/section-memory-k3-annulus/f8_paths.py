"""Test joint front routes on a 12.5 µm lattice after the four declared cuts."""
from collections import deque
import pcbnew as p
from coupons import ROOT,BASE,save
from replay import compressed
from verify import load,pads,island,uid
from screen import DIRS,inside,RESERVES
from f8 import ids

b=load(BASE)
parts=pads(b)
scope=(28850000,5180000,31720000,7360000)
step=12500
rail='+1V1_LPDDR4'
target_ids=island(b,parts['L403.2'])
objects=[]
for t in [*b.GetTracks(),*b.GetPads()]:
    if uid(t) in ids or not t.IsOnLayer(p.F_Cu):
        continue
    limits=t.GetBoundingBox()
    limits.Inflate(600000)
    if not limits.Intersects(p.BOX2I(p.VECTOR2I(*scope[:2]),p.VECTOR2I(2870000,2180000))):
        continue
    pad=isinstance(t,p.PAD)
    gap=76200 if t.GetNetname().startswith('LPDDR4_') else 100000 if pad and t.GetParentFootprint().GetReference()=='U2' else 200000
    hole=t.GetEffectiveHoleShape() if isinstance(t,p.PCB_VIA) or pad and t.HasHole() else None
    objects.append((t.GetNetname(),uid(t),t.GetEffectiveShape(p.F_Cu),hole,gap))
zones=[z.Outline() for z in [*b.Zones(),*(z for f in b.GetFootprints() for z in f.Zones())]
       if z.IsOnLayer(p.F_Cu) and z.GetIsRuleArea() and z.GetDoNotAllowTracks()]

def flood(net,pin,destination):
    cells=set()
    starts=set()
    targets=set()
    for x in range(28950000,31625000,step):
        for y in range(5287500,7262500,step):
            v=p.VECTOR2I(x,y)
            if not inside((x,y),scope,100000) or any(inside((x,y),r,-100000) for r in RESERVES.values()):
                continue
            if any(z.Collide(v,100000) for z in zones):
                continue
            if any(n!=net and (s.Collide(v,100000+gap) or h and h.Collide(v,350000)) for n,i,s,h,gap in objects):
                continue
            q=(x//step,y//step)
            cells.add(q)
            if (v-parts[pin].GetPosition()).EuclideanNorm()<=130000:
                starts.add(q)
            if destination=='rail':
                if any(i in target_ids and s.Collide(v,0) for n,i,s,h,g in objects):
                    targets.add(q)
            elif (v-p.VECTOR2I(30725000,5400000)).EuclideanNorm()<=50000:
                # The remaining copper terminates exactly at this point. Test
                # each actual destination again using KiCad reload/DRC.
                targets.add(q)
    return cells,starts,targets

def path(grid,barrier=()):
    cells,starts,targets=grid
    allowed=cells.difference(barrier)
    pending=deque(sorted(starts & allowed))
    prior=dict.fromkeys(pending)
    while pending:
        q=pending.popleft()
        if q in targets:
            route=[]
            while q is not None:
                route.append(q)
                q=prior[q]
            return route[::-1]
        for dx,dy in DIRS:
            n=q[0]+dx,q[1]+dy
            if n in prior or n not in allowed:
                continue
            if dx and dy and ((n[0],q[1]) not in allowed or (q[0],n[1]) not in allowed):
                continue
            prior[n]=q
            pending.append(n)
    return []

power=flood(rail,'U2.F8','rail')
gnd=flood('GND','U2.G8','ground')
def as_mm(route):
    return compressed([[x*step/1e6,y*step/1e6,'F.Cu'] for x,y in route])

# Route each net first. Displace its path with a circular exclusion at
# sampled vertices, then reserve 0.4 mm centre separation for the second net.
def disk(point,radius):
    x,y=point
    return {(x+i,y+j) for i in range(-radius,radius+1) for j in range(-radius,radius+1) if i*i+j*j<=radius*radius}
def guard(route):
    cells=set()
    for point in route:
        cells.update(disk(point,32))
    return cells

out={}
for label,first,second in [('ground_first',gnd,power),('rail_first',power,gnd)]:
    direct=path(first)
    tried=set()
    solutions=[]
    samples=direct[::4]
    variations=[set()]+[disk(point,r) for point in samples for r in (3,6,12,20,28,40)]
    for cut in variations:
        seq=tuple(path(first,cut))
        if not seq or seq in tried:
            continue
        tried.add(seq)
        other=path(second,guard(seq))
        if other:
            solutions.append([as_mm(seq),as_mm(other)])
            if len(solutions)==3:
                break
    out[label]=dict(direct_path_mm=as_mm(direct),distinct_first_routes=len(tried),unique_trials=len(variations),solutions=solutions)
# Optimistic return-via trial. All back pads and inner/back tracks are
# omitted, leaving the front lands, through holes, rules and reserves.
vias=set()
near_via_objects=[]
for t in [*b.GetTracks(),*b.GetPads()]:
    bounds=t.GetBoundingBox()
    bounds.Inflate(650000)
    if uid(t) not in ids and bounds.Intersects(p.BOX2I(p.VECTOR2I(*scope[:2]),p.VECTOR2I(2870000,2180000))):
        near_via_objects.append(t)
for node in gnd[0]:
    x,y=(v*step for v in node)
    point=p.VECTOR2I(x,y)
    if any(inside((x,y),r,-425000) for r in RESERVES.values()):
        continue
    for t in near_via_objects:
        pad=isinstance(t,p.PAD)
        via=isinstance(t,p.PCB_VIA)
        if not t.IsOnLayer(p.F_Cu):
            continue
        shape=t.GetEffectiveShape(p.F_Cu)
        gap=76200 if t.GetNetname().startswith('LPDDR4_') else 100000 if pad and t.GetParentFootprint().GetReference()=='U2' else 200000
        if ((pad and shape.Collide(point,225000)) or
            (t.GetNetname()!='GND' and shape.Collide(point,max(350000+(25000 if pad else 0),225000+gap))) or
            ((via or pad and t.HasHole()) and t.GetEffectiveHoleShape().Collide(point,350000))):
            break
    else:
        vias.add(node)
direct=path(power)
variants=set()
joint=[]
for cut in [set()]+[disk(pt,r) for pt in direct[::4] for r in (3,6,12,20,28,40)]:
    first=tuple(path(power,cut))
    if not first or first in variants:
        continue
    variants.add(first)
    blocked=guard(first)
    # The GND PTH also needs clearance from the rail around its land.
    sites={q for q in vias if all((q[0]-x)**2+(q[1]-y)**2>42**2 for x,y in first)}
    ret=path((gnd[0],gnd[1],sites),blocked)
    if ret:
        joint.append([as_mm(first),as_mm(ret)])
        if len(joint)>=3:
            break
out['optimistic_ground_via']=dict(candidates_on_grid=len(vias),rail_routes=len(variants),solutions=joint)
save(ROOT/'f8-paths.json',dict(step_nm=step,window_nm=scope,power_terminals=len(power[2]),ground_terminals=len(gnd[2]),results=out))
