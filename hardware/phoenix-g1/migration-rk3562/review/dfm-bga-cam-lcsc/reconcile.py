"""Reconcile KiCad pads with native Gerber/Excellon using Gerbonara and GEOS."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import warnings

from gerbonara import ExcellonFile, GerberFile
from gerbonara.graphic_objects import Flash, Line
from gerbonara.graphic_primitives import ArcPoly, Circle, Line as PrimitiveLine
from gerbonara.utils import MM
from shapely import STRtree, union_all
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import nearest_points

FACES={"F":"t","B":"b"}
TARGETS={"U1":"F","U2":"F","U8001":"B"}
CURVE_ERROR=.0001
QUADRANT_SEGMENTS=64
NEAR=1.5

def measure(v):
    return round(v,6)

def coord(x,y):
    # Gerber and Excellon use Y up when exported with absolute origin.
    return (measure(x),measure(-y))

def native_xy(a):
    return tuple(a)

def geometry(obj):
    shape=None
    for part in obj.to_primitives(MM):
        if isinstance(part,Circle):
            polygon=Point(coord(part.x,part.y)).buffer(part.r,quad_segs=QUADRANT_SEGMENTS)
        elif isinstance(part,PrimitiveLine):
            points=[coord(part.x1,part.y1),coord(part.x2,part.y2)]
            curve=Point(points[0]) if points[0]==points[1] else LineString(points)
            polygon=curve.buffer(part.width/2,quad_segs=QUADRANT_SEGMENTS)
        else:
            outline=part if isinstance(part,ArcPoly) else part.to_arc_poly()
            polygon=Polygon([coord(x,y) for x,y in outline.approximate_arcs(CURVE_ERROR).outline])
            if not polygon.is_valid:
                polygon=polygon.buffer(0)
        if shape is None:
            assert part.polarity_dark
            shape=polygon
        elif part.polarity_dark:
            shape=shape.union(polygon)
        else:
            shape=shape.difference(polygon)
    assert shape is not None and shape.is_valid and not shape.is_empty
    return shape

def net_attr(obj):
    label=obj.attrs.get(".N",("",))[0]
    return "" if label=="N/C" else label

def label(obj):
    attrs=obj.attrs
    pad=attrs.get(".P",())
    return {"ref":pad[0] if pad else next(iter(attrs.get(".C",())),None),
            "pad":pad[1] if len(pad)>=2 else None,
            "net":net_attr(obj),"kind":type(obj).__name__}

def key_line(obj):
    return tuple(sorted((coord(obj.x1,obj.y1),coord(obj.x2,obj.y2))))

class Layer:
    def __init__(self,path):
        self.path=path
        self.objects=GerberFile.open(path).objects
        assert all(obj.polarity_dark for obj in self.objects)
        self.shapes=[geometry(x) for x in self.objects]
        self.tree=STRtree(self.shapes)
        self.at=defaultdict(list)
        for i,obj in enumerate(self.objects):
            if isinstance(obj,Flash):
                self.at[coord(obj.x,obj.y)].append(i)

    def set_identities(self,face,board):
        pads=defaultdict(list)
        for pad in board["pads"]:
            pads[(pad["ref"],pad["pad"],native_xy(pad["xy_mm"]))].append(pad["uuid"])
        vias=defaultdict(list)
        for via in board["vias"]:
            vias[(native_xy(via["xy_mm"]),via["net"])].append(via["uuid"])
        tracks=defaultdict(list)
        for t in board["tracks"]:
            if t["layer"]==f"{face}.Cu":
                tracks[(tuple(map(tuple,t["endpoints_mm"])),t["width_mm"],t["net"])].append(t["uuid"])
        self.ids={}
        for i,obj in enumerate(self.objects):
            info=label(obj)
            if info["pad"] is not None:
                ids=pads[info["ref"],info["pad"],coord(obj.x,obj.y)]
            elif isinstance(obj,Flash):
                ids=vias[coord(obj.x,obj.y),info["net"]]
            else:
                ids=tracks[key_line(obj),measure(obj.aperture.diameter),info["net"]]
            self.ids[i]=sorted(ids)

    def pad_labels(self,board):
        by_location=defaultdict(list)
        for pad in board["pads"]:
            by_location[(pad["ref"],native_xy(pad["xy_mm"]))].append(pad)
        self.land_info={}
        for i,obj in enumerate(self.objects):
            if not isinstance(obj,Flash):
                continue
            info=label(obj)
            matches=by_location[info["ref"],coord(obj.x,obj.y)]
            if len(matches)==1:
                pad=matches[0]
                self.land_info[i]={"pad":pad["pad"],"uuid":[pad["uuid"]],"net":pad["net"],
                                   "xy_mm":pad["xy_mm"]}

    def tagged(self,i):
        return {**label(self.objects[i]),**self.land_info.get(i,{})}

    def matching_land(self,pad,kind):
        at=native_xy(pad["xy_mm"])
        result=[]
        for i in self.at[at]:
            ids=label(self.objects[i])
            if ids["ref"]==pad["ref"] and (kind!="copper" or ids["pad"]==pad["pad"]):
                result.append(i)
        return result

    def neighbor(self,shape,predicate):
        idx=[int(i) for i in self.tree.query(shape.buffer(NEAR)) if predicate(int(i))]
        if not idx:
            return None
        dist,i=min((shape.distance(self.shapes[j]),j) for j in idx)
        target=self.shapes[i]
        before,after=nearest_points(shape,target)
        return {"distance_mm":measure(dist),"source_xy_mm":[measure(v) for v in before.coords[0]],
                "target_xy_mm":[measure(v) for v in after.coords[0]],
                "overlap_mm2":measure(shape.intersection(target).area) if not dist else 0.,
                "cam_index":i,**self.tagged(i)}

def all_drills(folder):
    drills=[]
    for kind in ("PTH","NPTH"):
        path=folder/f"phy-joint-{kind}.drl"
        # KiCad emits a global absolute G90 immediately after M95/%.
        # Gerbonara warns about its header location and handles it.
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore",message=r'.*G90 header statement found after end of header',category=SyntaxWarning)
            data=ExcellonFile.open(path)
        for item in data.objects:
            location=coord(item.x,item.y) if isinstance(item,Flash) else tuple(
                measure((a+b)/2) for a,b in zip(*key_line(item)))
            drills.append({"plating":kind,"shape":geometry(item),"xy_mm":location,
                           "diameter_mm":measure(item.aperture.diameter),"kind":type(item).__name__})
    return drills

def aperture_diameter(obj):
    parts=list(obj.to_primitives(MM))
    assert len(parts)==1 and isinstance(parts[0],Circle)
    return measure(2*parts[0].r)

def identify_all_land(pad,face,layers):
    layer=pad["layers"][face]
    results={}
    for kind in ("copper","mask","paste"):
        indices=layers[face,kind].matching_land(pad,kind)
        assert len(indices)==int(layer[kind]),(pad,kind,indices)
        results[kind]=indices[0] if indices else None
    return results

def closest_drill(shape, drills, drill_tree):
    index=min(int(i) for i in drill_tree.query_nearest(shape))
    distance=shape.distance(drills[index]["shape"])
    d=drills[index]
    return {"distance_mm":measure(distance),"xy_mm":d["xy_mm"],
            "diameter_mm":d["diameter_mm"],"plating":d["plating"],
            "owner":d["owner"],"overlap_mm2":measure(shape.intersection(d["shape"]).area) if not distance else 0.}

def via_inventory(board,drills,layers):
    native_holes=defaultdict(list)
    for via in board["vias"]:
        native_holes[tuple(via["xy_mm"]),via["drill_mm"],"PTH"].append(via)
    for pad in board["pads"]:
        if pad["drill_mm"][0]:
            for plating in ("PTH","NPTH"):
                native_holes[tuple(pad["xy_mm"]),min(pad["drill_mm"]),plating].append(pad)
    for hole in drills:
        matches=native_holes[hole["xy_mm"],hole["diameter_mm"],hole["plating"]]
        if not matches:
            matches=[row for (xy,size,plating),rows in native_holes.items()
                     if size==hole["diameter_mm"] and plating==hole["plating"]
                     and max(abs(a-b) for a,b in zip(xy,hole["xy_mm"]))<=.000500001
                     for row in rows]
        hole["owner"]=[{"uuid":row["uuid"],"net":row["net"],
                        "ref":row.get("ref"),"pad":row.get("pad"),"native_xy_mm":row["xy_mm"]} for row in matches]
    targets={}
    for ref,points in board["courtyards_mm"].items():
        polygon=Polygon(points)
        scoped=[h for h in drills if h["shape"].intersects(polygon)]
        assert all(len(h["owner"])==1 for h in scoped), (ref, [(h["xy_mm"], h["owner"]) for h in scoped if len(h["owner"])!=1])
        notes=[]
        for hole in scoped:
            overlap={}
            for face in FACES:
                overlap[face]={}
                for kind in ("mask","paste"):
                    layer=layers[face,kind]
                    shape=hole["shape"]
                    overlaps=[int(i) for i in layer.tree.query(shape,predicate="intersects")
                              if layer.shapes[i].intersection(shape).area > 1e-10]
                    inside=union_all([layer.shapes[i] for i in overlaps]).intersection(shape)
                    overlap[face][kind]={"exposed_area_mm2":measure(inside.area),
                         "intersecting_flashes":[{"cam_index":i,**layer.tagged(i)} for i in overlaps]}
            entry={key:value for key,value in hole.items() if key!="shape"}
            owner=hole["owner"][0]["uuid"]
            via=next((v for v in board["vias"] if v["uuid"]==owner),None)
            if via:
                entry["padstack_tented"]=via["tented"]
                entry["dedicated_via_mask_flashes"]={
                    side:sum(label(layer.objects[i])["ref"] is None
                             for i in layer.at[tuple(via["xy_mm"])])
                    for side in FACES for layer in (layers[side,"mask"],)
                }
                assert all(not entry["dedicated_via_mask_flashes"][side]
                           for side in FACES if via["tented"][side])
            entry["exposure"]=overlap
            notes.append(entry)
        targets[ref]={"holes":sorted(notes,key=lambda h:(h["xy_mm"],h["plating"])),
                      "drill_types":dict(Counter(h["plating"] for h in scoped))}
    return targets

def hashes(folder):
    result={}
    date_lines=br'(?m)^%TF.CreationDate,.*\r?\n|^G04 Created by KiCad .*\r?\n|^; DRILL file .* date .*\r?\n|^; #@! TF.CreationDate,.*\r?\n'
    for path in sorted(folder.glob("phy-joint-*")):
        if path.suffix in (".gts",".gbs",".gtp",".gbp",".gtl",".gbl",".drl"):
            normalized=re.sub(date_lines,b'',path.read_bytes())
            result[path.name]=sha256(normalized).hexdigest()
    assert len(result)==8
    return result

def analyze(board,folder):
    layers={}
    for face,ext in FACES.items():
        for kind,suffix in (("copper",f"g{ext}l"),("mask",f"g{ext}s"),("paste",f"g{ext}p")):
            path,=folder.glob(f"*.{suffix}")
            layer=layers[face,kind]=Layer(path)
            layer.pad_labels(board)
            if kind=="copper":
                layer.set_identities(face,board)
    drills=all_drills(folder)
    scopes=via_inventory(board,drills,layers)
    drill_tree=STRtree([hole["shape"] for hole in drills])
    pads=[]
    for pad in board["pads"]:
        ref=pad["ref"]
        if ref not in TARGETS:
            continue
        face=TARGETS[ref]
        opposite="B" if face=="F" else "F"
        matches=identify_all_land(pad,face,layers)
        assert all(v is None for v in identify_all_land(pad,opposite,layers).values())
        copper,mask,paste=(layers[face,k] for k in ("copper","mask","paste"))
        ci,mi,pi=(matches[k] for k in ("copper","mask","paste"))
        assert copper.ids[ci]==[pad["uuid"]]
        d=pad["layers"][face]["copper_diameter_mm"]
        m=pad["layers"][face]["mask_margin_mm"]
        px,py=pad["layers"][face]["paste_margin_mm"]
        assert px==py
        sizes={kind:aperture_diameter(layers[face,kind].objects[i]) for kind,i in matches.items()}
        assert sizes=={"copper":d,"mask":measure(d+2*m),"paste":measure(d+2*px)}
        sh=mask.shapes[mi]
        def foreign(i):
            return i!=ci and (not pad["net"] or net_attr(copper.objects[i])!=pad["net"])
        beyond=copper.neighbor(sh,foreign)
        if beyond is not None:
            beyond["uuid"]=copper.ids[beyond["cam_index"]]
        pads.append({"ref":ref,"pad":pad["pad"],"uuid":pad["uuid"],"face":face,
                     "xy_mm":pad["xy_mm"],"net":pad["net"],"diameters_mm":sizes,
                     "mask_to_foreign_copper":beyond,"mask_registration_radial_margin_mm":m,
                     "mask_web":mask.neighbor(sh,lambda i:i!=mi),
                     "paste_web":paste.neighbor(paste.shapes[pi],lambda i:i!=pi),
                     "near_drill_from_mask":closest_drill(sh,drills,drill_tree),
                     "near_drill_from_paste":closest_drill(paste.shapes[pi],drills,drill_tree)})
    packages={}
    for ref in TARGETS:
        rows=[row for row in pads if row["ref"]==ref]
        metrics={}
        for key in ("mask_to_foreign_copper","mask_web","paste_web","near_drill_from_mask","near_drill_from_paste"):
            known=[r for r in rows if r[key] is not None]
            critical=min(known,key=lambda r:r[key]["distance_mm"])
            metrics[key]={"source_pad":critical["pad"],"source_pad_uuid":critical["uuid"],"source_pad_xy_mm":critical["xy_mm"],**critical[key]}
        aperture=rows[0]["diameters_mm"]["paste"]
        packages[ref]={"face":TARGETS[ref],"land_count":len(rows),
            "land_cu_mask_paste_mm":rows[0]["diameters_mm"],"minima":metrics,
            "circle_paste_area_ratio":{str(t):measure(aperture/(4*t)) for t in (.08,.10,.12)},
            "mask_critical_count_by_clearance_mm":{str(c):sum(
                r["mask_to_foreign_copper"] is not None and r["mask_to_foreign_copper"]["distance_mm"]<c
                for r in rows) for c in (.05,.075,.09,.10)}}
        # No additional tagged flashes on either face, including copper.
        for kind in ("copper","mask","paste"):
            for face in FACES:
                objs=layers[face,kind].objects
                assert sum(isinstance(o,Flash) and label(o)["ref"]==ref for o in objs)==(
                    len(rows) if face==TARGETS[ref] else 0)
    for ref,scope in scopes.items():
        exceptions=[]
        for hole in scope["holes"]:
            for side in FACES:
                quantity=hole["exposure"][side]
                if not any(quantity[k]["exposed_area_mm2"] for k in ("mask","paste")):
                    continue
                touched=quantity["mask"]["intersecting_flashes"]
                native_net=hole["owner"][0]["net"]
                exceptions.append({
                    "face":side,"xy_mm":hole["xy_mm"],"drill_diameter_mm":hole["diameter_mm"],
                    "drill_owner":hole["owner"][0],
                    "mask_exposed_mm2":quantity["mask"]["exposed_area_mm2"],
                    "paste_overlap_mm2":quantity["paste"]["exposed_area_mm2"],
                    "target_pad_net_identity":["same_net" if opening["net"]==native_net else
                        "other_or_unassigned_net" for opening in touched],
                    "intersecting_mask_flashes":touched,
                    "intersecting_paste_flashes":quantity["paste"]["intersecting_flashes"],
                })
        packages[ref]["courtyard_drills"]=len(scope["holes"])
        packages[ref]["courtyard_drill_aperture_overlaps"]=exceptions
    return {"pcb_sha256":board["sha256"],"kicad_version":board["version"],
            "cam_sha256_without_timestamps":hashes(folder),
            "drill_objects":len(drills),"geometry_curve_error_mm":CURVE_ERROR,
            "packages":packages,"courtyard_drills":scopes,"pads":pads}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    board=json.loads((args.folder/"native.json").read_text())
    output=analyze(board,args.folder)
    pads=output.pop("pads")
    holes=output.pop("courtyard_drills")
    args.output.mkdir(exist_ok=True,parents=True)
    for name,value in (("summary",output),("courtyard-drills",holes)):
        (args.output/f"{name}.json").write_text(json.dumps(value,indent=2,sort_keys=True)+"\n")
    compact=",\n".join("  "+json.dumps(row,sort_keys=True,separators=(",",":")) for row in pads)
    (args.output/"land-reconciliation.json").write_text("[\n"+compact+"\n]\n")

if __name__=="__main__":
    main()
