"""Read-only search for alternate In3 and In2 escape gates with the U2 via grid fixed."""
import hashlib
import json
import math
import sys
from collections import Counter, deque
from functools import lru_cache

import numpy as np
import pcbnew as p

import dqs_launch as base

STEP = float(sys.argv[1]) if __name__ == "__main__" and len(sys.argv)>1 else .025
LIMITS = (23.50, 7.00, 35.25, 18.00)
WIDTH = .20
COPPER = .20
HOLE = .25
SPACING = .40
nets = base.n, base.s
starts = {net: base.positions["U2"][net] for net in nets}
xmin, ymin, xmax, ymax = LIMITS
to_key = lambda pt: (round((pt[0]-xmin)/STEP),round((pt[1]-ymin)/STEP))
to_xy = lambda k: (round(xmin+k[0]*STEP,6),round(ymin+k[1]*STEP,6))
xcount,ycount=(round((hi-lo)/STEP)+1 for lo,hi in ((xmin,xmax),(ymin,ymax)))
size=xcount,ycount
X,Y=[np.arange(k)*STEP+origin for k,origin in zip(size,(xmin,ymin))]
moves=[(dx,dy) for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy]
protected={
    "b1c08b49-54db-4267-b902-9c080b700536",
    "8965c486-2c6a-4514-8720-8f056b39cb2e",
    "80dc1f40-649a-45be-95b7-6d5afe8ea6b4",
    "273fe446-3ea5-456e-a9f7-64675513c199",
    "55ea583d-0b7a-41fd-9bae-babd368ab1c4",
}
gates={
    "west": ("x",24.50,9.00,16.75),
    "south": ("y",16.75,24.50,34.00),
    "north": ("y",8.00,24.50,34.00),
    "east_high_y": ("x",33.75,13.50,16.75),
    "east_low_y": ("x",33.75,8.25,11.50),
}

def radius(copper,drill):
    return max(copper+WIDTH/2+COPPER if copper else 0,
               drill+WIDTH/2+HOLE if drill else 0)

def nearby(layer):
    obs=base.near_rectangle(base.obstacles(layer),xmin-1,ymin-1,xmax+1,ymax+1)
    assert protected <= {base.uid(item) for item, *_ in obs}
    return [(base.uid(item),item.GetNetname(),a,b,radius(c,d),c,d)
            for item,a,b,c,d in obs]

def raster(obstacles):
    result=np.ones(size,dtype=bool)
    for _,_,a,b,r,*_ in obstacles:
        x0=np.searchsorted(X,min(a[0],b[0])-r)
        x1=np.searchsorted(X,max(a[0],b[0])+r,"right")
        y0=np.searchsorted(Y,min(a[1],b[1])-r)
        y1=np.searchsorted(Y,max(a[1],b[1])+r,"right")
        if x1<=x0 or y1<=y0:
            continue
        x=X[x0:x1,None]
        y=Y[None,y0:y1]
        dx,dy=b[0]-a[0],b[1]-a[1]
        if dx or dy:
            t=np.clip(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy),0.,1.)
        else:
            t=0
        result[x0:x1,y0:y1] &= (x-a[0]-t*dx)**2+(y-a[1]-t*dy)**2 >= r*r-1e-10
    return result

def partner(net):
    other=nets[1-nets.index(net)]
    pos=starts[other]
    return ("opposite-launch",other,pos,pos,radius(.225,.1),.225,.1)

def reaches(net,mask):
    start=to_key(starts[net])
    assert abs(X[start[0]]-starts[net][0])<1e-8 and abs(Y[start[1]]-starts[net][1])<1e-8
    seen=np.zeros(size,dtype=bool)
    if not mask[start]:
        return seen
    todo=deque([start])
    seen[start]=True
    while todo:
        x,y=todo.popleft()
        for dx,dy in moves:
            a,b=x+dx,y+dy
            if 0<=a<xcount and 0<=b<ycount and mask[a,b] and not seen[a,b]:
                seen[a,b]=True
                todo.append((a,b))
    return seen

def gated_points(gate, mask):
    axis,fixed,lo,hi=gate
    if axis=="x":
        x=to_key((fixed,lo))[0]
        ys=np.flatnonzero(mask[x,:] & (Y>=lo-1e-8) & (Y<=hi+1e-8))
        return [(x,int(y)) for y in ys]
    y=to_key((lo,fixed))[1]
    xs=np.flatnonzero(mask[:,y] & (X>=lo-1e-8) & (X<=hi+1e-8))
    return [(int(x),y) for x in xs]

def range_reached(mask):
    rows=np.argwhere(mask)
    if not len(rows):
        return None
    return [*to_xy(np.min(rows,axis=0)),*to_xy(np.max(rows,axis=0))]

def section(gate, obstacles):
    # A line cuts a capsule in an interval. Minimize distance on the line, then
    # find both interval edges by monotone bisection, with 1 nm reporting resolution.
    axis,fixed,lo,hi=gate
    def point(v):
        return (fixed,v) if axis=="x" else (v,fixed)
    shadows=[]
    for uuid,net,a,b,r,*_ in obstacles:
        normal=0 if axis=="x" else 1
        tangent=1-normal
        if not (min(a[normal],b[normal])-r<=fixed<=max(a[normal],b[normal])+r):
            continue
        left,right=max(lo,min(a[tangent],b[tangent])-r),min(hi,max(a[tangent],b[tangent])+r)
        if left>right:
            continue
        def dist(z):
            return base.point_segment(point(z),a,b)
        low,high=left,right
        for _ in range(38):
            one=(2*low+high)/3
            two=(low+2*high)/3
            if dist(one)<dist(two):
                high=two
            else:
                low=one
        mid=(low+high)/2
        if dist(mid)>=r-1e-9:
            continue
        if dist(left)>r:
            l,h=left,mid
            for _ in range(30):
                q=(l+h)/2
                if dist(q)>r:l=q
                else:h=q
            left=h
        if dist(right)>r:
            l,h=mid,right
            for _ in range(30):
                q=(l+h)/2
                if dist(q)>r:h=q
                else:l=q
            right=l
        shadows.append((left,right,uuid,net))
    free=[]
    end=lo
    last=None
    for a,b,uuid,net in sorted(shadows):
        if a>end+1e-8:
            free.append((end,a,last,(uuid,net)))
        if b>end:
            end=b
            last=(uuid,net)
    if end<hi-1e-8:
        free.append((end,hi,last,None))
    return {
        "free_intervals":[{"range_mm":[round(a,6),round(b,6)],"center_span_mm":round(b-a,6),
                           "bounded_by":[l,r]} for a,b,l,r in free],
        "widest_center_span_mm":round(max((b-a for a,b,*_ in free),default=0),6),
        "obstacle_shadows":[{"range_mm":[round(a,6),round(b,6)],"uuid":uid,"net":net}
                            for a,b,uid,net in sorted(shadows)],
    }

orientations=((1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1))
pitches=(.45,.55,.65,.80,1.00)

def pair_search(obstacles, to_test, center_bounds=None, state_limit=200000):
    if not to_test:
        return {"states":0,"gates":{}}
    launch=((starts[nets[0]][0]),sum(pt[1] for pt in starts.values())/2)
    start=(to_key(launch),0,pitches.index(.65))
    # Spatial buckets shrink exact segment tests to nearby obstacles.
    fixed={
        net: tuple(obstacles)+(partner(net),)
        for net in nets
    }
    by_cell={net:{} for net in nets}
    for net,objs in fixed.items():
        for row in objs:
            _,_,a,b,r,*_=row
            for x in range(math.floor(min(a[0],b[0])-r),math.floor(max(a[0],b[0])+r)+1):
                for y in range(math.floor(min(a[1],b[1])-r),math.floor(max(a[1],b[1])+r)+1):
                    by_cell[net].setdefault((x,y),[]).append(row)

    @lru_cache(maxsize=None)
    def terminals(state):
        loc,turn,pitch=state
        dx,dy=orientations[turn]
        h=math.hypot(dx,dy)
        a,b=to_xy(loc)
        gap=pitches[pitch]/(2*h)
        return tuple((round(a-sign*dy*gap,6),round(b+sign*dx*gap,6)) for sign in (-1,1))

    @lru_cache(maxsize=200000)
    def line_clear(net,a,b):
        x0,x1=sorted((a[0],b[0]))
        y0,y1=sorted((a[1],b[1]))
        local={obs for x in range(math.floor(x0),math.floor(x1)+1)
               for y in range(math.floor(y0),math.floor(y1)+1)
               for obs in by_cell[net].get((x,y),())}
        return all(base.segment_distance(a,b,x,y)>=r-1e-8 for _,_,x,y,r,*_ in local)

    assert terminals(start)==tuple(starts[net] for net in nets)
    gate_cells={name:set(gated_points(gates[name],np.ones(size,dtype=bool))) for name in to_test}
    reached={}
    todo=deque([start])
    previous={start:None}
    limit=state_limit
    while todo and len(reached)<len(to_test) and len(previous)<limit:
        state=todo.popleft()
        loc,turn,pitch=state
        points=terminals(state)
        for name,cells in gate_cells.items():
            axis,_,lo,hi=gates[name]
            normal=0 if axis=="x" else 1
            tangent=1-normal
            is_aligned=(orientations[turn][normal]!=0 and orientations[turn][tangent]==0)
            within_span=all(lo-1e-8<=pt[tangent]<=hi+1e-8 for pt in points)
            if name in reached or loc not in cells or not is_aligned or not within_span:
                continue
            chain=[state]
            while previous[chain[-1]] is not None:
                chain.append(previous[chain[-1]])
            paths=[list(reversed([terminals(s)[i] for s in chain])) for i in (0,1)]
            gap=min(base.segment_distance(a,b,c,d)
                    for a,b in zip(paths[0],paths[0][1:]) for c,d in zip(paths[1],paths[1][1:]))
            if gap>=SPACING-1e-8:
                reached[name]={"paths":dict(zip(nets,paths)),
                               "pair_edge_gap_mm":round(gap-WIDTH,6),
                               "lengths_mm":[round(sum(math.dist(a,b) for a,b in zip(path,path[1:])),6)
                                             for path in paths]}
        # A step can change heading or pitch. Congruent moves can go forward or
        # backwards, so the pair can explore an exit on the opposite side.
        for change in (-1,0,1):
            after_turn=(turn+change)%8
            vx,vy=orientations[after_turn]
            for sign in (-1,0,1):
                loc2=loc[0]+sign*vx,loc[1]+sign*vy
                if not (0<=loc2[0]<xcount and 0<=loc2[1]<ycount):
                    continue
                if center_bounds is not None:
                    ax,ay=to_xy(loc2)
                    a0,b0,a1,b1=center_bounds
                    if not (a0<=ax<=a1 and b0<=ay<=b1):
                        continue
                for after_pitch in range(len(pitches)):
                    new=(loc2,after_turn,after_pitch)
                    if new in previous:
                        continue
                    targets=terminals(new)
                    if not all(xmin<=a<=xmax and ymin<=b<=ymax for a,b in targets):
                        continue
                    if base.segment_distance(points[0],targets[0],points[1],targets[1])<SPACING-1e-8:
                        continue
                    if not all(line_clear(net,a,b) for net,a,b in zip(nets,points,targets)):
                        continue
                    previous[new]=state
                    todo.append(new)
    xs,ys=zip(*(to_xy(state[0]) for state in previous))
    return {"states":len(previous),"state_limit_reached":len(previous)>=limit,"gates":reached,
            "midpoint_extent_mm":[min(xs),min(ys),max(xs),max(ys)],
            "states_by_pitch_mm":dict(sorted(Counter(pitches[state[2]] for state in previous).items()))}

def explore(layer):
    obs=nearby(layer)
    static=raster(obs)
    masks={net:static & raster((partner(net),)) for net in nets}
    reached={net:reaches(net,masks[net]) for net in nets}
    passing={name:{net:len(gated_points(gate,reached[net])) for net in nets}
             for name,gate in gates.items()}
    rail_only=[row for row in obs if row[1].startswith(("+","VDD"))]
    metrics={}
    sections={
        "just_after_fixed_via_column_x28p00":("x",28.00,11.75,14.55),
        "south_of_launches_y14p20":("y",14.20,26.40,29.70),
        "west_of_launches_x27p00":("x",27.00,11.75,14.55),
        "near_previous_fixed_gate_x30p60":("x",30.60,8.75,11.25),
        "crossing_dq4_dq5_x28p40":("x",28.40,11.75,14.55),
        "crossing_initial_fanout_x27p80":("x",27.80,11.75,14.55),
        "north_of_launches_y12p20":("y",12.20,26.40,29.70),
        **gates,
    }
    for name,gate in sections.items():
        metrics[name]={"slice":gate,"all":section(gate,obs),"rails_only":section(gate,rail_only)}
    return {"fixed_object_count":len(obs),"rail_objects_in_window":dict(sorted(Counter(row[1] for row in rail_only).items())),
            "domains":{net:{"nodes":int(np.count_nonzero(m)),"extent_mm":range_reached(m)}
                       for net,m in reached.items()},
            "gates_reachable_individually":passing,
            "paired":pair_search(obs,list(gates)),"sections":metrics}

if __name__ == "__main__":
    result={"board_sha256":base.digest,"bounds_mm":LIMITS,"grid_mm":STEP,"track_width_mm":WIDTH,
            "pair_min_center_spacing_mm":SPACING,"rigid_pitch_mm":pitches,"copper_clearance_mm":COPPER,
            "drill_clearance_mm":HOLE,"launches_mm":starts,"fixed_interfering_vias":sorted(protected),
            "layers":{base.board.GetLayerName(layer):explore(layer) for layer in (p.In3_Cu,p.In2_Cu)}}
    assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
    print(json.dumps(result,indent=2))
