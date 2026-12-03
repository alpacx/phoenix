"""Read-only co-routing study for DM0_A and a selective CA1_A diversion."""
import hashlib
import json
import math

import pcbnew as p

import dqs_launch as base
import dm0_u1_access as fit

board=base.board
tracks=fit.tracks
dm,ca="LPDDR4_DM0_A","LPDDR4_A1_A"
inner=p.In3_Cu
bounds=(22.25,.35,44.25,19.5)
joins=(fit.memory_via,fit.far_gate)
width=.20
copper=.20
ddr_copper=.0762
hole=.25

source=base.review/"dm0-u1-access.json"
u1_record=json.loads(source.read_text())
assert u1_record["board_sha256"]==base.digest
best_u1=u1_record["existing_stubs_ddr_copper_floor_sensitivity"]["best_by_length_without_reverse_join"]
u1_points=tuple(tuple(v) for v in best_u1["demonstrated_to_west_end"]["xy_mm"])
assert u1_points[-1]==joins[1]

def links(path):
    return zip(path,path[1:])

paths_reserved=[
    ("reserved_dqs_p","LPDDR4_DQS0P_A",(34.2,11.25),(37.5,11.25),.4,.1,0),
    ("reserved_dqs_n","LPDDR4_DQS0N_A",(34.2,11.65),(37.5,11.65),.4,.1,0),
]

def inventory_ca():
    pads={}
    conn=board.GetConnectivity()
    for ref,ball in (("U2","J2"),("U1","A10")):
        pad=board.FindFootprintByReference(ref).FindPadByNumber(ball)
        assert pad.GetNetname()==ca
        pads[ref]=pad
    group={base.uid(item) for item in conn.GetConnectedItems(pads["U2"])}
    assert base.uid(pads["U1"]) in group
    assert group=={base.uid(item) for item in conn.GetConnectedItems(pads["U1"])}
    vias=[t for t in tracks.values() if base.uid(t) in group and isinstance(t,p.PCB_VIA)]
    assert len(vias)==2
    via_positions=sorted(base.xy(via) for via in vias)
    all_segments={base.uid(t):{base.mm(t.GetStart()),base.mm(t.GetEnd())}
                  for t in tracks.values()
                  if base.uid(t) in group and not isinstance(t,p.PCB_VIA) and t.GetLayer()==inner}
    native=list(via_positions[:1])
    ids=[]
    while all_segments:
        choices=[(uid,ends) for uid,ends in all_segments.items() if native[-1] in ends]
        assert len(choices)==1
        uid,ends=choices[0]
        ids.append(uid)
        native.append(next(iter(ends-{native[-1]})))
        del all_segments[uid]
    assert native[-1]==via_positions[-1]
    return {"pads":{"U2.J2":base.xy(pads["U2"]),"U1.A10":base.xy(pads["U1"])},
            "via_uuids":[base.uid(via) for via in vias],"native_in3_segment_uuids":ids,
            "native_in3_mm":native,"measure":fit.measure(native)}

ca_record=inventory_ca()
native=ca_record["native_in3_mm"]
ids=ca_record["native_in3_segment_uuids"]

def obstacles(net,omitted=(),ddr_min=copper,extra=(),route_layer=inner):
    found=[]
    for uid,item in tracks.items():
        name=item.GetNetname()
        if uid in omitted or name==net:
            continue
        if isinstance(item,p.PCB_VIA):
            a=b=base.xy(item)
            cu=p.ToMM(item.GetWidth(route_layer))/2 if item.FlashLayer(route_layer) else 0
            dr=p.ToMM(item.GetDrillValue())/2
        elif item.GetLayer()==route_layer and not isinstance(item,p.PCB_ARC):
            a,b=base.mm(item.GetStart()),base.mm(item.GetEnd())
            cu=p.ToMM(item.GetWidth())/2
            dr=0
        else:
            continue
        guard=ddr_min if name.startswith("LPDDR4_") else copper
        r=max((cu+width/2+guard) if cu else 0,(dr+width/2+hole) if dr else 0)
        found.append((uid,name,a,b,r,cu,dr))
    return found+list(extra)

def reserve(path,prefix,net,r=.4):
    return [(f"{prefix}-{i}",net,a,b,r,width/2,0) for i,(a,b) in enumerate(links(path))]

def once(net,source,target,omit=(),extra=(),guard=copper,window=bounds,route_layer=inner):
    return fit.find(source,target,obstacles(net,omit,guard,extra,route_layer),window)

def has_loops(path):
    segments=list(links(path))
    return any(base.segment_distance(a,b,c,d)<1e-8
               for index,(a,b) in enumerate(segments) for c,d in segments[index+2:])

def dm_assembly(path,u1_end=u1_points):
    combined=[*path,*u1_end[-2::-1]]
    assert path[-1]==u1_end[-1] and combined[0]==joins[0] and combined[-1]==fit.start
    before=tuple(b-a for a,b in zip(path[-2],path[-1]))
    after=tuple(b-a for a,b in zip(u1_end[-1],u1_end[-2]))
    slope=sum(a*b for a,b in zip(before,after))/math.prod((math.hypot(*before),math.hypot(*after)))
    pair_clearance=min(base.segment_distance(a,b,c,d)-width for a,b in links(combined)
                       for _,_,c,d,_,_,_ in paths_reserved)
    return {
        "dm_u2":fit.measure(path),"dm_assembled_in3":fit.measure(combined),
        "self_crossing":has_loops(combined),
        "join_turn_angle_deg":round(math.degrees(math.acos(max(-1.,min(1.,slope)))),6),
        "min_gap_to_reserved_dqs_mm":round(pair_clearance,6),
    }

def patch_ca(lo,hi,new):
    route=[*native[:lo],*new,*native[hi+1:]]
    return {"xy_mm":route,"endpoints_preserved":tuple(route[0])==tuple(native[0]) and tuple(route[-1])==tuple(native[-1]),
            "self_crossing":has_loops(route),"reference":fit.measure(route)}

fixed={}
for name,guard in (("normal",copper),("experimental_ddr",ddr_copper)):
    path,fail=once(dm,*joins,extra=paths_reserved,guard=guard)
    fixed[name]={"assembly":dm_assembly(path) if path else None,"diagnostics":fail}

# Each interval is one contiguous subset of the native CA track chain.
intervals={
    "local_at_memory":(2,7),
    "central_left_bend":(7,11),
    "central_to_soc":(8,14),
    "central_extended":(6,14),
}
checks={}
for name,(lo,hi) in intervals.items():
    plan={}
    released=ids[lo:hi]
    for label,margin in (("normal",copper),("experimental_ddr",ddr_copper)):
        path,fail=once(dm,*joins,omit=released,extra=paths_reserved,guard=margin)
        row={"dm_with_ca_section_omitted":dm_assembly(path) if path else None,
             "dm_diagnostics":fail,"ca_restoration":None}
        if path:
            joined=[*path,*u1_points[-2::-1]]
            protected=[*paths_reserved,*reserve(joined,"new_dm",dm)]
            rebuilt,blocked=once(ca,native[lo],native[hi],extra=protected,guard=margin)
            row["ca_restoration"]={"replacement_reference":fit.measure(rebuilt),"diagnostics":blocked}
            if rebuilt:
                changed=patch_ca(lo,hi,rebuilt)
                row["ca_restoration"]["full_ca_chain"]=changed
                row["min_dm_ca_gap_mm"]=round(min(base.segment_distance(a,b,c,d)-width
                    for a,b in links(joined) for c,d in links(changed["xy_mm"])),6)
        plan[label]=row
    checks[name]={"native_anchors_mm":[native[lo],native[hi]],"omitted_uuids":released,"options":plan}

def reference_reading(path,plane_id):
    fills=[zone.GetFilledPolysList(plane_id) for zone in board.Zones()
           if zone.GetNetname()=="GND" and zone.HasFilledPolysForLayer(plane_id)]
    assert fills
    total=void=longest=current=0.
    for a,b in links(path):
        measure=math.dist(a,b)
        total+=measure
        count=math.ceil(measure/.025)
        for i in range(count):
            frac=(i+.5)/count
            pt=p.VECTOR2I(*(round((x+(y-x)*frac)*1000000) for x,y in zip(a,b)))
            if any(poly.Contains(pt) for poly in fills):
                current=0
            else:
                void+=measure/count
                current+=measure/count
                longest=max(longest,current)
    return {"layer":board.GetLayerName(plane_id),"length_mm":round(total,6),
            "uncovered_mm":round(void,6),"maximum_gap_mm":round(longest,6),
            "xy_mm":path}

def merge_candidate(points,removed,margin):
    end=points[-1]
    dpath,fail=once(dm,joins[0],end,omit=removed,extra=paths_reserved,guard=margin)
    return dpath,{"anchor_mm":end,"dm_assembly":dm_assembly(dpath,points) if dpath else None,
                  "diagnostics":fail}

same_ca1_alternates=[]
for stop in (2,3,4):
    points=u1_points[:stop]
    _,test=merge_candidate(points,(),ddr_copper)
    same_ca1_alternates.append(test)

shifted_merge=[]
for stop in (3,4):
    points=u1_points[:stop]
    lo,hi=intervals["central_to_soc"]
    path,test=merge_candidate(points,ids[lo:hi],ddr_copper)
    test["ca_restoration"]=None
    if path:
        joined=[*path,*points[-2::-1]]
        keep=[*paths_reserved,*reserve(joined,"new_dm",dm)]
        ca_path,fail=once(ca,native[lo],native[hi],extra=keep,guard=ddr_copper)
        test["ca_restoration"]={"diagnostics":fail,
             "full_ca_chain":patch_ca(lo,hi,ca_path) if ca_path else None}
    shifted_merge.append(test)

layer_diversion={}
for label,margin in (("normal",copper),("experimental_ddr",ddr_copper)):
    path,fail=once(ca,native[0],native[-1],guard=margin,route_layer=p.In2_Cu)
    row={"route":reference_reading(path,p.In1_Cu) if path else None,"diagnostics":fail}
    if path:
        dpath,issue=once(dm,*joins,omit=ids,extra=paths_reserved,guard=margin)
        row["dm_assembly"]=dm_assembly(dpath) if dpath else None
        row["dm_diagnostics"]=issue
        if dpath:
            combined=[*dpath,*u1_points[-2::-1]]
            row["minimum_projected_dm_ca_distance_mm"]=round(min(
                base.segment_distance(a,b,c,d) for a,b in links(combined) for c,d in links(path)),6)
    layer_diversion[label]=row

def ca_first():
    lo,hi=intervals["central_to_soc"]
    window=(27.0,4.0,40.5,18.75)
    guide_points=((31.5,6.45),(33.5,6.65),(34.5,8.5),(35.5,8.25),
                  (34.75,9.5),(35.0,10.35),(35.5,10.55),(34.75,12.55))
    protect_ca=[*paths_reserved,*reserve(u1_points,"existing_u1_dm",dm)]
    targets=(u1_points,u1_points[:4])
    result=[]
    for guide in guide_points:
        first,fail_first=once(ca,native[lo],guide,extra=protect_ca,guard=ddr_copper,window=window)
        second,fail_second=once(ca,guide,native[hi],extra=protect_ca,guard=ddr_copper,window=window)
        row={"waypoint_mm":guide,"first_diagnostics":fail_first,"second_diagnostics":fail_second,
             "candidate_ca":None,"dm_attempts":[]}
        result.append(row)
        if not (first and second):
            continue
        rebuilt=[*first,*second[1:]]
        candidate=patch_ca(lo,hi,rebuilt)
        row["candidate_ca"]=candidate
        if candidate["self_crossing"]:
            continue
        earlier=ca_record["measure"]
        measured=candidate["reference"]
        row["reference_not_worse_than_existing"]=all(measured[key]<=earlier[key]+1e-6 for key in
            ("old_in4_uncovered_mm","old_in4_maximum_gap_mm"))
        for schedule in targets:
            path,fail=once(dm,joins[0],schedule[-1],omit=ids[lo:hi],
                           extra=[*paths_reserved,*reserve(rebuilt,"replacement_ca",ca)],
                           guard=ddr_copper)
            row["dm_attempts"].append({"join_mm":schedule[-1],
                 "assembly":dm_assembly(path,schedule) if path else None,"diagnostics":fail})
    return result

ca_prior=ca_first()

result={"board_sha256":base.digest,"u1_source_json_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "bounds_mm":bounds,"grid_mm":fit.step,"dm_u2_existing_via_and_join_mm":joins,
        "reserved_dqs_mm":[[a,b] for _,_,a,b,*_ in paths_reserved],"native_ca1":ca_record,
        "with_all_ca1_fixed":fixed,"selective_ca1_diversions":checks,
        "alternate_merge_with_ca1_fixed":same_ca1_alternates,
        "alternate_merge_with_central_ca1_diversion":shifted_merge,
        "ca1_on_in2_with_original_through_vias":layer_diversion,
        "ca1_first_waypoint_routes":ca_prior}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
