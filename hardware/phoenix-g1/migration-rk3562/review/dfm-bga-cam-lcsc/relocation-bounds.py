"""Conservative continuous coverage of blocked sites under the planar model."""
import argparse
from itertools import combinations
import json
import math
from pathlib import Path
from runpy import run_path

from shapely import union_all
from shapely.geometry import Point,box


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cam",type=Path)
    parser.add_argument("native",type=Path)
    parser.add_argument("screen",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    helper=run_path(str(Path(__file__).with_name("relocation-screen.py")))
    native=json.loads(args.native.read_text())
    screen=json.loads(args.screen.read_text())
    assert native["pcb_sha256"]==screen["pcb_sha256"]
    metal,holes,zones=helper["geometry"](native)
    outer=helper["RADIUS"]
    # Slightly enlarge the sampled disk so it includes the true circular test domain.
    bound=outer/math.cos(math.pi/256)
    spare=.0015
    radii={"annulus":helper["ANNULUS"]+helper["COPPER"]-spare,
           "drill_to_metal":helper["HOLE"]+helper["DRILL_CLEAR"]-spare,
           "hole":helper["HOLE"]+helper["DRILL_CLEAR"]-spare}
    masks=[shape for ext in helper["FACES"].values() for suf in ("s","p")
           for path in args.cam.glob(f"*.g{ext}{suf}")
           for shape in helper["Layer"](path).shapes]
    rows=[]
    for site in screen["cases"]:
        if all(site["profiles"][f"strict_{m:.3f}"]["stage_counts"]["keepout"]
               for m in helper["MARGINS"]):
            continue
        x,y=site["original_mm"]
        neighborhood=box(x-.95,y-.95,x+.95,y+.95)
        other_metal=[s for layer,s,row in metal if row["net"]!=site["net"] and s.intersects(neighborhood)]
        other_holes=[s for s,row in holes if row["uid"]!=site["via_uuid"] and s.intersects(neighborhood)]
        blocked=[s.buffer(radii["drill_to_metal"],quad_segs=32) for s in other_metal]
        blocked.extend(s.buffer(radii["hole"],quad_segs=32) for s in other_holes)
        blocked.extend(s.buffer(helper["ANTIPAD"]-spare,quad_segs=32) for _,s,row in zones
                       if row.get("no_via") and s.intersects(neighborhood))
        disk=Point(x,y).buffer(bound,quad_segs=64)
        remaining=disk.difference(union_all(blocked))
        result={"land":site["land"],"via_uuid":site["via_uuid"],"profiles":{}}
        local_masks=[s for s in masks if s.intersects(neighborhood)]
        for margin in helper["MARGINS"]:
            data=remaining.difference(union_all([s.buffer(helper["HOLE"]+margin-spare,quad_segs=32)
                                               for s in local_masks]))
            result["profiles"][f"{margin:.3f}"]={"empty":data.is_empty,
                "remaining_area_mm2":round(data.area,9),
                "bounds_mm":[round(v,6) for v in data.bounds] if not data.is_empty else []}
        rows.append(result)
    profiles={}
    for margin in helper["MARGINS"]:
        key=f"{margin:.3f}"
        cases={r["land"]:r["profiles"][f"strict_{key}"] for r in screen["cases"]}
        profiles[key]={"grid_no_via_centers":sorted(land for land,r in cases.items()
                        if not r["stage_counts"]["keepout"]),
                       "straight_feed_sites":sum(r["straight_feed"]>0 for r in cases.values()),
                       "projection_loss_free_sites":sum(r["without_projected_loss"]>0 for r in cases.values()),
                       "continuous_domain_empty":sorted(row["land"] for row in rows
                           if row["profiles"][key]["empty"])}
        chosen={land:next((w["via_center_mm"] for w in profile["witnesses"]
                          if not w["projected_reference_loss"]),None) for land,profile in cases.items()}
        centers=.575
        profiles[key]["simultaneous_conflicts_among_first_projection_clear_witnesses"]=[
            {"lands":[first,second],"xy_mm":[a,b],"center_distance_mm":round(math.dist(a,b),6),
             "center_min_mm":centers}
            for (first,a),(second,b) in combinations(chosen.items(),2)
            if a and b and math.dist(a,b)<centers]
    args.output.write_text(json.dumps({"pcb_sha256":native["pcb_sha256"],"outer_domain_radius_mm":bound,
                                      "obstacle_erosion_mm":spare,"sites":rows,"aggregate":profiles},
                                     indent=2,sort_keys=True)+"\n")


if __name__=="__main__":
    main()
