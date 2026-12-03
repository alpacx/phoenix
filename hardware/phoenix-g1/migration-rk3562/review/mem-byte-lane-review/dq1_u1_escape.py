"""Read-only standard via escape search for the real unconnected DQ1_A U1.B8 land."""
import hashlib
import json
import math

import pcbnew as p

import dqs_launch as base
import dqs_neighbor_vias as prior

board=base.board
net="LPDDR4_DQ1_A"
f=p.F_Cu
pad=board.FindFootprintByReference("U1").FindPadByNumber("B8")
mem=board.FindFootprintByReference("U2").FindPadByNumber("C2")
pad_xy=base.xy(pad)
assert pad.GetNetname()==mem.GetNetname()==net and pad_xy==(40.0,14.0)
connected=board.GetConnectivity()
assert {base.uid(item) for item in connected.GetConnectedItems(pad)}=={base.uid(pad)}
memory_items={base.uid(item) for item in connected.GetConnectedItems(mem)}
memory_via=[item for item in prior.tracks.values()
            if isinstance(item,p.PCB_VIA) and base.uid(item) in memory_items]
assert len(memory_via)==1
memory_via=memory_via[0]
layer_set=(f,p.In2_Cu,p.In3_Cu,p.B_Cu)
prior.net_names=[net]
# The scan seed is the pad center, never a purported existing via.
prior.replaced={net:{"pad":pad.GetNumber(),"pad_mm":pad_xy,"pad_uuid":base.uid(pad),
                     "via_mm":pad_xy,"via_uuid":None,"stub_uuid":None}}
prior.removed_by_net={net:set()}
prior.removed_all=set()
prior.reach=1.8
prior.local_boxes=(37.2,11.0,42.8,16.75)
prior.width=.0762
prior.ddr_pad_copper_clearance=.0762
fixed={layer:prior.obstacles(layer) for layer in layer_set}

def compact(paths,metrics):
    sites=sorted({row["via_xy_mm"] for row in paths})
    keys=("via_sites_examined","fanout_candidate_paths","extra_multibend_paths","closest_blockers")
    result={k:metrics[k] for k in keys}
    result["via_centers_clear_of_obstacles"]=metrics["via_sites_clear_with_dqs"]
    result["vias_with_front_fanout"]=len(sites)
    result["valid_site_examples"]=[prior.describe(net,row) for row in paths[:12]]
    return result

prior.active_layers=layer_set
prior.fixed=fixed
full,full_metrics=prior.assess(net,False)
prior.active_layers=(f,)
front,front_metrics=prior.assess(net,False)
front_sites={}
for row in front:
    front_sites.setdefault(row["via_xy_mm"],row)

blocking={}
for pos,route in front_sites.items():
    conflicts=[issue for layer in layer_set[1:] for issue in prior.violations(
        pos,pos,layer,"via",fixed[layer],{base.uid(pad)})]
    for hit in conflicts:
        key=hit["uuid"],hit["layer"],hit["net"]
        if key not in blocking:
            blocking[key]={"uuid":key[0],"layer":key[1],"net":key[2],
                           "sites":0,"worst_shortfall_mm":0,"object_xy_mm":[hit["object_start_mm"],hit["object_end_mm"]]}
        blocking[key]["sites"]+=1
        blocking[key]["worst_shortfall_mm"]=max(blocking[key]["worst_shortfall_mm"],hit["shortfall_mm"])

# Measure a bare neck from the ball to a crown of test escape points. This
# establishes whether the pin or the projected through-via stack is the limit.
front_goals=[]
for x in [round(38.5+i*.025,6) for i in range(121)]:
    for y in (12.50,15.50):
        front_goals.append((x,y))
for y in [round(12.525+i*.025,6) for i in range(119)]:
    for x in (38.50,41.50):
        front_goals.append((x,y))
bare=prior.multibend(pad_xy,front_goals,fixed[f],{base.uid(pad)},{})
regions={"north":[],"south":[],"west":[],"east":[]}
for dest,path in bare.items():
    where=("north" if dest[1]==12.50 else "south" if dest[1]==15.50
           else "west" if dest[0]==38.50 else "east")
    regions[where].append({"xy_mm":dest,"path_mm":path,
                           "length_mm":round(sum(math.dist(a,b) for a,b in zip(path,path[1:])),6)})

def summarize(out):
    return {"count":len(out),"shortest":min(out,key=lambda item:item["length_mm"]) if out else None}

local_goals=[(round(pad_xy[0]+i*.025,6),round(pad_xy[1]+j*.025,6))
            for i in range(-24,25) for j in range(-24,25) if i or j]
front_local=prior.multibend(pad_xy,local_goals,fixed[f],{base.uid(pad)},{})
all_local=[pad_xy,*front_local]
maximal=sorted(front_local,key=lambda pt:(-math.dist(pt,pad_xy),pt))[:6]
ignored={base.uid(pad)}
ray_summary={}
for label,dx,dy in (("north",0,-1),("south",0,1),("west",-1,0),("east",1,0),
                     ("northwest",-1,-1),("northeast",1,-1),("southwest",-1,1),("southeast",1,1)):
    for length in range(1,81):
        pt=(round(pad_xy[0]+dx*.025*length,6),round(pad_xy[1]+dy*.025*length,6))
        hits=list(prior.violations(pad_xy,pt,f,"front_stub",fixed[f],ignored))
        if hits:
            end=(round(pt[0]-dx*.025,6),round(pt[1]-dy*.025,6))
            ray_summary[label]={"last_clear_mm":end,"first_blocked_mm":pt,"distance_clear_mm":round(
                math.dist(pad_xy,end),6),"first_blockers":hits}
            break

result={"board_sha256":base.digest,"net":net,"u1_land":{"xy_mm":pad_xy,"uuid":base.uid(pad),"pad_only":True},
        "u2_connected_via":{"xy_mm":base.xy(memory_via),"uuid":base.uid(memory_via)},
        "grid_mm":prior.step,"span_per_axis_mm":prior.reach,"front_width_mm":prior.width,
        "proposed_via_land_and_drill_mm":[.45,.2],
        "existing_object_guards":{"ddr_front_copper_mm":.0762,"non_ddr_and_internal_copper_mm":.2,
                                  "holes_mm":.25},
        "full_layer_screen":compact(full,full_metrics),"front_only_screen":compact(front,front_metrics),
        "other_layer_blockers_of_front_complete_sites":sorted(blocking.values(),key=lambda row:(-row["sites"],row["uuid"])),
        "bare_front_crown_screen":{key:summarize(out) for key,out in regions.items()},
        "bare_front_local_screen":{
            "number_of_reached_points_in_1p2mm_square":len(all_local),
            "reached_extent_mm":tuple(op(pt[i] for pt in all_local) for op in (min,max) for i in (0,1)),
            "farthest_points_with_paths":[{"xy_mm":pt,"path_mm":front_local[pt],
                                          "chord_mm":round(math.dist(pt,pad_xy),6)} for pt in maximal],
            "straight_probe_by_direction":ray_summary,
        }}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
