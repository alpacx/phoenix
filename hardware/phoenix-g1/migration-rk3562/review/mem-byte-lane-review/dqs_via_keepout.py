"""Parameterized read-only DQS gate clearance with a fixed memory fanout."""
import hashlib
import json
import math
from collections import Counter

import pcbnew as p

import dqs_alt_gate as alt
import dqs_launch as base

layer=p.In3_Cu
original=alt.nearby(layer)
dq5="8965c486-2c6a-4514-8720-8f056b39cb2e"
dq6="ebd15138-8aec-41d1-b09e-d1e5ce876f36"
dq1="34c47fed-acae-410b-a697-dfdfbdfb08cc"
dq2="ec504dc0-5033-40b1-be72-99bce42b1e94"
dq4="b1c08b49-54db-4267-b902-9c080b700536"
dm0="42b6e615-4079-404d-96a8-e6e6508437d0"
east=(dq5,dq6)
west=(dq2,dq1)
lookup={row[0]:row for row in original}
for uid in (*east,*west,dq4,dm0):
    assert lookup[uid][5:]==(.225,.1)
    assert lookup[uid][2]==lookup[uid][3]

alt.pitches=(.4,.425,.45,.55,.65,.8,1.0)
alt.gates={
    "east_col_dq5_dq6":("x",28.40,13.05,14.05),
    "east_after_col":("x",29.25,12.25,15.10),
    "west_col_dq2_dq1":("x",27.00,11.75,14.55),
    "west_after_col":("x",26.35,11.75,14.55),

}
local=(25.95,11.15,29.70,15.35)
east_gates=["east_col_dq5_dq6","east_after_col"]
west_gates=["west_col_dq2_dq1","west_after_col"]
paired_cache={}

def with_geometry(selected,diameter,drill,*,clearance=alt.COPPER):
    chosen=set(selected)
    result=[]
    for row in original:
        uid,net,a,b,_,cr,dr=row
        if uid not in chosen:
            result.append(row)
        elif diameter>0 or drill>0:
            rc=diameter/2
            rd=drill/2
            r=max(rc+alt.WIDTH/2+clearance if rc else 0,
                  rd+alt.WIDTH/2+alt.HOLE if rd else 0)
            result.append((uid,net,a,b,r,rc,rd))
        else:
            assert cr>0 and dr>0
    return result

def compact(paired):
    out={**paired}
    out["gates"]={}
    for gate,row in paired["gates"].items():
        paths={}
        for net,path in row["paths"].items():
            mid=[b for a,b,c in zip(path,path[1:],path[2:])
                 if abs(base.signed_area(a,b,c))>1e-8 or not (
                     min(a[0],c[0])<=b[0]<=max(a[0],c[0]) and
                     min(a[1],c[1])<=b[1]<=max(a[1],c[1]))]
            paths[net]=[path[0],*mid,path[-1]]
        out["gates"][gate]={**row,"paths":paths}
    return out

def probe(name,selected,d,dr,clearance=alt.COPPER):
    obs=with_geometry(selected,d,dr,clearance=clearance)
    check_gates=west_gates if selected==west else east_gates
    mask=tuple((item[0],item[4]) for item in obs)
    cache_key=tuple(check_gates),mask
    if cache_key not in paired_cache:
        paired_cache[cache_key]=compact(alt.pair_search(
            obs,check_gates,center_bounds=local,state_limit=22000))
    result=paired_cache[cache_key]
    measured={
        gate:alt.section(alt.gates[gate],obs)
        for gate in ("east_col_dq5_dq6","west_col_dq2_dq1")
    }
    return {"name":name,"paired_tested_gates":check_gates,"modified_via_uuids":selected,"land_diameter_mm":d,"drill_diameter_mm":dr,
            "copper_clearance_mm":clearance,
            "single_via_center_keepout_radius_mm":round(max(
                d/2+alt.WIDTH/2+clearance if d else 0,
                dr/2+alt.WIDTH/2+alt.HOLE if dr else 0),6),
            "section":measured,"paired_graph":result}

def reference_reading(path):
    polygons=[zone.GetFilledPolysList(p.In4_Cu) for zone in base.board.Zones()
              if zone.GetNetname()=="GND" and zone.HasFilledPolysForLayer(p.In4_Cu)]
    total=uncovered=longest=current=0.
    for a,b in zip(path,path[1:]):
        length=math.dist(a,b)
        total+=length
        count=math.ceil(length/.020)
        for i in range(count):
            ratio=(i+.5)/count
            pt=p.VECTOR2I(*(round((x+(y-x)*ratio)*1000000) for x,y in zip(a,b)))
            if any(poly.Contains(pt) for poly in polygons):
                current=0.
            else:
                uncovered+=length/count
                current+=length/count
                longest=max(longest,current)
    return {"length_mm":round(total,6),"old_in4_uncovered_mm":round(uncovered,6),
            "old_in4_maximum_uncovered_run_mm":round(longest,6)}

def staggered(d,dr,n_y,p_y):
    obs=with_geometry(east,d,dr)
    paths={
        base.n:(alt.starts[base.n],(27.95,13.10),(28.10,n_y),(29.25,n_y)),
        base.s:(alt.starts[base.s],(27.925,p_y),(29.25,p_y)),
    }
    by_net={}
    for net,path in paths.items():
        local=[]
        for a,b in zip(path,path[1:]):
            for uid,other,c,e,r,rc,rd in (*obs,alt.partner(net)):
                distance=base.segment_distance(a,b,c,e)
                local.append({"net":other,"uuid":uid,"obstacle_start_mm":c,
                              "clearance_larger_than_guard_mm":round(distance-r,6),
                              "copper_gap_mm":round(distance-rc-alt.WIDTH/2,6) if rc else None,
                              "drill_gap_mm":round(distance-rd-alt.WIDTH/2,6) if rd else None})
        by_net[net]={"polyline_mm":path,"nearest_guard":min(local,key=lambda r:r["clearance_larger_than_guard_mm"]),
                     "closest_other_obstacles":sorted(local,key=lambda r:r["clearance_larger_than_guard_mm"])[:8],
                     **reference_reading(path)}
    n=paths[base.n]
    s=paths[base.s]
    gap=min(base.segment_distance(a,b,c,e) for a,b in zip(n,n[1:]) for c,e in zip(s,s[1:]))-alt.WIDTH
    return {"projected_land_diameter_mm":d,"projected_drill_diameter_mm":dr,"nets":by_net,
            "minimum_pair_edge_gap_mm":round(gap,6),
            "length_difference_mm":round(abs(by_net[base.n]["length_mm"]-by_net[base.s]["length_mm"]),6),
            "passes_obstacle_and_pair_guards": gap>=.2-1e-8 and all(
                row["nearest_guard"]["clearance_larger_than_guard_mm"]>=-1e-6 for row in by_net.values())}

rules=json.loads(base.path.with_suffix(".kicad_pro").read_text())["board"]["design_settings"]["rules"]
rule_values={key:rules[key] for key in ("min_via_diameter","min_through_hole_diameter",
                                      "min_microvia_diameter","min_microvia_drill",
                                      "min_hole_clearance","min_hole_to_hole")}
original_east=math.dist(lookup[dq5][2],lookup[dq6][2])
width,spacing,copper,hole=alt.WIDTH,alt.SPACING,alt.COPPER,alt.HOLE
r=(original_east-spacing)/2
r_one=original_east-spacing-lookup[dq6][4]
assert abs(r_one-.375)<1e-8
probes=[
    ("unchanged",(),.45,.20,.20),
    ("east_pair_0p30_through_drill",east,.30,.20,.20),
    ("east_pair_0p30_smaller_drill",east,.30,.10,.20),
    ("east_pair_0p25_smaller_drill",east,.25,.10,.20),
    ("east_pair_0p20_smaller_drill",east,.20,.10,.20),
    ("east_pair_absent_on_in3",east,0.,0.,.20),
    ("west_pair_0p30_smaller_drill",west,.30,.10,.20),
    ("nearby_signal_vias_0p30_smaller_drill",(*east,*west,dq4,dm0),.30,.10,.20),
    ("nearby_signal_vias_0p25_smaller_drill",(*east,*west,dq4,dm0),.25,.10,.20),
    ("east_pair_current_land_hypothetical_clearance",east,.45,.20,.125),
]
result={
    "board_sha256":base.digest,"layer":base.board.GetLayerName(layer),"rule_values":rule_values,
    "actual_via_layer_span_counts":dict(sorted(Counter(
        f"{base.board.GetLayerName(v.TopLayer())}–{base.board.GetLayerName(v.BottomLayer())}"
        for v in base.vias).items())),
    "stack_layers":[base.board.GetLayerName(layer_id) for layer_id in base.board.GetEnabledLayers().CuStack()],
    "dqs_through_launches_unchanged_mm":alt.starts,"gate_definitions":alt.gates,
    "center_window_mm":local,"grid_mm":alt.STEP,"graph_pitch_mm":alt.pitches,
    "east_vias":{"via_rows":[lookup[uid] for uid in east],"center_distance_mm":round(original_east,6)},
    "critical_gate":{"track_width_mm":width,"pair_center_separation_mm":spacing,
        "max_symmetric_keepout_radius_mm":round(r,6),
        "max_symmetric_keepout_diameter_mm":round(2*r,6),
        "max_symmetric_land_diameter_mm":round(2*(r-width/2-copper),6),
        "max_symmetric_drill_diameter_mm":round(2*(r-width/2-hole),6),
        "max_land_diameter_if_only_one_changes_mm":round(2*(r_one-width/2-copper),6),
        "max_drill_diameter_if_only_one_changes_mm":round(2*(r_one-width/2-hole),6),
        "max_copper_clearance_preserving_both_current_diameters_mm":round(r-width/2-.225,6),
        "west_symmetric_max_land_diameter_for_offset_0p2_mm":round(
            2*(math.hypot(r,.2)-width/2-copper),6)},
    "cases":[probe(*row) for row in probes],
    "staggered_fixed_launch_paths":[
        staggered(.45,.20,13.35,13.75),
        staggered(.30,.20,13.35,13.75),
        staggered(.30,.10,13.35,13.75),
        staggered(.25,.10,13.3375,13.7625),
    ],
}
assert hashlib.sha256(base.path.read_bytes()).hexdigest()==base.digest
print(json.dumps(result,indent=2))
