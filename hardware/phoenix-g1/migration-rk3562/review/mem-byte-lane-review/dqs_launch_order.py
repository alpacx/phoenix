"""Read-only joint study of DQ5/DQ6 and both DQS launches at U2."""
import hashlib
import json
import math
from collections import Counter
from itertools import groupby, product

import pcbnew as p

import dqs_neighbor_vias as prior
import dqs_launch as base

net_names = ["LPDDR4_DQ5_B","LPDDR4_DQ6_B",base.n,base.s]
board=base.board
tracks=prior.tracks
c=board.GetConnectivity()
f=p.F_Cu
inside=p.In3_Cu
width=.20
gap=.20
drill_gap=.25
fixed_gate_x=28.40
gate_range=(12.95,14.15)
original={}
for pad in board.FindFootprintByReference("U2").Pads():
    net=pad.GetNetname()
    if net not in net_names:
        continue
    local={base.uid(item):tracks[base.uid(item)] for item in c.GetConnectedItems(pad)
           if base.uid(item) in tracks}
    assert len(local)==2
    via=next(item for item in local.values() if isinstance(item,p.PCB_VIA))
    stub=next(item for item in local.values() if not isinstance(item,p.PCB_VIA))
    assert stub.GetLayer()==f and p.ToMM(stub.GetWidth())==prior.width
    assert {base.mm(stub.GetStart()),base.mm(stub.GetEnd())}=={base.xy(pad),base.xy(via)}
    original[net]={"pad":pad.GetNumber(),"pad_mm":base.xy(pad),"pad_uuid":base.uid(pad),
                   "via_uuid":base.uid(via),"via_mm":base.xy(via),"stub_uuid":base.uid(stub)}

prior.net_names=net_names
prior.replaced=original
prior.fixed={layer:prior.obstacles(layer) for layer in prior.active_layers}
prior.removed_by_net={
    net:{row["via_uuid"],row["stub_uuid"]} for net,row in original.items()
}
prior.removed_all=set.union(*prior.removed_by_net.values())

def via_shadow(site,x):
    r=.225+.1+gap
    delta=abs(site[0]-x)
    if delta>=r:
        return None
    h=math.sqrt(r*r-delta*delta)
    return site[1]-h,site[1]+h

def section(site_a, site_b, x=fixed_gate_x):
    lo,hi=gate_range
    covered=sorted(span for site in (site_a,site_b) if (span:=via_shadow(site,x)) is not None)
    free=[]
    end=lo
    for a,b in covered:
        if b<=lo or a>=hi:
            continue
        if a>end:
            free.append((end,min(a,hi)))
        end=max(end,min(b,hi))
    if end<hi:
        free.append((end,hi))
    return [(round(a,6),round(b,6)) for a,b in free if b>a+1e-8]

def best_span(site_a,site_b):
    return round(max((b-a for a,b in section(site_a,site_b)),default=0),6)

def describe(rep):
    return {"via_xy_mm":rep["via_xy_mm"],"front_path_mm":rep["path_mm"],
            "shift_mm":rep["cost"][0],"front_length_mm":rep["cost"][1],
            "independent_fit":rep["legal_with_other_four_fixed"]}

def constraints(x,y):
    a,path_a=x["via_xy_mm"],x["path_mm"]
    b,path_b=y["via_xy_mm"],y["path_mm"]
    links_a=list(zip(path_a,path_a[1:]))
    links_b=list(zip(path_b,path_b[1:]))
    return [
        ("via_a_to_via_b", math.dist(a,b), .575),
        ("via_b_to_stub_a", min(base.point_segment(b,*link) for link in links_a), .4),
        ("via_a_to_stub_b", min(base.point_segment(a,*link) for link in links_b), .4),
        ("stub_to_stub", min(base.segment_distance(*first,*second)
                            for first in links_a for second in links_b),.1762),
    ]


def evaluate(inherited):
    evaluated={net:prior.assess(net,inherited) for net in net_names}
    stats={}
    for net,(paths,metrics) in evaluated.items():
        legal_sites=sorted({rep["via_xy_mm"] for rep in paths})
        metrics["via_sites_clear_fixed_copper"]=metrics.pop("via_sites_clear_with_dqs")
        del metrics["via_sites_clear_without_dqs_only"], metrics["nearest_sites_before_dqs"]
        stats[net]={"metrics":metrics,"distinct_sites":len(legal_sites),
                    "legal_via_bounds_mm":tuple(op(pt[i] for pt in legal_sites)
                        for op in (min,max) for i in (0,1)) if legal_sites else None,
                    "closest":describe(paths[0]) if paths else None,
                    "site_examples":[describe(row) for row in paths[:12]]}
    pa,pb=[evaluated[net][0] for net in net_names[:2]]
    best=None
    with_span=0
    pair_count=0
    ranked_sections=[]
    for a,b in product(pa,pb):
        size=best_span(a["via_xy_mm"],b["via_xy_mm"])
        if not prior.paths_fit((a["via_xy_mm"],a["path_mm"]),(b["via_xy_mm"],b["path_mm"])):
            continue
        pair_count+=1
        score=(-size,max(a["cost"][0],b["cost"][0]),a["cost"][0]+b["cost"][0])
        ranked_sections.append((score,a,b))
        if size>=.4-1e-8:
            with_span+=1
        if best is None or score<best[0]:
            best=(score,a,b)
    # Anchor-local co-design: keep real fixed obstacles and test both DQS rails through
    # every opening that admits two lines with the required spacing at the cutoff.
    npaths,ppaths=[evaluated[net][0] for net in net_names[2:]]
    patterns=Counter()
    joint=None
    examples={}
    sections_checked=0
    with_front_fit=0
    best_full_section=None
    least_blocked=None
    seen={}
    obst=[row for row in base.near_rectangle(base.obstacles(inside),26,11,30,15.75)
          if base.uid(row[0]) not in prior.removed_all]
    pitches=(.4,.45,.5,.6,.65,.8)
    for dq_rank,a,b in sorted(ranked_sections,key=lambda row:row[0]):
        via_a,via_b=a["via_xy_mm"],b["via_xy_mm"]
        bound=section(via_a,via_b)
        for nr,pr in product(npaths,ppaths):
            four=(a,b,nr,pr)
            compat=all(prior.paths_fit((x["via_xy_mm"],x["path_mm"]),(y["via_xy_mm"],y["path_mm"]))
                       for i,x in enumerate(four) for y in four[i+1:])
            if not compat:
                if -dq_rank[0]>=.4-1e-8:
                    conflicts=[{"nets":[net_names[i],net_names[j]],"rule":label,
                                "distance_mm":round(distance,6),"needed_mm":required,
                                "shortfall_mm":round(required-distance,6)}
                               for i,x in enumerate(four) for j in range(i+1,len(four))
                               for label,distance,required in constraints(x,four[j])
                               if distance<required-1e-8]
                    combined=(len(conflicts),max(c["shortfall_mm"] for c in conflicts),
                              sum(c["shortfall_mm"] for c in conflicts),
                              sum(row["cost"][0] for row in four))
                    if least_blocked is None or combined<least_blocked[0]:
                        least_blocked=(combined,{"conflicts":conflicts,
                            "free_spans_mm":bound,
                            "fanouts":{net:describe(row) for net,row in zip(net_names,four)}})
                continue
            key=tuple(x["via_xy_mm"] for x in four)
            if key in seen:
                continue
            seen[key]=True
            sections_checked+=1
            area=-dq_rank[0]
            if best_full_section is None or (area,-sum(row["cost"][0] for row in four)) > best_full_section[0]:
                best_full_section=((area,-sum(row["cost"][0] for row in four)),
                    {"widest_center_span_mm":area,"free_spans_mm":bound,
                     "fanouts":{net:describe(row) for net,row in zip(net_names,four)}})
            if area>=.4-1e-8:
                with_front_fit+=1
            y_names=sorted((p[1],net[7:-2]) for net,p in zip(net_names,key))
            order=" < ".join(" = ".join(net for _,net in rows)
                             for _,rows in groupby(y_names,key=lambda row:row[0]))
            patterns[order]+=1
            examples.setdefault(order,{net:describe(row) for net,row in zip(net_names,four)})
            for l,h in bound:
                a_i=math.ceil((l-1e-6)/prior.step)
                b_i=math.floor((h+1e-6)/prior.step)
                for k in range(a_i,b_i+1):
                    y=k*prior.step
                    for pitch in pitches:
                        if y+pitch>h+1e-8:
                            continue
                        for polarity in (1,-1):
                            targets=((fixed_gate_x,round(y,6)),(fixed_gate_x,round(y+pitch,6)))[::polarity]
                            ends=key[2:]
                            if base.segment_distance(ends[0],targets[0],ends[1],targets[1])<.4-1e-8:
                                continue
                            if any(base.point_segment(via,start,end)<.525-1e-8
                                   for start,end in zip(ends,targets) for via in key[:2]):
                                continue
                            if any(next(base.hits((net,start,end,width/2,gap,drill_gap),obst),None)
                                   for net,start,end in zip(net_names[2:],ends,targets)):
                                continue
                            if any(base.point_segment(ends[1-i],ends[i],targets[i])<.525-1e-8 for i in (0,1)):
                                continue
                            k_order=tuple(net for _,net in sorted((point[1],net) for net,point in zip(net_names[2:],targets)))
                            if joint is None or sum(row["cost"][0] for row in four)<joint["total_motion_mm"]:
                                joint={"target_order":k_order,"total_motion_mm":sum(row["cost"][0] for row in four),
                                       "fanouts":{net:describe(row) for net,row in zip(net_names,four)},
                                       "direct_in3_paths":{net:(start,end) for net,start,end in zip(net_names[2:],ends,targets)}}
    measurements={"nets":stats,"dq5_dq6_pair_compatible":pair_count,"dq_pairs_with_0p4_gate":with_span,
                  "all_four_front_compatible_distinct_via_layouts_checked":sections_checked,
                  "all_four_front_compatible_distinct_via_layouts_with_0p4_gate":with_front_fit,
                  "widest_gate_with_all_four_front_compatible":best_full_section[1] if best_full_section else None,
                  "least_blocked_front_with_0p4_gate":least_blocked[1] if least_blocked else None,
                  "via_y_orders":dict(sorted(patterns.items())),"y_order_examples":examples,"joint_gate":joint}
    if best:
        result,a,b=best
        measurements["best_dq5_dq6_gate"]={"widest_center_span_mm":-result[0],
                                         "free_spans_mm":section(a["via_xy_mm"],b["via_xy_mm"]),
                                         "fanouts":{net:describe(row) for net,row in zip(net_names,(a,b))}}
    return measurements

a,b=[original[net]["via_mm"] for net in net_names[:2]]
result={"board_sha256":base.digest,"prior_fanouts":original,"gate_x_mm":fixed_gate_x,"gate_y_range_mm":gate_range,
        "baseline_gate_span_mm":best_span(a,b),"baseline_intervals_mm":section(a,b),
        "gate_threshold_mm":.4,
        "minimum_ideal_tangential_expansion_mm":.15,
        "one_via_ideal_lateral_mm":round(math.sqrt(.525**2-(.525-.15)**2),6),
        "both_vias_ideal_equal_lateral_mm":round(math.sqrt(.525**2-(.525-.075)**2),6),
        "options":{"proposed_guards":evaluate(False),
                   "no_regression_for_existing_pair_specific_clearance":evaluate(True)}}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
