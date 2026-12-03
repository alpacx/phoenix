"""Read-only standard-via corridor study for the channel A byte with most launches."""
import hashlib
import heapq
import json
import math
import sys
from itertools import combinations

import numpy as np
import pcbnew as p

import dqs_alt_gate as grid
import dqs_launch as base

layer=p.In3_Cu
plane=p.In4_Cu
width=.20
copper=.20
hole=.25
gate_step=.025
bounds=(22.25,.25,42.00,18.75)
grid.STEP=gate_step
grid.xmin,grid.ymin,grid.xmax,grid.ymax=bounds
grid.size=grid.xcount,grid.ycount=tuple(round((hi-lo)/gate_step)+1 for lo,hi in (
    (bounds[0],bounds[2]),(bounds[1],bounds[3])))
grid.X,grid.Y=[np.arange(k)*gate_step+origin for k,origin in zip(grid.size,bounds)]

raw=[]
via_map={}
for item in base.board.GetTracks():
    isvia=isinstance(item,p.PCB_VIA)
    if isvia:
        uid=base.uid(item)
        via_map[uid]=item
        a=b=base.xy(item)
        r=p.ToMM(item.GetWidth(layer))/2 if item.FlashLayer(layer) else 0
        d=p.ToMM(item.GetDrillValue())/2
    elif item.GetLayer()==layer and not isinstance(item,p.PCB_ARC):
        uid=base.uid(item)
        a,b=base.mm(item.GetStart()),base.mm(item.GetEnd())
        r=p.ToMM(item.GetWidth())/2
        d=0
    else:
        continue
    if not (min(a[0],b[0])<=bounds[2]+1 and min(a[1],b[1])<=bounds[3]+1
            and max(a[0],b[0])>=bounds[0]-1 and max(a[1],b[1])>=bounds[1]-1):
        continue
    raw.append((uid,item.GetNetname(),a,b,grid.radius(r,d),r,d))

def obstacles(net=None,exclude=(),half=width/2):
    return [(uid,name,a,b,max(r+half+copper if r else 0,d+half+hole if d else 0),r,d)
            for uid,name,a,b,_,r,d in raw if uid not in exclude and name!=net]

def obstacles_at(net,a,b,exclude=()):
    result=[]
    for uid,name,c,d,r,cu,diam in obstacles(net,exclude):
        distance=base.segment_distance(a,b,c,d)
        if distance<r-1e-8:
            result.append({"net":name,"uuid":uid,"xy_mm":[c,d],
                           "edge_copper_gap_mm":round(distance-cu-width/2,6) if cu else None,
                           "edge_drill_gap_mm":round(distance-diam-width/2,6) if diam else None,
                           "shortfall_mm":round(r-distance,6)})
    return result

inventory=json.load(open(sys.argv[1]))
choices={}
for label in ("byte-0-A","byte-1-A"):
    lanes=[]
    for row in inventory["rows"]:
        if row["group"]!=label:
            continue
        net=row["net"]
        results={}
        for side in ("u2","u1"):
            actual=[]
            for via in row[f"{side}_group_vias"]:
                key=via["uuid"]
                item=via_map[key]
                pos=tuple(via["xy_mm"])
                assert pos==base.xy(item) and item.GetNetname()==net
                dimensions=[p.ToMM(item.GetWidth(p.F_Cu)),p.ToMM(item.GetDrillValue())]
                assert item.TopLayer()==p.F_Cu and item.BottomLayer()==p.B_Cu
                actual.append({"via_mm":pos,"uuid":key,"nominal_land_and_drill_mm":dimensions,
                               "launch_clearance_blockers":obstacles_at(net,pos,pos)})
            results[side]={"pad":row[f"pad_{side}"],"pad_mm":row[f"pad_{side}_xy_mm"],"vias":actual}
        lanes.append({"net":net,"ends":results,"dual_existing_standard_launches":all(
            len(results[side]["vias"])==1 and results[side]["vias"][0]["nominal_land_and_drill_mm"]==[.45,.2]
            and not results[side]["vias"][0]["launch_clearance_blockers"] for side in results)})
    choices[label]={"via_compatibility_count":sum(row["dual_existing_standard_launches"] for row in lanes),
                    "signals":lanes}
chosen=max(choices,key=lambda key:choices[key]["via_compatibility_count"])
assert chosen=="byte-0-A"
n,pair_p="LPDDR4_DQS0N_A","LPDDR4_DQS0P_A"
records={row["net"]:row["ends"] for row in choices[chosen]["signals"]}
pair_order=(pair_p,n)
via_pos={side:{net:tuple(records[net][side]["vias"][0]["via_mm"]) for net in pair_order}
         for side in ("u2","u1")}
pair_ids={entry["uuid"] for side in ("u2","u1") for net in pair_order for entry in records[net][side]["vias"]}
centers={side:tuple(sum(x)/2 for x in zip(*(data[net] for net in pair_order))) for side,data in via_pos.items()}
fixed_pair=obstacles(exclude=pair_ids)

# Use the conservative envelope of the pair away from the straight launch tapers.
envelope_half=width/2+.20
envelope=obstacles(exclude=pair_ids,half=envelope_half)

GATES={
    "west_of_u2":("x",25.80,1.00,7.00),
    "north_of_u2":("y",2.00,25.00,33.00),
    "u2_east_upper":("x",28.40,.50,3.00),
    "upper_trunk":("x",30.50,1.00,6.00),
    "between_packages_upper":("x",34.20,1.25,7.00),
    "between_packages_middle":("x",35.00,8.00,15.00),
}
grid.gates=GATES
grid.nets=pair_order
grid.starts=via_pos["u2"]
grid.pitches=(.40,.45,.55,.65,.80,1.00)

def simpl(path):
    if len(path)<3:
        return path
    keep=[path[0]]
    keep.extend(b for a,b,c in zip(path,path[1:],path[2:]) if abs(base.signed_area(a,b,c))>1e-8)
    return keep+[path[-1]]

def first_path(start,finish,obs,report=None):
    d=np.hypot(grid.X-finish[0],0)[:,None]**2+(grid.Y[None,:]-finish[1])**2
    target_dist=np.sqrt(d)
    mask=grid.raster(obs)
    safe=grid.raster([(uid,name,a,b,r+gate_step*math.sqrt(2)+1e-8,cu,dr)
                      for uid,name,a,b,r,cu,dr in obs])
    source,target=grid.to_key(start),grid.to_key(finish)
    world=lambda key:start if key==source else finish if key==target else grid.to_xy(key)
    by_cell={}
    for row in obs:
        _,_,a,b,r,*_=row
        for x in range(math.floor(min(a[0],b[0])-r),math.floor(max(a[0],b[0])+r)+1):
            for y in range(math.floor(min(a[1],b[1])-r),math.floor(max(a[1],b[1])+r)+1):
                by_cell.setdefault((x,y),[]).append(row)

    def valid(a,b):
        blockers={row for x in range(math.floor(min(a[0],b[0])),math.floor(max(a[0],b[0]))+1)
                  for y in range(math.floor(min(a[1],b[1])),math.floor(max(a[1],b[1]))+1)
                  for row in by_cell.get((x,y),())}
        return all(base.segment_distance(a,b,c,d)>=r-1e-8 for _,_,c,d,r,*_ in blockers)

    if not (valid(start,start) and valid(finish,finish)):
        if report is not None:
            report["launch_clear"]=valid(start,start)
            report["target_clear"]=valid(finish,finish)
        return None
    distance={source:0.}
    previous={}
    queue=[(float(target_dist[source]),0.,source)]
    while queue:
        _,cost,key=heapq.heappop(queue)
        if cost>distance[key]+1e-9:
            continue
        if key==target:
            sequence=[finish]
            while key!=source:
                key=previous[key]
                sequence.append(start if key==source else grid.to_xy(key))
            sequence=simpl(sequence[::-1])
            assert all(valid(a,b) for a,b in zip(sequence,sequence[1:]))
            return sequence
        x,y=key
        for dx,dy in grid.moves:
            dest=x+dx,y+dy
            if not (0<=dest[0]<grid.xcount and 0<=dest[1]<grid.ycount and (dest==target or mask[dest])):
                continue
            a,b=world(key),world(dest)
            cost2=cost+math.dist(a,b)
            if cost2>=distance.get(dest,math.inf)-1e-10:
                continue
            # Verify local segment clearance exactly, including each endpoint.
            if (key==source or dest==target or not (safe[key] or safe[dest])) and not valid(a,b):
                continue
            distance[dest]=cost2
            previous[dest]=key
            heapq.heappush(queue,(cost2+float(target_dist[dest]),cost2,dest))
    if report is not None:
        point=min((world(key) for key in distance),key=lambda pt:(math.dist(pt,finish),pt))
        xs,ys=zip(*(world(key) for key in distance))
        blocks=[]
        for uid,net,c,d,r,cu,dr in obs:
            actual=base.segment_distance(point,finish,c,d)
            if actual<r-1e-8:
                blocks.append({"net":net,"uuid":uid,"xy_mm":[c,d],
                               "clearance_shortfall_mm":round(r-actual,6)})
        report.update({"reachable_nodes":len(distance),
                       "reachable_bounds_mm":[min(xs),min(ys),max(xs),max(ys)],
                       "closest_reachable_node_mm":point,
                       "distance_remaining_mm":round(math.dist(point,finish),6),
                       "direct_remainder_blockers":blocks})
    return None

fills=[z.GetFilledPolysList(plane) for z in base.board.Zones()
       if z.GetNetname()=="GND" and z.HasFilledPolysForLayer(plane)]
def path_measure(path):
    uncovered=current=longest=total=0.
    for a,b in zip(path,path[1:]):
        length=math.dist(a,b)
        total+=length
        count=math.ceil(length/.025)
        for i in range(count):
            frac=(i+.5)/count
            pt=p.VECTOR2I(*(round((x+(y-x)*frac)*1000000) for x,y in zip(a,b)))
            if any(fill.Contains(pt) for fill in fills):
                current=0
            else:
                uncovered+=length/count
                current+=length/count
                longest=max(longest,current)
    return {"xy_mm":path,"length_mm":round(total,4),
            "uncovered_mm":round(uncovered,4),"longest_uncovered_run_mm":round(longest,4)}

individual={}
for row in choices[chosen]["signals"]:
    net=row["net"]
    if not row["dual_existing_standard_launches"]:
        continue
    a,b=(tuple(row["ends"][side]["vias"][0]["via_mm"]) for side in ("u2","u1"))
    independent=first_path(a,b,obstacles(net=net))
    individual[net]={"direct_length_mm":round(math.dist(a,b),5),"direct_blockers":obstacles_at(net,a,b),
                     "independent_exact_grid_route":path_measure(independent) if independent else None}

def pair_gap(path1,path2):
    return round(min(base.segment_distance(a,b,c,d) for a,b in zip(path1,path1[1:])
                 for c,d in zip(path2,path2[1:]))-width,6)

pairs={}
for (first,data1),(second,data2) in combinations(individual.items(),2):
    a,b=data1["independent_exact_grid_route"],data2["independent_exact_grid_route"]
    if a and b:
        gap=pair_gap(a["xy_mm"],b["xy_mm"])
        if gap<copper:
            pairs[f"{first} + {second}"]=gap

measures={}
for axis,c,lo,hi in (
    ("x",28.4,1.5,7.0),("x",29.3,1.5,7.0),("x",30.5,1.5,7.0),
    ("x",34.2,1.5,16.0),("x",35.,8.,15.),("x",36.,8.,16.),("x",37.5,9.,17.),
    ("x",39.2,12.,17.),
):
    probe=(axis,c,lo,hi)
    measures[str(c)]={
        "slice":probe,
        "pair_without_own_vias":grid.section(probe,fixed_pair),
        "lane_all_existing_vias":grid.section(probe,obstacles()),
    }

def continuous_horizontal_band(x0,x1,y0,y1,obs):
    shadows=[]
    for uid,net,a,b,r,*_ in obs:
        if max(a[0],b[0])+r<x0 or min(a[0],b[0])-r>x1:
            continue
        lo=max(y0,min(a[1],b[1])-r)
        hi=min(y1,max(a[1],b[1])+r)
        if lo>=hi:
            continue
        def dist(y):
            return base.segment_distance((x0,y),(x1,y),a,b)
        left,right=lo,hi
        for _ in range(38):
            s1=(2*left+right)/3
            s2=(left+2*right)/3
            if dist(s1)<dist(s2):right=s2
            else:left=s1
        mid=(left+right)/2
        if dist(mid)>=r-1e-8:
            continue
        if dist(lo)>r:
            left,right=lo,mid
            for _ in range(30):
                test=(left+right)/2
                if dist(test)>r:left=test
                else:right=test
            lo=right
        if dist(hi)>r:
            left,right=mid,hi
            for _ in range(30):
                test=(left+right)/2
                if dist(test)>r:right=test
                else:left=test
            hi=left
        shadows.append((lo,hi,uid,net))
    free=[]
    last=y0
    before=None
    for lo,hi,uid,net in sorted(shadows):
        if lo>last+1e-8:
            free.append((last,lo,before,(uid,net)))
        if hi>last:
            last,before=hi,(uid,net)
    if last<y1-1e-8:
        free.append((last,y1,before,None))
    return [{"y_mm":[round(lo,6),round(hi,6)],"center_span_mm":round(hi-lo,6),
             "bounded_by":[start,end],"number_of_0p2_tracks_with_0p2_gap":1+math.floor((hi-lo+1e-8)/.4)}
            for lo,hi,start,end in free]

def trunk():
    x0,x1=34.2,37.5
    lines={pair_p:11.25,n:11.65,"LPDDR4_DM0_A":12.05}
    spans=continuous_horizontal_band(x0,x1,1.5,18.75,obstacles())
    packed=[]
    for row in spans:
        y0,y1=row["y_mm"]
        y=max(y0,packed[-1]+.4) if packed else y0
        while y<=y1+1e-8:
            packed.append(round(y,6))
            y+=.4
    selected={}
    for net,y in lines.items():
        a,b=(x0,y),(x1,y)
        reserve=[]
        for uid,foreign,c,d,r,cu,dr in obstacles():
            distance=base.segment_distance(a,b,c,d)
            reserve.append({"uuid":uid,"net":foreign,"eq_keepout_margin_mm":round(distance-r,6),
                            "copper_gap_mm":round(distance-cu-width/2,6) if cu else None,
                            "drill_gap_mm":round(distance-dr-width/2,6) if dr else None})
        assert min(row["eq_keepout_margin_mm"] for row in reserve)>=-1e-7
        run={"trunk":path_measure([a,b]),"nearest_blockers":sorted(reserve,key=lambda o:o["eq_keepout_margin_mm"])[:4]}
        for domain,side,gate in (("from_u2","u2",a),("from_u1","u1",b)):
            end=tuple(records[net][side]["vias"][0]["via_mm"])
            diagnostics={}
            access=first_path(end,gate,obstacles(net=net),diagnostics)
            run[domain]={"route":path_measure(access) if access else None,"diagnostics":diagnostics}
        selected[net]=run
    return {"x_mm":[x0,x1],"longitudinal_band_y_range_mm":[1.5,18.75],
            "common_horizontal_center_bands":spans,"maximum_horizontal_tracks_across_bands":len(packed),
            "packed_centers_example_mm":packed,"routed_straight_slot":selected}

local_graph=grid.pair_search(fixed_pair,list(GATES),center_bounds=(23.5,.5,35.25,9.0),state_limit=35000)
local_graph["gates"]={
    name:{**item,"paths":{net:path_measure(simpl(route)) for net,route in item["paths"].items()}}
    for name,item in local_graph["gates"].items()
}
envelope_path=first_path(centers["u2"],centers["u1"],envelope)
result={
    "board_sha256":base.digest,"layer":base.board.GetLayerName(layer),"study_bounds_mm":bounds,
    "grid_mm":gate_step,"pair_track_width_mm":width,"selected":chosen,"launch_inventory":choices,
    "lane_pack_required_center_span_mm":round(10*(width+copper),6),
    "original_dqs_via_order_from_low_to_high_y":pair_order,
    "dqs_pair_reference_in4_envelope_centerline":path_measure(envelope_path) if envelope_path else None,
    "dqs_pair_local_standard_via_gates":local_graph,
    "dqs_pair_local_gate_definitions_mm":GATES,
    "individual_screen":individual,
    "individual_routes_pair_gap_conflicts":pairs,
    "cross_sections":measures,
    "center_corridor_three_trace_geometry":trunk(),
}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
