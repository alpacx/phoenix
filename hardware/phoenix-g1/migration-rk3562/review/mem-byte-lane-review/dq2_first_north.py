"""Read-only north-going DQ2-first fanout and selective EXP_GPIO1 restoration test."""
import hashlib
import json
import math
from itertools import product

import pcbnew as p

import dqs_launch as base
import dqs_neighbor_vias as prior
import dm0_u1_access as fit

board=base.board
tracks=prior.tracks
origin=base.review/"dq1-u1-fanout-restore.json"
previous=json.loads(origin.read_text())
assert previous["board_sha256"]==base.digest
target=previous["u1_b8"]
old=previous["dq2_and_dm_existing_front_fanouts"]
dq1,dq2,dm="LPDDR4_DQ1_A","LPDDR4_DQ2_A","LPDDR4_DM0_A"
exp="EXP_GPIO1"
exp_uuid="58877b57-bd40-4857-90e0-ca1e703fd44f"
old_segment=tracks[exp_uuid]
assert old_segment.GetLayer()==p.In2_Cu and old_segment.GetNetname()==exp
exp_ends=sorted((base.mm(old_segment.GetStart()),base.mm(old_segment.GetEnd())))
a,b=exp_ends
assert a==(38.875,12.45) and b==(47.7,12.45)
splice=(42.25,12.45)
native_width=p.ToMM(old_segment.GetWidth())
assert native_width==.20
removals=set(key for row in old.values() for key in (row["via_uuid"],row["stub_uuid"]))
rows={dq1:target,dq2:old["A8"],dm:old["B7"]}
for row in rows.values():
    for field in ("pad_mm","via_mm"):
        row[field]=tuple(row[field])
    if "baseline_path_mm" in row:
        row["baseline_path_mm"]=tuple(map(tuple,row["baseline_path_mm"]))
assert all(base.uid(board.FindFootprintByReference("U1").FindPadByNumber(row["pad"]))==row["pad_uuid"]
           for row in rows.values())
front=p.F_Cu
active=(front,p.In2_Cu,p.In3_Cu,p.B_Cu)
prior.local_boxes=(37.2,10.75,43.,16.8)
prior.active_layers=active
prior.reach=1.8
prior.width=.0762
prior.ddr_pad_copper_clearance=.0762
fixed={layer:prior.obstacles(layer) for layer in active}

def compatible(first,second):
    return prior.paths_fit((first["via_xy_mm"],first["path_mm"]),
                           (second["via_xy_mm"],second["path_mm"]))

def build_candidate_pool():
    proposals={}
    for name,row in rows.items():
        prior.net_names=[name]
        prior.replaced={name:row}
        prior.removed_all=removals|{exp_uuid}
        prior.removed_by_net={name:set() if name==dq1 else {row["via_uuid"],row["stub_uuid"]}}
        prior.active_layers=active
        prior.fixed=fixed
        plans,_=prior.assess(name,name!=dq1)
        proposals[name]=plans
    return proposals

def estimate(proposals):
    north=[entry for entry in proposals[dq2] if entry["via_xy_mm"][1]<=13.10+1e-8]
    dqpairs={}
    triples={}
    dm_center_masks={}
    mask_routes=proposals[dm]
    center_ids={point:index for index,point in enumerate(sorted(
        {entry["via_xy_mm"] for entry in mask_routes}))}
    center_bits=[1<<center_ids[entry["via_xy_mm"]] for entry in mask_routes]
    routes_to_sites={}
    dq1_dm_masks={}
    for earlier in north:
        first_mask=sum(1<<index for index,row in enumerate(mask_routes) if compatible(earlier,row))
        for index,new in enumerate(proposals[dq1]):
            if not compatible(earlier,new):
                continue
            key=earlier["via_xy_mm"],new["via_xy_mm"]
            score=earlier["cost"][0]+new["cost"][0],earlier["cost"][1]+new["cost"][1]
            if key not in dqpairs or score<dqpairs[key][0]:
                dqpairs[key]=score,earlier,new
            if index not in dq1_dm_masks:
                dq1_dm_masks[index]=sum(1<<i for i,row in enumerate(mask_routes) if compatible(new,row))
            common=first_mask & dq1_dm_masks[index]
            if not common:
                continue
            if common not in routes_to_sites:
                bits=0
                remaining=common
                while remaining:
                    bit=remaining & -remaining
                    bits|=center_bits[bit.bit_length()-1]
                    remaining^=bit
                routes_to_sites[common]=bits
            dm_center_masks[key]=dm_center_masks.get(key,0)|routes_to_sites[common]
            ordered_first=(common & -common).bit_length()-1
            mask=mask_routes[ordered_first]
            rank=score[0]+mask["cost"][0],score[1]+mask["cost"][1]
            if key not in triples or rank<triples[key][0]:
                triples[key]=rank,earlier,new,mask
    data={
        "standalone_centers":{name:len({item["via_xy_mm"] for item in opts}) for name,opts in proposals.items()},
        "dq2_north_via_centers":len({item["via_xy_mm"] for item in north}),
        "compatible_dq2_first_pair_centers":len(dqpairs),
        "compatible_full_three_centers":sum(bin(mask).count("1") for mask in dm_center_masks.values()),
    }
    if north:
        data["nearest_dq2_north"]=prior.describe(dq2,north[0])
    if dqpairs:
        best=min(dqpairs.values(),key=lambda row:row[0])
        data["best_dq2_first_pair"]={name:prior.describe(name,item)
                                    for name,item in zip((dq2,dq1),best[1:])}
    if triples:
        best=min(triples.values(),key=lambda row:row[0])
        data["best_triple"]={name:prior.describe(name,item)
                              for name,item in zip((dq2,dq1,dm),best[1:])}
    return data,dqpairs,triples

def route_obstacles(layer,net,ignored=()):
    output=[]
    for uid,item in tracks.items():
        name=item.GetNetname()
        if uid in ignored or name==net:
            continue
        if isinstance(item,p.PCB_VIA):
            c=d=base.xy(item)
            cu=p.ToMM(item.GetWidth(layer))/2 if item.FlashLayer(layer) else 0
            dr=p.ToMM(item.GetDrillValue())/2
        elif item.GetLayer()==layer and not isinstance(item,p.PCB_ARC):
            c,d=base.mm(item.GetStart()),base.mm(item.GetEnd())
            cu=p.ToMM(item.GetWidth())/2
            dr=0
        else:
            continue
        # The EXP_GPIO1 restoration keeps full clearance toward all
        # foreign copper; the optional DQ trunk comparison is also strict.
        r=max((cu+.1+.2) if cu else 0,(dr+.1+.25) if dr else 0)
        output.append((uid,name,c,d,r,cu,dr))
    return output

def plane_metric(path,reference):
    copper=[z.GetFilledPolysList(reference) for z in board.Zones()
            if z.GetNetname()=="GND" and z.HasFilledPolysForLayer(reference)]
    assert copper
    total=void=run=max_run=0.
    for a0,b0 in zip(path,path[1:]):
        length=math.dist(a0,b0)
        total+=length
        count=math.ceil(length/.025)
        for k in range(count):
            frac=(k+.5)/count
            pt=p.VECTOR2I(*(round((x+(y-x)*frac)*1000000) for x,y in zip(a0,b0)))
            if any(poly.Contains(pt) for poly in copper):
                run=0.
            else:
                void+=length/count
                run+=length/count
                max_run=max(max_run,run)
    return {"xy_mm":path,"reference":board.GetLayerName(reference),"length_mm":round(total,6),
            "uncovered_mm":round(void,6),"maximum_gap_mm":round(max_run,6)}

open_sites=build_candidate_pool()
native_sites={name:[row for row in choices if base.point_segment(row["via_xy_mm"],a,b)>=.525-1e-8]
              for name,choices in open_sites.items()}
without,pairs,triples=estimate(open_sites)
with_exp,_,_=estimate(native_sites)

def select_restoration_examples():
    held=[]
    available={name:{r["via_xy_mm"] for r in native_sites[name]} for name in rows}
    if triples:
        for index,row in enumerate(sorted(triples.values(),key=lambda item:item[0])[:4]):
            held.append((f"joint_triple_{index}",{name:item for name,item in zip((dq2,dq1,dm),row[1:])}))
    if pairs:
        for index,row in enumerate(sorted(pairs.values(),key=lambda item:item[0])[:4]):
            held.append((f"joint_pair_{index}",{name:item for name,item in zip((dq2,dq1),row[1:])}))
    for name in (dq2,dq1):
        newly=[row for row in open_sites[name]
               if row["via_xy_mm"] not in available[name] and row["via_xy_mm"][1]<=13.1]
        if newly:
            held.append((f"{name}_new_site_in_isolation",{name:newly[0]}))
    return held

def restoration(study_name,fans):
    add=[]
    for name,row in fans.items():
        point=row["via_xy_mm"]
        add.append(("new-"+name,name,point,point,.525,.225,.1))
    candidates={}
    for side,limits in (("north",(38.875,10.75,42.25,12.45)),
                        ("south",(38.875,12.45,42.25,14.55))):
        path,blocked=fit.find(a,splice,[*route_obstacles(p.In2_Cu,exp,removals|{exp_uuid}),*add],limits)
        candidates[side]={"route":plane_metric([*path,b],p.In1_Cu) if path else None,
                          "diagnostics":blocked}
    return {"name":study_name,"selected_front_fanouts":{name:prior.describe(name,row) for name,row in fans.items()},
            "splice_mm":splice,"restoration":candidates}

exp_tests=[restoration(name,opts) for name,opts in select_restoration_examples()]

# Independent control: existing DQ2_A through-vias are fixed and DQ1/DM0 reconstructions
# are absent. Compare a signal trunk on In2 and In3 without proposing a layer change.
def independent_dq2():
    pad=board.FindFootprintByReference("U2").FindPadByNumber("E2")
    assert pad.GetNetname()==dq2
    group={base.uid(item) for item in board.GetConnectivity().GetConnectedItems(pad)}
    origins=[base.xy(item) for uid,item in tracks.items() if uid in group and isinstance(item,p.PCB_VIA)]
    assert len(origins)==1
    destination=tuple(old["A8"]["via_mm"])
    stats={}
    for layer,reference in ((p.In2_Cu,p.In1_Cu),(p.In3_Cu,p.In4_Cu)):
        path,fail=fit.find(origins[0],destination,route_obstacles(layer,dq2),(22.25,.35,42.0,19.5))
        stats[board.GetLayerName(layer)]={"route":plane_metric(path,reference) if path else None,
                                         "diagnostics":fail}
    return {"terminals_mm":[origins[0],destination],"layers":stats}

def segments(path):
    return zip(path,path[1:])

def geometry_pairs(fanouts):
    data={}
    for index,name in enumerate((dq2,dq1,dm)):
        one=fanouts[name]
        for other in (dq2,dq1,dm)[index+1:]:
            two=fanouts[other]
            v,w=one["via_xy_mm"],two["via_xy_mm"]
            u_path=one["path_mm"]
            v_path=two["path_mm"]
            data[f"{name}/{other}"]={
                "via_center_separation_mm":round(math.dist(v,w),6),
                "minimum_via_to_other_stub_center_mm":round(min(
                    min(base.point_segment(v,a,b) for a,b in segments(v_path)),
                    min(base.point_segment(w,a,b) for a,b in segments(u_path))),6),
                "front_trace_edge_gap_mm":round(min(base.segment_distance(a,b,c,d)
                    for a,b in segments(u_path) for c,d in segments(v_path))-.0762,6),
            }
    return data

def corroborate_restored_triples():
    output=[]
    fixed_dqs=[
        ("DQS-reserve-P","LPDDR4_DQS0P_A",(34.2,11.25),(37.5,11.25),.4,.1,0),
        ("DQS-reserve-N","LPDDR4_DQS0N_A",(34.2,11.65),(37.5,11.65),.4,.1,0),
    ]
    published_file=base.review/"dm0-u1-access.json"
    dm_data=json.loads(published_file.read_text())
    assert dm_data["board_sha256"]==base.digest
    published=dm_data["existing_stubs_ddr_copper_floor_sensitivity"][
        "best_by_length_without_reverse_join"]["demonstrated_to_west_end"]
    route_goal=tuple(published["xy_mm"][-1])
    for trial in exp_tests:
        if not trial["name"].startswith("joint_triple"):
            continue
        restored=trial["restoration"]["north"]["route"]
        if restored is None:
            continue
        fans=trial["selected_front_fanouts"]
        extra=[]
        exp_gap={}
        for name,row in fans.items():
            pos=row["via_xy_mm"]
            distance=min(base.point_segment(pos,a,b) for a,b in segments(restored["xy_mm"]))
            exp_gap[name]={"copper_gap_mm":round(distance-.225-.1,6),
                           "drill_gap_mm":round(distance-.1-.1,6)}
            if name!=dm:
                extra.append(("new-"+name,name,pos,pos,.45,.225,.1))
        obs=route_obstacles(p.In3_Cu,dm,removals)
        # Match the previously documented experimental LPDDR4 screen on
        # retained signal copper while preserving rail, hole and DQS guards.
        relaxed=[]
        for uid,name,a,b,r,cu,dr in obs:
            if name.startswith("LPDDR4_"):
                r=max(cu+.1+.0762 if cu else 0,dr+.1+.25 if dr else 0)
            relaxed.append((uid,name,a,b,r,cu,dr))
        p0=fans[dm]["via_xy_mm"]
        route,issue=fit.find(p0,route_goal,[*relaxed,*extra,*fixed_dqs],(33.75,10.75,42.5,16.75))
        assembled=None
        if route:
            assembled=plane_metric(route,p.In4_Cu)
            assembled["edge_gap_to_reserved_dqs_mm"]=round(min(base.segment_distance(a,b,c,d)-.2
                for a,b in segments(route) for _,_,c,d,*_ in fixed_dqs),6)
            assembled["closest_projection_to_exp_in2_mm"]=round(min(base.segment_distance(a,b,c,d)
                for a,b in segments(route) for c,d in segments(restored["xy_mm"])),6)
        output.append({"trial":trial["name"],"front_pair_margins":geometry_pairs(fans),
                       "exp_to_new_barrel_gaps":exp_gap,"dm0_to_published_west_mouth":assembled,
                       "dm0_access_diagnostics":issue})
    return {"published_dm_u1_sha256":hashlib.sha256(published_file.read_bytes()).hexdigest(),
            "published_dm_reference":published,"checked":output}

result={"board_sha256":base.digest,"source_report_sha256":hashlib.sha256(origin.read_bytes()).hexdigest(),
        "north_gate_max_y_mm":13.10,"exp_uuid":exp_uuid,"exp_original_ends_mm":exp_ends,
        "exp_native_reference":plane_metric(exp_ends,p.In1_Cu),
        "dq2_first_existing_exp":with_exp,"dq2_first_exp_selected_segment_omitted":without,
        "attempts_to_restore_exp":exp_tests,"restored_triples_with_dm_and_exp_margins":corroborate_restored_triples(),
        "independent_existing_dq2_standard_vias":independent_dq2()}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
