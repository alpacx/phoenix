"""Read-only simultaneous portal search for independent DM0_A and CA1_A on In3."""
import hashlib
import heapq
import json
import math
from itertools import product

import numpy as np
import pcbnew as p

import dqs_alt_gate as grid
import dqs_launch as base
import dm0_u1_access as fit

source=base.review/"dm0-u2-ca1.json"
study=json.loads(source.read_text())
assert study["board_sha256"]==base.digest
ca="LPDDR4_A1_A"
dm="LPDDR4_DM0_A"
lo,hi=8,14
native=tuple(map(tuple,study["native_ca1"]["native_in3_mm"]))
replaced=set(study["native_ca1"]["native_in3_segment_uuids"][lo:hi])
published=tuple(map(tuple,json.loads((base.review/"dm0-u1-access.json").read_text())[
    "existing_stubs_ddr_copper_floor_sensitivity"]["best_by_length_without_reverse_join"][
    "demonstrated_to_west_end"]["xy_mm"]))[:4]
ends={ca:(native[lo],native[hi]),dm:(fit.memory_via,published[-1])}
cuts=(34.,35.5)
scope=(25.0,2.0,40.5,17.75)
pitch=.05
pair_guard=.40
inner=p.In3_Cu
fixed_reserve=[
    ("DQS-reserve-P","LPDDR4_DQS0P_A",(34.2,11.25),(37.5,11.25),.4,.1,0),
    ("DQS-reserve-N","LPDDR4_DQS0N_A",(34.2,11.65),(37.5,11.65),.4,.1,0),
]

def segments(path):
    return zip(path,path[1:])

def reserve(path,net):
    return [(f"{net}-{i}",net,a,b,pair_guard,.1,0) for i,(a,b) in enumerate(segments(path))]

def obstacles(net):
    output=[]
    for uid,item in fit.tracks.items():
        name=item.GetNetname()
        if uid in replaced or name==net:
            continue
        if isinstance(item,p.PCB_VIA):
            a=b=base.xy(item)
            cu=p.ToMM(item.GetWidth(inner))/2 if item.FlashLayer(inner) else 0
            dr=p.ToMM(item.GetDrillValue())/2
        elif item.GetLayer()==inner and not isinstance(item,p.PCB_ARC):
            a,b=base.mm(item.GetStart()),base.mm(item.GetEnd())
            cu=p.ToMM(item.GetWidth())/2
            dr=0
        else:
            continue
        r=max(cu+.1+(.0762 if name.startswith("LPDDR4_") else .2) if cu else 0,
              dr+.1+.25 if dr else 0)
        output.append((uid,name,a,b,r,cu,dr))
    output+=fixed_reserve
    if net==ca:
        output+=reserve(published,dm)
    return fit.within(output,scope)

by_net={net:obstacles(net) for net in ends}

def simplify(seq):
    return [seq[0],*(b for a,b,c in zip(seq,seq[1:],seq[2:])
                       if abs(base.signed_area(a,b,c))>1e-8),seq[-1]]

def search(source_pt,targets,obs,limit):
    if not targets:
        return {},0
    grid.xmin,grid.ymin,grid.xmax,grid.ymax=limit
    grid.STEP=pitch
    grid.size=grid.xcount,grid.ycount=tuple(round((hi-lo)/pitch)+1 for lo,hi in (
        (limit[0],limit[2]),(limit[1],limit[3])))
    grid.X,grid.Y=[np.arange(k)*pitch+origin for k,origin in zip(grid.size,limit)]
    obs=fit.within(obs,limit)
    mask=grid.raster(obs)
    safe=grid.raster([(uid,name,a,b,r+pitch*math.sqrt(2)+1e-8,cu,dr) for uid,name,a,b,r,cu,dr in obs])
    start_id=grid.to_key(source_pt)
    remaining={grid.to_key(t):t for t in targets}
    point=lambda k:source_pt if k==start_id else grid.to_xy(k)
    cells={}
    for row in obs:
        _,_,a,b,r,*_=row
        for x in range(math.floor(min(a[0],b[0])-r),math.floor(max(a[0],b[0])+r)+1):
            for y in range(math.floor(min(a[1],b[1])-r),math.floor(max(a[1],b[1])+r)+1):
                cells.setdefault((x,y),[]).append(row)

    def valid(a,b):
        near={row for x in range(math.floor(min(a[0],b[0])),math.floor(max(a[0],b[0]))+1)
              for y in range(math.floor(min(a[1],b[1])),math.floor(max(a[1],b[1]))+1)
              for row in cells.get((x,y),())}
        return all(base.segment_distance(a,b,c,d)>=r-1e-8 for _,_,c,d,r,*_ in near)
    if not valid(source_pt,source_pt):
        return {},0
    remaining={key:dest for key,dest in remaining.items() if mask[key]}
    route={}
    dist={start_id:0.}
    previous={}
    queue=[(0.,start_id)]
    rank=0
    while queue and remaining:
        cost,key=heapq.heappop(queue)
        if cost>dist[key]+1e-9:
            continue
        rank+=1
        if key in remaining:
            target=remaining.pop(key)
            seq=[target]
            pred=key
            while pred!=start_id:
                pred=previous[pred]
                seq.append(point(pred))
            length_mm=sum(math.dist(a,b) for a,b in segments(seq))
            seq=simplify(seq[::-1])
            assert all(valid(a,b) for a,b in segments(seq))
            route[target]=(length_mm,seq)
        x,y=key
        a=point(key)
        for dx,dy in grid.moves:
            dest=x+dx,y+dy
            if not (0<=dest[0]<grid.xcount and 0<=dest[1]<grid.ycount and mask[dest]):
                continue
            b=point(dest)
            cc=cost+math.dist(a,b)
            if cc>=dist.get(dest,math.inf)-1e-8:
                continue
            if not (key!=start_id and (safe[key] or safe[dest])) and not valid(a,b):
                continue
            previous[dest]=key
            dist[dest]=cc
            heapq.heappush(queue,(cc,dest))
    return route,rank

def overlaps(a,b):
    # Check every geometric approach, including crossings away from the separator.
    n=sorted((min(x[0],y[0]),max(x[0],y[0]),x,y) for x,y in segments(b))
    result=[]
    for x,y in segments(a):
        left,right=sorted((x[0],y[0]))
        ymin,ymax=sorted((x[1],y[1]))
        for c,d,z,w in n:
            if c>right+pair_guard:
                break
            if d<left-pair_guard or min(z[1],w[1])>ymax+pair_guard or max(z[1],w[1])<ymin-pair_guard:
                continue
            gap=base.segment_distance(x,y,z,w)
            if gap<pair_guard-1e-8:
                result.append({"ca_segment_mm":(x,y),"dm_segment_mm":(z,w),
                               "center_distance_mm":round(gap,6)})
    return result

def loops(path):
    paths=list(segments(path))
    return any(base.segment_distance(a,b,c,d)<1e-8 for i,(a,b) in enumerate(paths)
               for c,d in paths[i+2:])

def measured(ci,di):
    c=[*native[:lo],*ci,*native[hi+1:]]
    d=[*di,*published[-2::-1]]
    assert ci[0]==ends[ca][0] and ci[-1]==ends[ca][1]
    assert di[0]==ends[dm][0] and di[-1]==ends[dm][1]
    return {"ca":fit.measure(c),"dm":fit.measure(d),
            "ca_self_intersection":loops(c),"dm_self_intersection":loops(d),
            "min_dm_ca_edge_gap_mm":round(min(base.segment_distance(a,b,x,y)-.2
                for a,b in segments(c) for x,y in segments(d)),6),
            "min_dm_and_reserved_dqs_edge_gap_mm":round(min(
                base.segment_distance(a,b,x,y)-.2 for a,b in segments(d) for _,_,x,y,*_ in fixed_reserve),6)}

def refine(path,guarded,net,window):
    # Recompute either net in the same graph with the counterpart frozen as a
    # clearance polygon after selecting a candidate pair of independent portals.
    return fit.find(path[0],path[-1],[*by_net[net],*reserve(guarded,"other-net")],window)

def gate_attempt(cut):
    targets=[(cut,round(3+i*.2,6)) for i in range(70)]
    windows=((scope[0],scope[1],cut,scope[3]),(cut,scope[1],scope[2],scope[3]))
    pooled={}
    nodes={}
    for net,pair in ends.items():
        records=[]
        expanded=[]
        for end,box in zip(pair,windows):
            res,count=search(end,targets,by_net[net],box)
            records.append(res)
            expanded.append(count)
        nodes[net]=expanded
        first,second=records
        pooled[net]=[(first[t][0]+second[t][0],t,first[t][1]+second[t][1][-2::-1])
                     for t in sorted(first.keys()&second.keys())]
    ranked=[]
    checked=0
    separated=0
    full=[]
    for (_,ct,c),(dl,dt,d) in product(pooled[ca],pooled[dm]):
        checked+=1
        if abs(ct[1]-dt[1])<pair_guard-1e-8:
            continue
        separated+=1
        conflict=overlaps(c,d)
        if not conflict:
            both=measured(c,d)
            if not (both["ca_self_intersection"] or both["dm_self_intersection"]):
                full.append(both)
        else:
            rank=(len(conflict),-min(z["center_distance_mm"] for z in conflict),dl)
            ranked.append((rank,ct,dt,c,d,conflict))
    ranked.sort(key=lambda t:(t[0],t[1],t[2]))
    retries=[]
    used=set()
    for rank,ct,dt,cp,dp,issues in ranked:
        ordering="CA_NORTH" if ct[1]<dt[1] else "DM_NORTH"
        if ordering in used:
            continue
        used.add(ordering)
        for net,moving,fixed in ((ca,cp,dp),(dm,dp,cp)):
            path,failed=refine(moving,fixed,net,scope)
            retries.append({"ordering":ordering,"portal_mm":{"ca":ct,"dm":dt},
                            "initial_conflict_count":len(issues),"moving":net,
                            "route":measured(path,fixed) if path and net==ca else measured(fixed,path) if path else None,
                            "diagnostics":failed})
    survivors=[row for row in full if row["min_dm_ca_edge_gap_mm"]>=.2-1e-8
               and row["min_dm_and_reserved_dqs_edge_gap_mm"]>=.2-1e-8]
    refined=[row["route"] for row in retries if row["route"] and
             not (row["route"]["ca_self_intersection"] or row["route"]["dm_self_intersection"]) and
             row["route"]["min_dm_ca_edge_gap_mm"]>=.2-1e-8 and
             row["route"]["min_dm_and_reserved_dqs_edge_gap_mm"]>=.2-1e-8]
    best=ranked[0] if ranked else None
    return {"gate_x_mm":cut,"portal_step_mm":.2,"grid_step_mm":pitch,"pathfinding_expanded":nodes,
            "ca_portals_mm":[t for _,t,_ in pooled[ca]],"dm_portals_mm":[t for _,t,_ in pooled[dm]],
            "tested_pairs":checked,"separated_portals":separated,
            "initial_full_geometries":len(survivors),"refined_full_geometries":len(refined),
            "best_initial_conflicting_pair":None if best is None else {
                "ca_portal_mm":best[1],"dm_portal_mm":best[2],"conflicts":best[5],
                "ca_path_mm":best[3],"dm_path_mm":best[4]},
            "best_clear_geometry":min((*survivors,*refined),key=lambda row:
                row["ca"]["length_mm"]+row["dm"]["length_mm"]) if survivors or refined else None,
            "conflict_refinement":retries}

def section_normal_to_diagonal(center):
    t=math.sqrt(.5)
    def rotate(pt):
        x,y=pt
        return t*(x+y),t*(y-x)
    u,v=rotate(center)
    obs=[(uid,net,rotate(a),rotate(b),r,cu,dr) for uid,net,a,b,r,cu,dr in by_net[ca]]
    data=grid.section(("x",u,v-.75,v+.75),obs)
    return {"xy_mm":center,"unit_normal_xy":[-t,t],
            "normal_span_mm":[-.75,.75],"exact_section":data}

result={"board_sha256":base.digest,"source_report_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "rail_ground_guard_mm":.2,"all_drill_guard_mm":.25,"native_ddr_copper_floor_mm":.0762,
        "mutual_trace_center_distance_mm":pair_guard,"track_width_mm":.2,"search_window_mm":scope,
        "terminals_mm":ends,"ca_original_in3":study["native_ca1"]["measure"],
        "reserved_dqs_uuids_and_paths":fixed_reserve,"attempts":[gate_attempt(x) for x in cuts],
        "normal_sections_of_shared_diagonal":[section_normal_to_diagonal(pt)
            for pt in ((35.8,8.9),(36.85,9.95),(37.9,11.0))]}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
