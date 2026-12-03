"""Read-only relocation search for the five U2 via launches that conflict with DQS."""
import hashlib
import heapq
import json
import math
from collections import Counter
from itertools import combinations

import dqs_launch as base
import pcbnew as p

board = base.board
board.BuildConnectivity()
c = board.GetConnectivity()
net_names = [f"LPDDR4_{signal}_B" for signal in ("DQ4","DQ5","CS0N","CKE0","CLKP")]
f = p.F_Cu
active_layers = [f,p.In2_Cu,p.In3_Cu,p.B_Cu]
width = .100
ddr_pad_copper_clearance = .10
via_copper = .225
via_drill = .100
hole_clearance = .25
step = .025
reach = 1.5
review = base.review
detour = json.loads((review/"dqs-detour.json").read_text())
assert detour["board_sha256"] == base.digest
paired = detour["results"]["U2_original_gate"]["keep_1v1_and_ground"]
dqs_paths = {net:row["polyline_mm"] for net,row in paired["nets"].items()}
tracks = {base.uid(t):t for t in board.GetTracks()}
p2 = {p2.GetNetname():p2 for p2 in board.FindFootprintByReference("U2").Pads()
      if p2.GetNetname() in net_names}
replaced = {}
return_vias = [t for t in tracks.values() if isinstance(t,p.PCB_VIA)
               and t.GetNetname()=="GND" and t.FlashLayer(p.In1_Cu) and t.FlashLayer(p.In4_Cu)]
local_boxes = (25.5, 7.5, 33.5, 15.5)

for net in net_names:
    pad=p2[net]
    connected = {base.uid(item):tracks[base.uid(item)] for item in c.GetConnectedItems(pad)
                 if base.uid(item) in tracks}
    assert len(connected)==2,(net,connected)
    site = next(t for t in connected.values() if isinstance(t,p.PCB_VIA))
    stub = next(t for t in connected.values() if not isinstance(t,p.PCB_VIA))
    assert stub.GetLayer()==f and p.ToMM(stub.GetWidth())==width
    assert {base.mm(stub.GetStart()),base.mm(stub.GetEnd())}=={base.xy(pad),base.xy(site)}
    replaced[net] = {"pad":pad.GetNumber(),"pad_mm":base.xy(pad),
                     "pad_uuid":base.uid(pad),"via_uuid":base.uid(site), "via_mm":base.xy(site),
                     "stub_uuid":base.uid(stub),"length_mm":round(p.ToMM(stub.GetLength()),6),
                     "flashed_layers":[board.GetLayerName(layer) for layer in active_layers if site.FlashLayer(layer)]}

def obstacle(item, a, b, copper, drill, layer, kind):
    return {"uuid":base.uid(item) if item else None,
            "net":item.GetNetname() if item else None,"a":a,"b":b,"copper":copper,
            "drill":drill,"layer":layer,"kind":kind}

def obstacles(layer):
    found=[]
    for item in tracks.values():
        if isinstance(item,p.PCB_VIA):
            pos=base.xy(item)
            radius=p.ToMM(item.GetWidth(layer))/2 if item.FlashLayer(layer) else 0
            found.append(obstacle(item,pos,pos,radius,p.ToMM(item.GetDrillValue())/2,layer,"via"))
        elif item.GetLayer()==layer and not isinstance(item,p.PCB_ARC):
            found.append(obstacle(item,base.mm(item.GetStart()),base.mm(item.GetEnd()),
                                 p.ToMM(item.GetWidth())/2,0,layer,"track"))
    if layer == f:
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                if not pad.IsOnLayer(f):
                    continue
                pos=base.xy(pad)
                size=tuple(pad.GetSize())
                radius=p.ToMM(size[0])/2 if pad.GetShape()==p.PAD_SHAPE_CIRCLE else p.ToMM(math.hypot(*size))/2
                drill=p.ToMM(max(tuple(pad.GetDrillSize())))/2
                row=obstacle(pad,pos,pos,radius,drill,layer,"pad")
                if pad.GetShape()!=p.PAD_SHAPE_CIRCLE:
                    row["shape"]=pad.GetEffectiveShape(f)
                found.append(row)
    xmin,ymin,xmax,ymax=local_boxes
    return [h for h in found if min(h["a"][0],h["b"][0])<=xmax+1
            and min(h["a"][1],h["b"][1])<=ymax+1
            and max(h["a"][0],h["b"][0])>=xmin-1
            and max(h["a"][1],h["b"][1])>=ymin-1]

fixed={layer:obstacles(layer) for layer in active_layers}
for net,path in dqs_paths.items():
    for a,b in zip(path,path[1:]):
        row=obstacle(None,a,b,.1,0,p.In3_Cu,"proposed_dqs")
        row["net"]=net
        fixed[p.In3_Cu].append(row)

def copper_spacing(obj, layer):
    if layer != f or not obj["net"] or not obj["net"].startswith("LPDDR4_"):
        return .20
    # Documentary screening guard: preserve 0.1 mm at memory lands.
    return ddr_pad_copper_clearance if obj["kind"]=="pad" else .0762

def rules(kind, layer, obj):
    spacing=copper_spacing(obj,layer)
    r,d=obj["copper"],obj["drill"]
    if kind=="front_stub":
        return max(width/2+r+spacing if r else 0, width/2+d+hole_clearance if d else 0)
    return max(via_copper+r+spacing if r else 0, via_drill+r+hole_clearance if r else 0,
               via_copper+d+hole_clearance if d else 0, via_drill+d+hole_clearance if d else 0)

def violations(a,b,layer,kind,nearby,ignored,overrides=None):
    min_x,max_x=sorted((a[0],b[0]))
    min_y,max_y=sorted((a[1],b[1]))
    for h in nearby:
        if h["uuid"] in ignored:
            continue
        required=rules(kind,layer,h)
        key=(kind,layer,h["uuid"])
        if overrides and key in overrides:
            required=min(required,overrides[key])
        x,y=h["a"],h["b"]
        if (min_x>max(x[0],y[0])+required or max_x<min(x[0],y[0])-required
            or min_y>max(x[1],y[1])+required or max_y<min(x[1],y[1])-required):
            continue
        available=base.segment_distance(a,b,x,y)
        if available < required-1e-8:
            if "shape" in h and not (overrides and key in overrides):
                candidate_radius = width/2 if kind=="front_stub" else via_copper
                clearance = candidate_radius+copper_spacing(h,layer)
                if kind=="via":
                    clearance=max(clearance,via_drill+hole_clearance)
                vec=lambda value: p.VECTOR2I(*(round(q*1000000) for q in value))
                native=p.SEG(vec(a),vec(b))
                shape_hit=h["shape"].Collide(native,round(clearance*1000000))
                hole_hit=h["drill"] and available < candidate_radius+h["drill"]+hole_clearance-1e-8
                if not (shape_hit or hole_hit):
                    continue
            yield {"kind":kind,"obstacle_kind":h["kind"],"layer":board.GetLayerName(layer),"uuid":h["uuid"],
                   "net":h["net"],"object_start_mm":x,"object_end_mm":y,
                   "required_center_distance_mm":round(required,6),
                   "available_center_distance_mm":round(available,6),
                   "shortfall_mm":round(required-available,6)}

removed_all={replaced[net][k] for net in net_names for k in ("via_uuid","stub_uuid")}
removed_by_net={net:{replaced[net][k] for k in ("via_uuid","stub_uuid")} for net in net_names}

def geometric_cost(net, pos, stub):
    row=replaced[net]
    length=sum(math.dist(a,b) for a,b in zip(stub,stub[1:]))
    shift=math.dist(pos,row["via_mm"])
    return (round(shift,6),round(length,6),len(stub),tuple(pos))

def path_options(a,b):
    # Straight or one of two 45-degree/axial doglegs with one bend.
    yield (a,b)
    dx,dy=b[0]-a[0],b[1]-a[1]
    d=min(abs(dx),abs(dy))
    sign_x=math.copysign(1,dx)
    sign_y=math.copysign(1,dy)
    if d>1e-8:
        start_diagonal=(round(a[0]+sign_x*d,6),round(a[1]+sign_y*d,6))
        end_diagonal=(round(b[0]-sign_x*d,6),round(b[1]-sign_y*d,6))
        for bend in set((start_diagonal,end_diagonal)):
            if bend not in (a,b):
                yield (a,bend,b)

def paths_fit(first,second):
    a,path_a=first
    b,path_b=second
    if math.dist(a,b)<.575-1e-8:
        return False
    if any(base.point_segment(b,x,y)<(.35+width/2)-1e-8 for x,y in zip(path_a,path_a[1:])):
        return False
    if any(base.point_segment(a,x,y)<(.35+width/2)-1e-8 for x,y in zip(path_b,path_b[1:])):
        return False
    return all(base.segment_distance(x,y,i,j)>=width+.0762-1e-8
               for x,y in zip(path_a,path_a[1:]) for i,j in zip(path_b,path_b[1:]))

def baseline_limits(net, nearby):
    row=replaced[net]
    via=row["via_mm"]
    pad=row["pad_mm"]
    original_path=row.get("baseline_path_mm",(pad,via))
    original_segments=tuple(zip(original_path,original_path[1:]))
    caps={}
    for layer in active_layers:
        for h in nearby[layer]:
            if h["uuid"] is None or "shape" in h:
                continue
            distance=base.point_segment(via,h["a"],h["b"])
            if distance < rules("via",layer,h):
                caps["via",layer,h["uuid"]]=distance
            if layer==f:
                distance=min(base.segment_distance(a,b,h["a"],h["b"]) for a,b in original_segments)
                if distance < rules("front_stub",layer,h):
                    caps["front_stub",layer,h["uuid"]]=distance
    return caps

def multibend(pad, goals, near, ignored, caps):
    # Positive costs and fixed 8-neighbour steps. Search to all legal via sites once.
    key=lambda pt:tuple(round(q/step) for q in pt)
    point=lambda pt:tuple(round(q*step,6) for q in pt)
    start=key(pad)
    targets={key(site) for site in goals}
    best={start:(0.,None)}
    todo=[(0.,start)]
    reached={}
    while todo and targets:
        cost,a=heapq.heappop(todo)
        if cost>best[a][0]+1e-8:
            continue
        if a in targets:
            path=[point(a)]
            pred=a
            while best[pred][1] is not None:
                pred=best[pred][1]
                path.append(point(pred))
            path=list(reversed(path))
            reached[point(a)]=tuple([path[0],*(path[i] for i in range(1,len(path)-1)
                    if abs(base.signed_area(*path[i-1:i+2]))>1e-9),path[-1]])
            targets.remove(a)
        for dx,dy in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
            b=a[0]+dx,a[1]+dy
            cc=cost+step*math.hypot(dx,dy)
            if cc>3.2 or cc>=best.get(b,(math.inf,None))[0]-1e-8:
                continue
            if next(violations(point(a),point(b),f,"front_stub",near,ignored,caps),None):
                continue
            best[b]=cc,a
            heapq.heappush(todo,(cc,b))
    return reached

def assess(net, inherited):
    row=replaced[net]
    pos_old=row["via_mm"]
    pad=row["pad_mm"]
    ignore_pads={row["pad_uuid"]}
    ignored=removed_all|ignore_pads
    tests={layer:tuple(h for h in fixed[layer]
                       if min(h["a"][0],h["b"][0]) < pos_old[0]+2.4 and max(h["a"][0],h["b"][0]) > pos_old[0]-2.4
                       and min(h["a"][1],h["b"][1]) < pos_old[1]+2.4 and max(h["a"][1],h["b"][1]) > pos_old[1]-2.4)
           for layer in active_layers}
    caps=baseline_limits(net,tests) if inherited else {}
    candidates=[]
    via_sites=[]
    all_anchors=legal_vias=0
    legal_vias_without_dqs=0
    existing_geometry_dqs_excluded=[error for layer in active_layers for error in
                    violations(pos_old,pos_old,layer,"via",tests[layer],ignored|{None})]
    nearest_fail={}
    clear_without_dqs=[]
    n=round(reach/step)
    original_path=row.get("baseline_path_mm")
    min_pad_distance=min(.30,math.dist(pad,pos_old)) if original_path else .30
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            pos=round(pos_old[0]+step*i,6),round(pos_old[1]+step*j,6)
            site_distance=math.dist(pad,pos)
            if not ((min_pad_distance-1e-8 if original_path else .30)<=site_distance<=2.40):
                continue
            all_anchors+=1
            errors=[error for layer in active_layers for error in
                    violations(pos,pos,layer,"via",tests[layer],ignored,caps)]
            if not any(row["uuid"] for row in errors):
                legal_vias_without_dqs+=1
                clear_without_dqs.append((pos,errors))
            if errors:
                score=(len(errors),round(math.dist(pos,pos_old),6),pos)
                if "via" not in nearest_fail or score<nearest_fail["via"][0]:
                    nearest_fail["via"]=(score,{"xy_mm":pos,"hits":errors})
                continue
            legal_vias+=1
            via_sites.append(pos)
            options=set(path_options(pad,pos))
            if original_path:
                for cut in range(1,min(3,len(original_path)-1)+1):
                    prefix=tuple(original_path[:-cut])
                    options.update(prefix[:-1]+tail for tail in path_options(prefix[-1],pos))
            for path in sorted(options):
                front=[error for a,b in zip(path,path[1:])
                       for error in violations(a,b,f,"front_stub",tests[f],ignored,caps)]
                if front:
                    score=(len(front),*geometric_cost(net,pos,path))
                    if "front" not in nearest_fail or score<nearest_fail["front"][0]:
                        nearest_fail["front"]=(score,{"xy_mm":pos,"path_mm":path,"hits":front})
                    continue
                self_ignore=removed_by_net[net]|ignore_pads
                independent=all(not next(violations(a,b,layer,kind,tests[layer],self_ignore,caps),None)
                                for a,b,layer,kind in [
                                    *((pos,pos,layer,"via") for layer in active_layers),
                                    *((a,b,f,"front_stub") for a,b in zip(path,path[1:])),
                                ])
                candidates.append({"cost":geometric_cost(net,pos,path),"via_xy_mm":pos,
                                   "path_mm":path,"legal_with_other_four_fixed":independent})
    multi_count=0
    if via_sites:
        site_to_path=multibend(pad,via_sites,tests[f],ignored,caps)
        distinct={(row["via_xy_mm"],row["path_mm"]) for row in candidates}
        for pos,path in site_to_path.items():
            if (pos,path) in distinct:
                continue
            multi_count+=1
            self_ignore=removed_by_net[net]|ignore_pads
            independent=all(not next(violations(a,b,layer,kind,tests[layer],self_ignore,caps),None)
                            for a,b,layer,kind in [
                                *((pos,pos,layer,"via") for layer in active_layers),
                                *((a,b,f,"front_stub") for a,b in zip(path,path[1:])),
                            ])
            candidates.append({"cost":geometric_cost(net,pos,path),"via_xy_mm":pos,
                               "path_mm":path,"legal_with_other_four_fixed":independent})
    candidates.sort(key=lambda hit:hit["cost"])
    return candidates, {"via_sites_examined":all_anchors,
                        "via_sites_clear_without_dqs_only":legal_vias_without_dqs,
                        "old_via_test_without_dqs":existing_geometry_dqs_excluded,
                        "nearest_sites_before_dqs":sorted(clear_without_dqs,key=lambda row:math.dist(row[0],pos_old))[:10],
                        "via_sites_clear_with_dqs":legal_vias,
                        "fanout_candidate_paths":len(candidates),
                        "extra_multibend_paths":multi_count,
                        "independent_candidate_paths":sum(row["legal_with_other_four_fixed"] for row in candidates),
                        "closest_blockers":{k:v[1] for k,v in nearest_fail.items()}}

def describe(net, row):
    close=min(return_vias,key=lambda via:math.dist(base.xy(via),row["via_xy_mm"]))
    return {**row,"nearest_existing_gnd_via": {"xy_mm":base.xy(close),"uuid":base.uid(close),
            "distance_mm":round(math.dist(base.xy(close),row["via_xy_mm"]),6)}}

def configuration(inherited):
    found={net:assess(net,inherited) for net in net_names}
    ordered=sorted(net_names,key=lambda net:len(found[net][0]))
    visits=0
    rank=None
    best=None

    def search(remaining,chosen,displacement,max_shift):
        nonlocal visits,rank,best
        if not remaining:
            score=round(max_shift,6),round(displacement,6)
            if rank is None or score<rank:
                rank=score
                best=chosen.copy()
            return
        net,*rest=remaining
        for row in found[net][0]:
            shift=row["cost"][0]
            if rank is not None and max(max_shift,shift)>rank[0]:
                break
            if rank is not None and max(max_shift,shift)==rank[0] and displacement+shift>rank[1]+1e-8:
                continue
            visits+=1
            node=row["via_xy_mm"],row["path_mm"]
            if all(paths_fit(node,(other["via_xy_mm"],other["path_mm"])) for other in chosen.values()):
                chosen[net]=row
                search(rest,chosen,displacement+shift,max(max_shift,shift))
                del chosen[net]

    if all(found[net][0] for net in net_names):
        search(ordered,{},0.,0.)
    return {
        "individual":{net:{**stats,"best_with_original_neighbors":next(
            (describe(net,row) for row in options if row["legal_with_other_four_fixed"]),None),
            "best_with_all_five_old_fanouts_removed":describe(net,options[0]) if options else None}
            for net,(options,stats) in found.items()},
        "joint":{"orders":[net for net in ordered],"candidate_evaluations":visits,
                 "max_and_total_shift_mm":rank,
                 "selected_fanouts":{net:describe(net,row) for net,row in best.items()} if best else None},
    }

if __name__ == "__main__":
    json_result={
        "board_sha256":base.digest,"dqs_detour_json_sha256":hashlib.sha256((review/"dqs-detour.json").read_bytes()).hexdigest(),
        "step_mm":step,"xy_reach_per_axis_mm":reach,"removed_footprint_items":replaced,
        "options":{"proposed_guards":configuration(False),
                   "no_regression_for_existing_pair_specific_clearance":configuration(True)},
    }
    assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
    print(json.dumps(json_result,indent=2))
