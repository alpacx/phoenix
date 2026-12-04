"""Read-only, six-layer relocation screen for U1 partly exposed PTH."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path

import numpy as np
from shapely import distance, points, union_all
from shapely.geometry import LineString, Point, Polygon, box

from reconcile import FACES, Layer

ANNULUS=.225
HOLE=.10
COPPER=.0762
DRILL_CLEAR=.25
ANTIPAD=.425
STEP=.0125
RADIUS=.50
EPS=.0005
LAYERS=("F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu")
REFS={"F.Cu":"In1.Cu","In2.Cu":"In1.Cu","In3.Cu":"In4.Cu","B.Cu":"In4.Cu"}
MARGINS=(0.,.020,.075)


def poly(data):
    shapes=[Polygon(p[0],p[1:]) for p in data]
    return union_all([s if s.is_valid else s.buffer(0) for s in shapes])


def stroke(a,b,width):
    stem=LineString([a,b]) if list(a)!=list(b) else Point(a)
    return stem.buffer(width/2,quad_segs=32)


def geometry(native):
    metal=[];holes=[];zones=[]
    for row in native["items"]:
        kind=row["kind"]
        if kind=="pad":
            for layer,contours in row["geometry"].items():
                metal.append((layer,poly(contours),row))
            if row["hole"]:
                holes.append((poly(row["hole"]),row))
        elif kind=="via":
            circle=Point(row["xy"])
            for layer,diameter in row["layers"].items():
                metal.append((layer,circle.buffer(diameter/2,quad_segs=32),row))
            holes.append((circle.buffer(row["hole_mm"]/2,quad_segs=32),row))
        else:
            metal.append((row["layer"],stroke(row["start"],row["end"],row["width"]),row))
    for row in native["areas"]:
        zones.append((row["layer"],poly(row["geometry"]),row))
    return metal,holes,zones


def named(row,layer=None):
    return {k:row[k] for k in ("uid","kind","ref","net") if k in row}|({"layer":layer} if layer else {})


def distance_screen(pts, old, copper, holes, masks, keepouts):
    limits={}
    def test(name,shapes,required,old_policy=False):
        strict=np.ones(len(pts),bool); calibrated=strict.copy()
        tally=Counter()
        old_bad=0
        for layer,shape,row in shapes:
            ds=distance(pts,shape)
            if np.min(ds)>=required+EPS and not old_policy:
                continue
            original=shape.distance(old)
            if old_policy and original+EPS<required:
                old_bad+=1
            invalid=ds+EPS<required
            invalid_cal=ds+EPS<(min(original,required) if old_policy else required)
            strict &= ~invalid
            calibrated &= ~invalid_cal
            if np.any(invalid_cal):
                tally[(layer,row["uid"],row["net"],row.get("ref"))]+=int(np.sum(invalid_cal))
        limits[name]=(strict,calibrated,tally,old_bad)
    test("foreign_annulus",copper,ANNULUS+COPPER)
    test("foreign_drill",copper,HOLE+DRILL_CLEAR,True)
    test("hole_to_hole",[(None,s,r) for s,r in holes],HOLE+DRILL_CLEAR)
    test("keepout",keepouts,ANTIPAD)
    for margin in MARGINS:
        test(f"mask_paste_{margin:.3f}",masks,HOLE+margin)
    return limits


def connected_layers(old,metal,source):
    out={}
    for layer in LAYERS:
        same=[(shape,row) for side,shape,row in metal if side==layer and
              row["uid"]!=source["uid"] and row["net"]==source["net"]]
        touches=[(shape,row) for shape,row in same if shape.distance(old)<=ANNULUS+EPS]
        if not touches:
            continue
        union=union_all([shape for shape,row in same])
        islands=[union] if union.geom_type=="Polygon" else list(union.geoms)
        anchored=[shape for shape in islands if shape.distance(old)<=ANNULUS+EPS]
        widths=[row["width"] for shape,row in touches if row["kind"]=="track"]
        out[layer]={"touches":touches,"islands":anchored,"width":min(widths,default=.0762)}
    return out


def feed_options(new,old,incident,foreign,holes,track_areas,masks,net,mode):
    if not incident:
        return False,{"kind":"no_incident_copper"}
    for layer,contacts in incident.items():
        width=contacts["width"]
        route=stroke(old.coords[0],new.coords[0],width)
        for shape in contacts["islands"]:
            if route.intersection(shape).area<=1e-8:
                return False,{"kind":"feed_does_not_reach_prior_island","layer":layer}
        for side,shape,row in foreign:
            if side!=layer:
                continue
            gap=shape.distance(route)
            initial=max(0.,shape.distance(old)-width/2)
            threshold=min(COPPER,initial) if mode=="calibrated" else COPPER
            if gap+EPS<threshold:
                return False,named(row,side)
        for shape,row in holes:
            initial=max(0.,shape.distance(old)-width/2)
            threshold=min(DRILL_CLEAR,initial) if mode=="calibrated" else DRILL_CLEAR
            if shape.distance(route)+EPS<threshold:
                return False,named(row,layer)
        if any(layer==side and route.intersects(shape) for side,shape,row in track_areas):
            return False,{"kind":"rule_area","layer":layer}
        if layer in ("F.Cu","B.Cu"):
            for name,shape,row in masks:
                if name.startswith(layer[0]+".") and row["net"]!=net and route.intersects(shape):
                    return False,named(row,name)
    return True,None


def zone_projection(new,old,zones,metal, source):
    circle=new.buffer(ANTIPAD,quad_segs=32)
    losses=[]
    area={}
    for layer,shape,row in zones:
        if row["kind"]!="filled" or row["net"]==source["net"]:
            continue
        loss=shape.intersection(circle)
        if loss.area <=1e-8:
            continue
        area[layer]=round(loss.area,6)
        for side,projection,target in metal:
            if REFS.get(side)!=layer or target["kind"]=="via":
                continue
            if target["kind"]=="track" and target["net"]==source["net"] and projection.distance(old)<=ANNULUS+EPS:
                # The rerouted extension and same-net launch are not pre-existing
                # reference witnesses. They are reported separately.
                continue
            if loss.intersects(projection):
                a=loss.intersection(projection).area
                if a>1e-8:
                    losses.append({**named(target,side),"plane":layer,"area_mm2":round(a,6)})
    return {"new_antipad_over_existing_fill_mm2":area,
            "projected_reference_loss":sorted(losses,key=lambda r:(r["layer"],r["uid"]))}


def case_screen(row,metal,holes,zones,cam_masks,step):
    site=row["via_native_xy_mm"]
    old=Point(site)
    origin=np.asarray(site)
    axis=np.arange(-math.floor(RADIUS/step),math.floor(RADIUS/step)+1)*step
    dx,dy=np.meshgrid(axis,axis)
    offsets=np.column_stack([dx.ravel(),dy.ravel()])
    radius=np.linalg.norm(offsets,axis=1)
    offsets=offsets[(radius<=RADIUS+1e-10)&(radius>0)]
    samples=origin+offsets
    sort=np.lexsort((samples[:,1],samples[:,0],np.linalg.norm(offsets,axis=1)))
    samples=samples[sort]
    pts=points(samples)
    region=box(site[0]-RADIUS-.65,site[1]-RADIUS-.65,site[0]+RADIUS+.65,site[1]+RADIUS+.65)
    uid=row["via_uuid"]
    source=next(r for _,s,r in metal if r["uid"]==uid)
    local=[(l,s,r) for l,s,r in metal if r["uid"]!=uid and s.intersects(region)]
    foreign=[(l,s,r) for l,s,r in local if r["net"]!=source["net"]]
    near_holes=[(s,r) for s,r in holes if r["uid"]!=uid and s.intersects(region)]
    near_zones=[(l,s,r) for l,s,r in zones if s.intersects(region)]
    no_via=[(l,s,r) for l,s,r in near_zones if r["kind"]=="keepout" and r["no_via"]]
    no_track=[(l,s,r) for l,s,r in near_zones if r["kind"]=="keepout" and r["no_track"]]
    masks=[(side,s,r) for side,s,r in cam_masks if s.intersects(region)]
    terminals=connected_layers(old,local,source)
    filters=distance_screen(pts,old,foreign,near_holes,masks,no_via)
    evidence={}
    feeds={}
    projections={}
    for margin in MARGINS:
        mask_key=f"mask_paste_{margin:.3f}"
        for mode,index in (("strict",0),("calibrated",1)):
            names=(mask_key,"foreign_annulus","hole_to_hole","foreign_drill","keepout")
            eligible=np.ones(len(pts),bool)
            stage={}
            for name in names:
                eligible &= filters[name][index]
                stage[name]=int(np.sum(eligible))
            witnesses=[];rejected=Counter();connect=0;plane_free=0
            for i in np.flatnonzero(eligible):
                new=pts[i]
                tag=(i,mode)
                if tag not in feeds:
                    feeds[tag] = feed_options(new,old,terminals,foreign,near_holes,no_track,
                                             masks,source["net"],mode)
                valid,why=feeds[tag]
                if not valid:
                    rejected[why.get("uid",why["kind"])]+=1
                    continue
                connect+=1
                if i not in projections:
                    projections[i]=zone_projection(new,old,near_zones,local,source)
                proj=projections[i]
                passes=not proj["projected_reference_loss"]
                plane_free+=int(passes)
                witness={"via_center_mm":[round(v,6) for v in samples[i]],
                    "delta_mm":[round(v,6) for v in samples[i]-origin],
                    "travel_mm":round(float(np.linalg.norm(samples[i]-origin)),6),
                    **proj}
                if len(witnesses)<2 or (passes and not any(
                        not w["projected_reference_loss"] for w in witnesses)):
                    witnesses.append(witness)
            evidence[f"{mode}_{margin:.3f}"]={"stage_counts":stage,"straight_feed":connect,
                     "without_projected_loss":plane_free,"witnesses":witnesses,
                     "feed_rejections":dict(rejected.most_common(5))}
    obstacles={}
    for key in ("foreign_annulus","foreign_drill","hole_to_hole","mask_paste_0.000"):
        elements=filters[key][2].most_common(4)
        obstacles[key]=[{"layer":l,"uid":uid,"net":net,"ref":ref,"blocked_grid_nodes":n}
                        for (l,uid,net,ref),n in elements]
    return {"land":row["land"],"via_uuid":uid,"net":source["net"],"original_mm":site,
       "sample_count":len(pts),"baseline_drill_obstacle_count_below_025":filters["foreign_drill"][3],
       "directly_contacted_native_copper":{layer:[named(r,layer) for s,r in contacts["touches"]]
                                             for layer,contacts in terminals.items()},
       "original_same_layer_islands_by_contact":{layer:len(contacts["islands"])
                                             for layer,contacts in terminals.items()},
       "obstacles":obstacles,"profiles":evidence}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cam",type=Path)
    parser.add_argument("process",type=Path)
    parser.add_argument("native",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--step",type=float,default=STEP)
    parser.add_argument("--only",nargs="+")
    args=parser.parse_args()
    measured=json.loads(args.process.read_text())
    native=json.loads(args.native.read_text())
    assert measured["pcb_sha256"]==native["pcb_sha256"]
    metal,holes,zones=geometry(native)
    pad_inventory=json.loads((args.cam/"native.json").read_text())
    assert pad_inventory["sha256"]==native["pcb_sha256"]
    masks=[]
    for face,ext in FACES.items():
        for kind,suffix in (("mask",f"g{ext}s"),("paste",f"g{ext}p")):
            path,=args.cam.glob(f"*.{suffix}")
            layer=Layer(path)
            layer.pad_labels(pad_inventory)
            for i,shape in enumerate(layer.shapes):
                identity=layer.tagged(i)
                refs=identity.get("uuid",[])
                desc=identity.get("ref")
                pad=identity.get("pad")
                masks.append((f"{face}.{kind}",shape,
                              {"uid":refs[0] if refs else f"{face}.{kind}:{i}",
                               "net":identity["net"],"kind":kind,
                               "ref":f"{desc}.{pad}" if desc and pad else desc}))
    cases=[]
    for row in measured["geometry_rows"]:
        if args.only and row["land"] not in args.only:
            continue
        entry=case_screen(row,metal,holes,zones,masks,args.step)
        cases.append(entry)
        print(entry["land"],[(k,x["stage_counts"]["keepout"],x["straight_feed"],
              x["without_projected_loss"]) for k,x in entry["profiles"].items()],flush=True)
    data={"pcb_sha256":native["pcb_sha256"],"step_mm":args.step,"radius_mm":RADIUS,
          "fixed_zone_object_count":len(zones),"cases":cases}
    args.output.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
