"""Read-only local DQ1 escape and restoration search after selective obstacle removal."""
import hashlib
import json
import math
from itertools import combinations, product

import pcbnew as p

import dqs_launch as base
import dqs_neighbor_vias as prior

board=base.board
tracks=prior.tracks
f=p.F_Cu
layers=(f,p.In2_Cu,p.In3_Cu,p.B_Cu)
owner=board.FindFootprintByReference("U1")
target=owner.FindPadByNumber("B8")
net=target.GetNetname()
center=base.xy(target)
assert net=="LPDDR4_DQ1_A" and center==(40.,14.)
neighbors=("A8","B7")
prior.local_boxes=(37.2,11.,42.8,16.75)
prior.active_layers=layers
prior.width=.0762
prior.ddr_pad_copper_clearance=.0762
prior.reach=1.8
fixed={layer:prior.obstacles(layer) for layer in layers}

target_row={"pad":"B8","pad_uuid":base.uid(target),"pad_mm":center,
            "via_uuid":None,"stub_uuid":None,"via_mm":center}
nn={}
for ball in neighbors:
    p0=owner.FindPadByNumber(ball)
    local={base.uid(item):tracks[base.uid(item)] for item in board.GetConnectivity().GetConnectedItems(p0)
           if base.uid(item) in tracks}
    assert len(local)==2
    via=next(item for item in local.values() if isinstance(item,p.PCB_VIA))
    stub=next(item for item in local.values() if item is not via)
    assert stub.GetLayer()==f and p.ToMM(stub.GetWidth())==prior.width
    pad_pos=base.xy(p0)
    via_pos=base.xy(via)
    assert {base.mm(stub.GetStart()),base.mm(stub.GetEnd())}=={pad_pos,via_pos}
    nn[ball]={"net":p0.GetNetname(),"pad":ball,"pad_uuid":base.uid(p0),"pad_mm":pad_pos,
              "via_uuid":base.uid(via),"via_mm":via_pos,"stub_uuid":base.uid(stub),
              "baseline_path_mm":[pad_pos,via_pos],
              "original_f_length_mm":round(math.dist(pad_pos,via_pos),6)}
keys=["dq2_stub","dq2_via","dm_stub","dm_via"]
objects=dict(zip(keys,(nn["A8"]["stub_uuid"],nn["A8"]["via_uuid"],
                       nn["B7"]["stub_uuid"],nn["B7"]["via_uuid"])))

def crown(radius):
    edge=round(radius/.025)
    xy=set()
    for i in range(-edge,edge+1):
        for j in (-edge,edge):
            xy.add((round(center[0]+i*.025,6),round(center[1]+j*.025,6)))
            xy.add((round(center[0]+j*.025,6),round(center[1]+i*.025,6)))
    return sorted(xy)

rings={str(r):crown(r) for r in (.40,.60,.85,1.10)}
all_goals=sorted({xy for ring in rings.values() for xy in ring})

def measurement(path):
    return {"xy_mm":path,"length_mm":round(sum(math.dist(a,b) for a,b in zip(path,path[1:])),6),
            "end_mm":path[-1]}

def trace_probe(ignored,scope=None):
    data=prior.multibend(center,all_goals,fixed[f] if scope is None else scope,
                         set(ignored)|{base.uid(target)},{})
    return {
        label:{"nodes":sum(xy in data for xy in ring),
               "shortest":min((measurement(data[xy]) for xy in ring if xy in data),
                              key=lambda row:row["length_mm"],default=None)}
        for label,ring in rings.items()
    }

def classify(parts):
    drop={objects[key] for key in parts}
    return {"removed_objects":{key:objects[key] for key in parts},
            "bare_front_access":trace_probe(drop)}

cases=[]
for count in range(1,len(keys)+1):
    for selection in combinations(keys,count):
        cases.append(classify(selection))

site_cache={}

def candidate_sites(components):
    key=tuple(components)
    if key in site_cache:
        return site_cache[key]
    removed={objects[k] for k in components}
    prior.net_names=[net]
    prior.replaced={net:target_row}
    prior.removed_all=removed
    prior.removed_by_net={net:removed}
    prior.active_layers=layers
    prior.fixed=fixed
    results,summary=prior.assess(net,False)
    record={"removed_objects":{key:objects[key] for key in components},
            "sites_examined":summary["via_sites_examined"],
            "all_layer_via_sites":summary["via_sites_clear_with_dqs"],
            "via_sites_with_connected_front":len({row["via_xy_mm"] for row in results}),
            "examples":[prior.describe(net,row) for row in results[:4]],
            "closest_blockers":summary["closest_blockers"]}
    site_cache[key]=record,results
    return record,results

restorations=[]
for group,part in (("A8","dq2"),("B7","dm")):
    row=nn[group]
    name=row["net"]
    via_id=row["via_uuid"]
    stub_id=row["stub_uuid"]
    real=[case for case in cases if set(case["removed_objects"])=={f"{part}_via",f"{part}_stub"}][0]
    # Re-cut the same fanout on a different center, to retain a 1.10-mm
    # positive escape probe whenever deleting that group actually opens one.
    trace=real["bare_front_access"]["1.1"]["shortest"]
    if trace is None:
        restorations.append({"group":group,"original_net":name,"omission_escape":None})
        continue
    line=trace["xy_mm"]
    prior.net_names=[name]
    prior.replaced={name:row}
    prior.removed_all={via_id,stub_id}
    prior.removed_by_net={name:{via_id,stub_id}}
    prior.active_layers=layers
    prior.fixed={layer:list(obs) for layer,obs in fixed.items()}
    for a,b in zip(line,line[1:]):
        virtual=prior.obstacle(None,a,b,prior.width/2,0,f,"proposed_dq1")
        virtual["net"]=net
        prior.fixed[f].append(virtual)
    new,metrics=prior.assess(name,True)
    moved=next((prior.describe(name,site) for site in new if site["via_xy_mm"]!=row["via_mm"]),None)
    restorations.append({"group":group,"original_net":name,"omission_escape":trace,
                         "replacement_moved_site":moved,"candidate_count":len(new),
                         "closest_blockers":metrics["closest_blockers"]})

# A contiguous row of 0.50-mm pitch pad centers without routing projected on
# either side is the optimistic pad fence. All other pads remain immutable.
quadrants=[]
for sx,sy in ((-1,-1),(-1,1),(1,-1),(1,1)):
    corners=[(center[0]+x*sx*.5,center[1]+y*sy*.5) for x,y in ((1,0),(0,1),(1,1))]
    actual=[]
    for xy in corners:
        p0=next((p0 for p0 in owner.Pads() if base.xy(p0)==xy),None)
        if p0:
            actual.append({"pad":p0.GetNumber(),"xy_mm":xy,"uuid":base.uid(p0),
                           "size_mm":base.mm(p0.GetSize()),"net":p0.GetNetname()})
    quadrants.append({"axes":[sx,sy],"foreign_corner_pads":actual,"complete":len(actual)==3})

def clearance_at_pad_pitch():
    # Maximum distance to the nearest of three foreign pad centers in each
    # complete quadrant, provided the proposed via is at least 0.30 from B8.
    p=.5
    x=.30/math.sqrt(2)
    max_center_distance=math.hypot(p-x,x)
    needed=.125+.1+.25
    return {"required_drill_center_to_foreign_pad_mm":needed,
            "optimistic_best_center_distance_mm":round(max_center_distance,6),
            "minimum_shortfall_mm":round(needed-max_center_distance,6)}

only_pads=[row for row in fixed[f] if row["kind"]=="pad"]
pads_and_untouched_power=[row for row in fixed[f] if row["kind"]=="pad"
                          or not row["net"] or not row["net"].startswith("LPDDR4_")]
minimums={}
for label in rings:
    viable=[case["removed_objects"] for case in cases
            if case["bare_front_access"][label]["nodes"]]
    minimums[label]=min(map(len,viable),default=None)

via_trials=[]
minimum_usable_opening=None
for count in range(1,len(keys)+1):
    for selection in combinations(keys,count):
        row,_=candidate_sites(selection)
        via_trials.append(row)
    if any(row["via_sites_with_connected_front"] for row in via_trials):
        minimum_usable_opening=count
        break

def compatible(first,second):
    return prior.paths_fit((first["via_xy_mm"],first["path_mm"]),
                           (second["via_xy_mm"],second["path_mm"]))

def true_mutual_clearance(a,b):
    ca,cb=a["via_xy_mm"],b["via_xy_mm"]
    tracks_a=list(zip(a["path_mm"],a["path_mm"][1:]))
    tracks_b=list(zip(b["path_mm"],b["path_mm"][1:]))
    return {"via_centers_mm":round(math.dist(ca,cb),6),
            "via_a_to_trace_b_center_mm":round(min(base.point_segment(ca,*line) for line in tracks_b),6),
            "via_b_to_trace_a_center_mm":round(min(base.point_segment(cb,*line) for line in tracks_a),6),
            "front_trace_center_separation_mm":round(min(base.segment_distance(*x,*y)
                for x in tracks_a for y in tracks_b),6)}

def clearance_rank(gaps):
    guards={"via_centers_mm":.575,"via_a_to_trace_b_center_mm":.3881,
            "via_b_to_trace_a_center_mm":.3881,"front_trace_center_separation_mm":.1524}
    deficits={field:round(guard-gaps[field],6) for field,guard in guards.items()
              if gaps[field]<guard-1e-8}
    peak=max(deficits.values(),default=0.)
    return (peak, sum(deficits.values()),len(deficits)),deficits

def joint_restoration():
    removed=set(objects.values())
    _,dq1_paths=candidate_sites(tuple(keys))
    choices={}
    for ball,row in nn.items():
        name=row["net"]
        prior.net_names=[name]
        prior.replaced={name:row}
        prior.removed_all=removed
        prior.removed_by_net={name:{row["stub_uuid"],row["via_uuid"]}}
        prior.active_layers=layers
        prior.fixed=fixed
        plans,metrics=prior.assess(name,True)
        choices[ball]=(plans,metrics)
    count_by_net={}
    feasible_by_net={}
    for ball,(options,_) in choices.items():
        keep=[(a,b) for a,b in product(dq1_paths,options) if compatible(a,b)]
        count_by_net[ball]={"dq1_distinct_via_centers":len({a["via_xy_mm"] for a,_ in keep}),
                          "instances":len(keep)}
        feasible_by_net[ball]=keep
    viable=[]
    anchors={}
    best_partial={}
    least_conflicting={}
    for key,(options,_) in choices.items():
        best=None
        for a,b in product(dq1_paths,options):
            geometry=true_mutual_clearance(a,b)
            rank,deficits=clearance_rank(geometry)
            score=(*rank,a["cost"][0]+b["cost"][0])
            if best is None or score<best[0]:
                best=(score,{"dq1_fanout":prior.describe(net,a),
                             "neighbor_fanout":prior.describe(nn[key]["net"],b),
                             "mutual":geometry,"shortfall_mm":deficits})
        least_conflicting[key]=best[1] if best else None
    for key,rows in feasible_by_net.items():
        if rows:
            a,b=min(rows,key=lambda pair:sum(row["cost"][0] for row in pair))
            best_partial[key]={"dq1_fanout":prior.describe(net,a),
                               "neighbor_fanout":prior.describe(nn[key]["net"],b),
                               "mutual":true_mutual_clearance(a,b)}
    for d in dq1_paths:
        compatible_dq2=[row for row in choices["A8"][0] if compatible(d,row)]
        compatible_dm=[row for row in choices["B7"][0] if compatible(d,row)]
        for a,b in product(compatible_dq2,compatible_dm):
            if compatible(a,b):
                mouths=d["via_xy_mm"],a["via_xy_mm"],b["via_xy_mm"]
                if mouths not in anchors:
                    anchors[mouths]=True
                    rank=(d["cost"][0],a["cost"][0]+b["cost"][0])
                    viable.append((rank,
                       {"dq1":prior.describe(net,d),"dq2":prior.describe(nn["A8"]["net"],a),
                        "dm0":prior.describe(nn["B7"]["net"],b)}))
    return {"standalone_restoration_via_centers":{ball:len({item["via_xy_mm"] for item in rows})
                                                 for ball,(rows,_) in choices.items()},
            "standalone_restoration_cases":{ball:len(rows) for ball,(rows,_) in choices.items()},
            "partial_pairings":count_by_net,"partial_examples":best_partial,
            "least_conflicting_examples_by_peak_clearance_shortfall":least_conflicting,
            "all_three_distinct_standard_via_layouts":len(viable),
            "best_three":min(viable,key=lambda row:row[0])[1] if viable else None}

result={"board_sha256":base.digest,"u1_locked_and_read_only":True,"u1_b8":target_row,
        "dq2_and_dm_existing_front_fanouts":nn,
        "omission_counts_for_bare_trace":minimums,"all_selective_omissions":cases,
        "standard_via_opening_trials_in_minimum_cardinality_order":via_trials,
        "minimum_usable_opening_object_count":minimum_usable_opening,
        "via_centers_after_all_four_omissions":candidate_sites(tuple(keys))[0],
        "joint_three_front_fanout_restoration":joint_restoration(),
        "original_fanout_restoration":restorations,
        "pad_only_upper_bound_screen":trace_probe(set(),only_pads),
        "pads_and_power_ground_untouched_upper_bound_screen":trace_probe(set(),pads_and_untouched_power),
        "bga_pad_fence":{"quadrants":quadrants,"through_via_center_limit":clearance_at_pad_pitch()}}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
