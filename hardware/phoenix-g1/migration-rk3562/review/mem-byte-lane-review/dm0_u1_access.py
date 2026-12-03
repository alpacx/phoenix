"""Read-only standard-via local DM0_A access study, preserving U1 DQ connectivity."""
import hashlib
import heapq
import json
import math
from itertools import product

import pcbnew as p

import dqs_alt_gate as grid
import dqs_launch as base
import dqs_neighbor_vias as prior

board=base.board
tracks=prior.tracks
net="LPDDR4_DM0_A"
targets=("LPDDR4_DQ12_A","LPDDR4_DQ15_A")
front=p.F_Cu
inner=p.In3_Cu
plane=p.In4_Cu
start=(39.50,13.85)
gate=(37.50,12.05)
far_gate=(34.20,12.05)
memory_via=(27.60,3.80)
step=.025
bounds=(26.00,.25,41.25,17.35)
prior.local_boxes=(34.75,10.00,42.00,17.75)
prior.width=.0762
prior.ddr_pad_copper_clearance=.0762
prior.reach=1.0

def inventory(netname):
    pad=next(pad for pad in board.FindFootprintByReference("U1").Pads()
             if pad.GetNetname()==netname)
    group=[tracks[base.uid(item)] for item in board.GetConnectivity().GetConnectedItems(pad)
           if base.uid(item) in tracks]
    via=[item for item in group if isinstance(item,p.PCB_VIA)]
    assert len(via)==1
    via=via[0]
    segments=[item for item in group if not isinstance(item,p.PCB_VIA)]
    assert all(item.GetLayer()==front and abs(p.ToMM(item.GetWidth())-prior.width)<1e-8 for item in segments)
    joined=[base.xy(pad)]
    pending={base.uid(item):{base.mm(item.GetStart()),base.mm(item.GetEnd())} for item in segments}
    ordered=[]
    while joined[-1]!=base.xy(via):
        options=[(uid,endpoints) for uid,endpoints in pending.items() if joined[-1] in endpoints]
        assert len(options)==1
        uid,ends=options[0]
        joined.append(next(iter(ends-{joined[-1]})))
        ordered.append(uid)
        del pending[uid]
    assert not pending
    return {"pad":pad.GetNumber(),"pad_uuid":base.uid(pad),"pad_mm":base.xy(pad),
            "via_uuid":base.uid(via),"via_mm":base.xy(via),
            "stub_uuid":ordered[0],"stub_uuids":ordered,"baseline_path_mm":joined,
            "original_path_length_mm":round(sum(math.dist(a,b) for a,b in zip(joined,joined[1:])),6),
            "via_land_and_drill_mm":[p.ToMM(via.GetWidth(front)),p.ToMM(via.GetDrillValue())]}

original={name:inventory(name) for name in (net,*targets)}
released={name:{original[name]["via_uuid"],*original[name]["stub_uuids"]} for name in targets}
assert original[net]["via_mm"]==start
assert all(row["via_land_and_drill_mm"]==[.45,.2] for row in original.values())
old_dq_vias={name:original[name]["via_uuid"] for name in targets}

def collect_in3(removed=(),extra=(),ddr_copper=None):
    rows=[]
    for item in tracks.values():
        uid=base.uid(item)
        if item.GetNetname()==net or uid in removed:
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
        clearance=ddr_copper if ddr_copper is not None and item.GetNetname().startswith("LPDDR4_") else .2
        r=max(cu+.1+clearance if cu else 0,dr+.1+.25 if dr else 0)
        rows.append((uid,item.GetNetname(),a,b,r,cu,dr))
    return rows+list(extra)

def within(obs,limit):
    x0,y0,x1,y1=limit
    return [row for row in obs if (
        min(row[2][0],row[3][0])-row[4]<=x1 and max(row[2][0],row[3][0])+row[4]>=x0
        and min(row[2][1],row[3][1])-row[4]<=y1 and max(row[2][1],row[3][1])+row[4]>=y0)]

def find(source,dest,obs,limit):
    import numpy as np
    grid.xmin,grid.ymin,grid.xmax,grid.ymax=limit
    grid.STEP=step
    grid.size=grid.xcount,grid.ycount=tuple(round((hi-lo)/step)+1 for lo,hi in (
        (limit[0],limit[2]),(limit[1],limit[3])))
    grid.X,grid.Y=[np.arange(k)*step+origin for k,origin in zip(grid.size,limit)]
    obs=within(obs,limit)
    mask=grid.raster(obs)
    safe=grid.raster([(uid,name,a,b,r+step*math.sqrt(2)+1e-8,cu,dr) for uid,name,a,b,r,cu,dr in obs])
    start_id,target_id=grid.to_key(source),grid.to_key(dest)
    point=lambda k:source if k==start_id else dest if k==target_id else grid.to_xy(k)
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
    if not valid(source,source) or not valid(dest,dest):
        return None,{"source_clear":valid(source,source),"target_clear":valid(dest,dest)}
    if valid(source,dest):
        return [source,dest],{}
    costs={start_id:0.}
    previous={}
    queue=[(math.dist(source,dest),0.,start_id)]
    while queue:
        _,cost,key=heapq.heappop(queue)
        if cost>costs[key]+1e-8:
            continue
        if key==target_id:
            path=[dest]
            while key!=start_id:
                key=previous[key]
                path.append(point(key))
            path=path[::-1]
            path=[path[0],*(b for a,b,c in zip(path,path[1:],path[2:])
                             if abs(base.signed_area(a,b,c))>1e-8),path[-1]]
            shortened=[path[0]]
            index=0
            while index<len(path)-1:
                after=next(i for i in range(len(path)-1,index,-1) if valid(path[index],path[i]))
                shortened.append(path[after])
                index=after
            assert all(valid(a,b) for a,b in zip(shortened,shortened[1:]))
            return shortened,{}
        x,y=key
        a=point(key)
        for dx,dy in grid.moves:
            item=x+dx,y+dy
            if not (0<=item[0]<grid.xcount and 0<=item[1]<grid.ycount and (item==target_id or mask[item])):
                continue
            b=point(item)
            cc=cost+math.dist(a,b)
            if cc>=costs.get(item,math.inf)-1e-8:
                continue
            if (key==start_id or item==target_id or not (safe[key] or safe[item])) and not valid(a,b):
                continue
            previous[item]=key
            costs[item]=cc
            heapq.heappush(queue,(cc+math.dist(b,dest),cc,item))
    nearest=min((point(item) for item in costs),key=lambda p:(math.dist(p,dest),p))
    return None,{"nearest_reachable_mm":nearest,"distance_remaining_mm":round(math.dist(nearest,dest),6),
                 "nodes":len(costs),"remainder_blockers":hits((nearest,dest),obs)}

def hits(link,obs):
    data=[]
    for uid,name,a,b,r,cu,dr in obs:
        distance=base.segment_distance(*link,a,b)
        if distance<r-1e-8:
            data.append({"uuid":uid,"net":name,"xy_mm":[a,b],"shortfall_mm":round(r-distance,6)})
    return data

def measure(path):
    if path is None:
        return None
    fills=[z.GetFilledPolysList(plane) for z in board.Zones()
           if z.GetNetname()=="GND" and z.HasFilledPolysForLayer(plane)]
    total=void=longest=current=0.
    for a,b in zip(path,path[1:]):
        length=math.dist(a,b)
        total+=length
        count=math.ceil(length/.025)
        for i in range(count):
            frac=(i+.5)/count
            pt=p.VECTOR2I(*(round((x+(y-x)*frac)*1000000) for x,y in zip(a,b)))
            if any(poly.Contains(pt) for poly in fills):
                current=0
            else:
                void+=length/count
                current+=length/count
                longest=max(longest,current)
    return {"xy_mm":path,"length_mm":round(total,6),"old_in4_uncovered_mm":round(void,6),
            "old_in4_maximum_gap_mm":round(longest,6)}

def main():
    cases={}
    for label,removed in (("fixed",()),
                          ("only_dq12_omitted",(old_dq_vias[targets[0]],)),
                          ("only_dq15_omitted",(old_dq_vias[targets[1]],)),
                          ("both_omitted",tuple(old_dq_vias.values()))):
        path,diagnostics=find(start,gate,collect_in3(removed),bounds)
        cases[label]={"route":measure(path),"diagnostics":diagnostics}
    original_obstacles=collect_in3()
    opposite,opposite_diagnostics=find(memory_via,far_gate,original_obstacles,bounds)
    def relocate(removed,scenario):
        dm=cases[scenario]["route"]
        assert dm
        dm_path=dm["xy_mm"]
        prior.net_names=list(removed)
        prior.replaced={name:original[name] for name in removed}
        prior.fixed={layer:prior.obstacles(layer) for layer in prior.active_layers}
        prior.removed_by_net={key:released[key] for key in removed}
        prior.removed_all=set.union(*prior.removed_by_net.values())
        for a,b in zip(dm_path,dm_path[1:]):
            row=prior.obstacle(None,a,b,.1,0,inner,"proposed_dm0")
            row["net"]=net
            prior.fixed[inner].append(row)
        data=prior.configuration(True)
        for row in data["individual"].values():
            row["via_sites_clear_before_dm"]=row.pop("via_sites_clear_without_dqs_only")
            row["via_sites_clear_with_dm"]=row.pop("via_sites_clear_with_dqs")
            row["nearest_sites_before_dm"]=row.pop("nearest_sites_before_dqs")
            row["old_via_test_without_dm"]=row.pop("old_via_test_without_dqs")
            row["best_with_moved_old_fanouts_removed"]=row.pop("best_with_all_five_old_fanouts_removed")
        solution=data["joint"]["selected_fanouts"]
        recomputed=None
        if solution:
            extra=[]
            for name,row in solution.items():
                a=row["via_xy_mm"]
                extra.append(("candidate:"+name,name,a,a,.525,.225,.1))
            obs=collect_in3(tuple(old_dq_vias[name] for name in removed),extra)
            recomputed,_=find(start,gate,obs,bounds)
            assert recomputed
        return {"moved_group_names":removed,"search":data,"recomputed_dm_route":measure(recomputed)}

    def jointly_design():
        prior.net_names=list(targets)
        prior.replaced={name:original[name] for name in targets}
        prior.fixed={layer:prior.obstacles(layer) for layer in prior.active_layers}
        prior.removed_by_net=released
        prior.removed_all=set.union(*released.values())
        sites={}
        for name in targets:
            options,_=prior.assess(name,True)
            sites[name]={}
            for option in options:
                sites[name].setdefault(option["via_xy_mm"],[]).append(option)
        attempts=[]
        candidates=[]
        for a,b in product(*(sites[name] for name in targets)):
            front_choice=next(((x,y) for x,y in product(sites[targets[0]][a],sites[targets[1]][b])
                                if prior.paths_fit((a,x["path_mm"]),(b,y["path_mm"]))),None)
            if front_choice is None:
                continue
            extra=[("replacement:"+name,name,xy,xy,.525,.225,.1)
                   for name,xy in zip(targets,(a,b))]
            dm,fail=find(start,gate,collect_in3(old_dq_vias.values(),extra),bounds)
            attempt={"sites_mm":dict(zip(targets,(a,b))),"success":bool(dm),"failure":fail}
            attempts.append(attempt)
            if dm:
                data={"front_fanouts":{name:prior.describe(name,row)
                                      for name,row in zip(targets,front_choice)},
                      "dm_route":measure(dm)}
                score=sum(row["cost"][0] for row in front_choice),data["dm_route"]["length_mm"]
                candidates.append((score,data))
        return {"front_sites_per_net":{name:len(options) for name,options in sites.items()},
                "checked_front_compatible_distinct_via_layouts":len(attempts),
                "widest_center_spacing_among_compatible_dq_vias_mm":round(max(
                    (math.dist(*row["sites_mm"].values()) for row in attempts),default=0),6),
                "required_center_spacing_for_a_clear_direct_pass_between_dq_vias_mm":1.05,
                "layouts_with_dm_access":len(candidates),"attempts":attempts,
                "best":min(candidates,key=lambda row:row[0])[1] if candidates else None}

    def clearance_summary(path):
        records={}
        for a,b in zip(path,path[1:]):
            for uid,name,c,d,_,cu,dr in original_obstacles:
                dist=base.segment_distance(a,b,c,d)
                kind=("ddr" if name.startswith("LPDDR4_") else "ground" if name=="GND"
                      else "power" if name.startswith(("+","VDD")) else "other")
                for key,gap in [(kind+"_copper",dist-cu-.1)] if cu else []:
                    if key not in records or gap<records[key]["edge_gap_mm"]:
                        records[key]={"net":name,"uuid":uid,"edge_gap_mm":round(gap,6)}
                if dr:
                    gap=dist-dr-.1
                    if "drill" not in records or gap<records["drill"]["edge_gap_mm"]:
                        records["drill"]={"net":name,"uuid":uid,"edge_gap_mm":round(gap,6)}
        return records

    reserved_pair=[
        ("reserved_dqs_p","LPDDR4_DQS0P_A",(34.2,11.25),(37.5,11.25),.4,.1,0),
        ("reserved_dqs_n","LPDDR4_DQS0N_A",(34.2,11.65),(37.5,11.65),.4,.1,0),
    ]
    experimental_obs=collect_in3(extra=reserved_pair,ddr_copper=.0762)

    def trial_merge(x_value):
        dest=x_value,gate[1]
        path,diagnostics=find(start,dest,experimental_obs,bounds)
        if path is None:
            return {"join_mm":dest,"route":None,"diagnostics":diagnostics}
        a,b=path[-2:]
        dx,dy=b[0]-a[0],b[1]-a[1]
        angle=math.degrees(math.acos(max(-1.,min(1.,-dx/math.hypot(dx,dy)))))
        combined=[*path,far_gate] if dest!=far_gate else path
        crossings=any(base.segment_distance(a,b,c,d)<1e-8 for i,(a,b) in enumerate(zip(combined,combined[1:]))
                      for c,d in list(zip(combined,combined[1:]))[i+2:])
        dqs_gap=min(base.segment_distance(a,b,c,d)-.2
                    for a,b in zip(combined,combined[1:]) for _,_,c,d,_,_,_ in reserved_pair)
        return {"join_mm":dest,"route":measure(path),"approach_turn_to_body_deg":round(angle,6),
                "demonstrated_to_west_end":measure(combined),"centerline_self_crosses":crossings,
                "clearance_to_reserved_dqs_edge_mm":round(dqs_gap,6),
                "original_object_clearance":clearance_summary(combined),
                "strict_clearance_violations_along_route":[hit for a,b in zip(path,path[1:])
                                                           for hit in hits((a,b),original_obstacles)]}

    merge_trials=[trial_merge(x_value) for x_value in (34.2,34.8,35.4,36.,36.2,36.4,36.6,36.8,37.,37.25,37.5)]
    admissible=[row for row in merge_trials if row["route"] and not row["centerline_self_crosses"]
                and (row["join_mm"]==far_gate or row["approach_turn_to_body_deg"]<=90+1e-8)]

    result={"board_sha256":base.digest,"locked_u1_read_only":True,"window_mm":bounds,"grid_mm":step,
            "endpoint_mm":{"u1_via":start,"u1_trunk":gate,"u2_via":memory_via,"u2_trunk":far_gate},
            "fanouts":original,"dm_existing_and_omissions":cases,
            "u2_access_to_other_end":{"route":measure(opposite),"diagnostics":opposite_diagnostics},
            "existing_stubs_ddr_copper_floor_sensitivity":{
                "ddr_copper_clearance_mm":.0762,"power_ground_clearance_mm":.20,"all_hole_clearance_mm":.25,
                "reserved_dqs_path_edges_mm":[(a,b) for _,_,a,b,_,_,_ in reserved_pair],
                "merge_trials":merge_trials,
                "best_by_length_without_reverse_join":min(admissible,key=lambda row:
                    row["demonstrated_to_west_end"]["length_mm"]) if admissible else None,
            },
            "relocations_with_old_object_margins_preserved":{
                "dq12_only":relocate((targets[0],),"only_dq12_omitted"),
                "dq15_only":relocate((targets[1],),"only_dq15_omitted"),
                "both":relocate(targets,"both_omitted"),
            },
            "joint_design_with_dm_recomputed_for_each_via_layout":jointly_design()}
    assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
