"""Rebuild a search witness on a private PCB and run native and reference checks."""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

import pcbnew as p

from bundle import BOX, CHECKPOINT, DIGEST, GUARD, N, PAD_F, P, REFERENCE, uid, xy
from pcb_preservation import verify_preservation
from rebuild_eth_rxd2_local import CLI, digest, open_counts, verify_pairs
from route_batch13_pmic_1v8d import loss, net_plane
from sections import paths_audit

LAYOUT = CHECKPOINT.parents[2]
USB = LAYOUT.parent / "usb-current-selector"
sys.path.insert(0,str(USB))
from verify_layout_delta import records


def xy_iu(coordinates):
    return p.VECTOR2I(*(round(a*1_000_000) for a in coordinates))


def load_project(source, target):
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(source.with_suffix(suffix), target.with_suffix(suffix))
    table = (source.parent / "fp-lib-table").read_text().replace("${KIPRJMOD}",str(source.parent))
    (target.parent / "fp-lib-table").write_text(table)


def drc(target, destination):
    env = dict(os.environ)
    env.setdefault("KICAD10_FOOTPRINT_DIR", "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints")
    subprocess.run([CLI,"pcb","drc","--format","json","-o",str(destination),str(target)],
                   check=True,capture_output=True,env=env)
    return json.loads(destination.read_text())


def signatures(report):
    return Counter((item["type"],item["severity"],tuple(sorted(
        (ref["uuid"],ref["pos"]["x"],ref["pos"]["y"]) for ref in item["items"])))
        for item in report["violations"])


def inside(coordinates, radius):
    return all(low+radius-1e-8 <= a <= high-radius+1e-8
               for a,low,high in zip(coordinates,BOX[:2],BOX[2:]))


def segment_width(raw, net, index, layer):
    if layer == p.F_Cu:
        return PAD_F
    return raw.get("width_overrides",{}).get(net,{}).get(str(index),raw["width_mm"])

def replay(raw, target):
    board = p.LoadBoard(str(CHECKPOINT))
    named = {uid(item):item for item in board.GetTracks()}
    selected = set(raw["routes"])
    moved = set()
    added = set()
    via_positions = {}
    for net in sorted(selected):
        info = raw["launches"][net]
        old_via = named[info["via_uuid"]]
        path = raw["routes"][net]
        path[0][1:] = info["pad_xy"]
        # An original straight launch retains its track UUID and the via.
        via_steps = [(a,b) for a,b in zip(path,path[1:]) if a[0]!=b[0]]
        transition, = via_steps
        via_xy = tuple(transition[0][1:])
        assert via_xy == tuple(transition[1][1:])
        via_positions[net] = via_xy
        new_via = via_xy != tuple(info["via_xy"])
        same_launch = not new_via and path[1]==transition[0]
        if new_via:
            assert inside(via_xy,GUARD)
            moved.add(info["via_uuid"])
            old_via.SetPosition(xy_iu(via_xy))
        if not same_launch:
            moved.add(info["track_uuid"])
            board.Remove(named[info["track_uuid"]])
        code = board.GetNetcodeFromNetname(net)
        for index,(a,b) in enumerate(zip(path,path[1:])):
            layer = a[0]
            if layer!=b[0] or (index==0 and same_launch):
                continue
            width = segment_width(raw,net,index,layer)
            assert inside(a[1:],width/2) and inside(b[1:],width/2)
            line = p.PCB_TRACK(board)
            line.SetNetCode(code)
            line.SetLayer(layer)
            line.SetWidth(p.FromMM(width))
            line.SetStart(xy_iu(a[1:]))
            line.SetEnd(xy_iu(b[1:]))
            key = str(uuid.uuid5(uuid.NAMESPACE_URL,f"phoenix:b0b:{net}:{index}:{a}:{b}:{width}"))
            line.SetUuid(p.KIID(key))
            board.Add(line)
            added.add(key)
    filler = p.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    p.SaveBoard(str(target),board)
    return moved,added,via_positions


def projections(board, layer, ignored):
    for tp in board.GetTracks():
        if isinstance(tp,p.PCB_VIA) or uid(tp) in ignored:
            continue
        if REFERENCE.get(tp.GetLayer())!=layer:
            continue
        shape = p.SHAPE_POLY_SET()
        tp.TransformShapeToPolygon(shape,tp.GetLayer(),0,p.FromMM(.0005),p.ERROR_OUTSIDE)
        yield tp,shape
    if layer == p.In1_Cu:
        for fp in board.GetFootprints():
            for pad in fp.Pads():
                if not pad.GetNetname().startswith("LPDDR4_") or not pad.IsOnLayer(p.F_Cu):
                    continue
                shape = p.SHAPE_POLY_SET()
                pad.TransformShapeToPolygon(shape,p.F_Cu,0,p.FromMM(.0005),p.ERROR_OUTSIDE)
                yield pad,shape


def reference_delta(old, new, ignored):
    result = {}
    for layer in (p.In1_Cu,p.In4_Cu):
        prev, after = net_plane(old,layer),net_plane(new,layer)
        lost = p.SHAPE_POLY_SET(prev)
        lost.BooleanSubtract(after)
        affected = []
        for obj,shape in projections(old,layer,ignored):
            if not shape.BBox().Intersects(lost.BBox()):
                continue
            shape.BooleanIntersection(lost)
            if shape.Area():
                pad = (obj.GetParentFootprint().GetReference()+"."+obj.GetNumber()
                       if isinstance(obj,p.PAD) else None)
                affected.append({"uuid":uid(obj),"pad":pad,"net":obj.GetNetname(),
                                 "area_mm2":shape.Area()/1e12})
        result[old.GetLayerName(layer)] = {
            "loss_mm2":lost.Area()/1e12,"gain_mm2":loss(after,prev),
            "unchanged_projection_loss":sorted(affected,key=lambda a:a["uuid"]),
        }
    return result


def verified(report, new):
    try:
        verify_pairs(new,report)
        return True
    except (ValueError,AssertionError) as error:
        return str(error)


def usb_check(layout, target, dest, pair_list, native_report):
    combined = dest / "usb"
    combined.mkdir(exist_ok=True)
    target_usb = combined / target.name
    load_project(USB / target.name,target_usb)
    temp = dest / "checkpoint.json"
    temp.write_text(json.dumps({"board":str(target),"sha256":digest(target),
                                "verified_pairs":pair_list}))
    for mode in ("write","check"):
        result = subprocess.run([sys.executable,"-B",str(USB/"verify_layout_delta.py"),str(temp),
                                 f"--{mode}-temporary-board",str(target_usb)],
                                capture_output=True,text=True)
        if result.returncode:
            return {"failed":result.stderr}
    report = drc(target_usb,combined/"drc.json")
    return {"layout_pairs":len(pair_list),"selector_pairs":4,
            "markers_match_native":signatures(report)==signatures(native_report),
            "opens_match_native":open_counts(report)==open_counts(native_report)}


def paired_geometry(raw):
    def segments(net):
        return [(a[0],a[1:],b[1:],math.dist(a[1:],b[1:]),segment_width(raw,net,index,a[0]))
                for index,(a,b) in enumerate(zip(raw["routes"][net],raw["routes"][net][1:]))
                if a[0]==b[0] and a[1:]!=b[1:]]

    results = {}
    for net,other in ((N,P),(P,N)):
        coupled = nominal = stretch = maximum = 0.
        for layer,a,b,d,width in segments(net):
            count = math.ceil(d/.0125)
            pitch = width+.20
            tangent = [(v-u)/d for u,v in zip(a,b)]
            neighbors = [(c,e) for there,c,e,length,other_width in segments(other) if there==layer and
                         width==other_width and
                         sum(t*(v-u)/length for t,u,v in zip(tangent,c,e))>=.98]
            for i in range(count):
                sample = [u+(v-u)*(i+.5)/count for u,v in zip(a,b)]
                valid = False
                for c,e in neighbors:
                    tangent_other = [(v-u)/math.dist(c,e) for u,v in zip(c,e)]
                    arc = sum(t*(v-u) for t,u,v in zip(tangent_other,c,sample))
                    if 0 <= arc <= math.dist(c,e):
                        projection = [u+t*arc for t,u in zip(tangent_other,c)]
                        if abs(math.dist(sample,projection)-pitch)<=.0275:
                            valid = True
                            break
                if valid:
                    coupled += d/count
                    stretch += d/count
                    maximum = max(maximum,stretch)
                    if layer != p.F_Cu and width==.20:
                        nominal += d/count
                else:
                    stretch = 0.
        results[net] = {"parallel_at_section_pitch_mm":round(coupled,4),
                        "longest_contiguous_mm":round(maximum,4),
                        "internal_parallel_at_020_020_mm":round(nominal,4)}
    return results

def endpoint_connectivity(board, raw, via_positions):
    board.BuildConnectivity()
    native = {uid(item):item for item in board.GetTracks()}
    out = {}
    for net,path in raw["routes"].items():
        info = raw["launches"][net]
        pad = board.FindFootprintByReference("U2").FindPadByNumber(info["pad"].split(".")[1])
        linked = {uid(item) for item in board.GetConnectivity().GetConnectedItems(pad)}
        last = path[-1]
        local = [uid(item) for item in native.values() if not isinstance(item,p.PCB_VIA)
                 and item.GetNetname()==net and item.GetLayer()==last[0]
                 and (xy(item.GetEnd())==tuple(last[1:]) or xy(item.GetStart())==tuple(last[1:]))]
        out[net] = {"pad":info["pad"],"terminal_layer":board.GetLayerName(last[0]),
                    "endpoint_xy_mm":last[1:],"via_xy_mm":via_positions[net],
                    "via_continuity":info["via_uuid"] in linked,
                    "terminal_continuity":len(local)==1 and local[0] in linked}
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry",type=Path)
    parser.add_argument("outdir",type=Path)
    args = parser.parse_args()
    args.outdir = args.outdir.resolve()
    args.outdir.mkdir(parents=True,exist_ok=True)
    raw = json.loads(args.geometry.read_text())
    assert digest(CHECKPOINT)==DIGEST==raw["sha256"]
    manifest = json.loads((LAYOUT/"layout-eth-cfg-ext-lcsc.json").read_text())
    baseline = json.loads((LAYOUT/manifest["drc"]).read_text())
    old = p.LoadBoard(str(CHECKPOINT))
    target = args.outdir / CHECKPOINT.name
    load_project(CHECKPOINT,target)
    moved,added,via_positions = replay(raw,target)
    before,after = (records(path.read_text()) for path in (CHECKPOINT,target))
    deltas = {key for key,entry in before.items() if after.get(key)!=entry}
    assert deltas==moved and set(after)-set(before)==added
    new = p.LoadBoard(str(target))
    allowed = list(moved)
    report = drc(target,args.outdir/"drc.json")
    paths = paths_audit(new,raw)
    pair = {}
    if N in paths and P in paths:
        pair["skew_mm"] = abs(paths[N]["total_mm"]-paths[P]["total_mm"])
        pair["parallel_geometry"] = paired_geometry(raw)
        pair["launch_xy_mm"] = {net:via_positions[net] for net in (N,P)}
    result = {
        "source_sha256":DIGEST,"geometry_routes":len(paths),
        "endpoint_connectivity":endpoint_connectivity(new,raw,via_positions),"moved_launch_objects":sorted(moved),
        "new_route_objects":len(added),"drc_counts":dict(Counter(v["type"] for v in report["violations"])),
        "new_markers":[[key,count] for key,count in (signatures(report)-signatures(baseline)).items()],
        "disappeared_markers":[[key,count] for key,count in (signatures(baseline)-signatures(report)).items()],
        "open_joins":len(report["unconnected_items"]),"open_nets":len(open_counts(report)),
        "open_delta":dict(open_counts(baseline)-open_counts(report)),
        "new_opens":dict(open_counts(report)-open_counts(baseline)),
        "inherited_layout_pairs":len(manifest["verified_pairs"]),
        "inherited_layout_pairs_pass":verified(manifest["verified_pairs"],new),
        "ground_delta":reference_delta(old,new,moved),"refilled_path_reference":paths,
        "pair_screen":pair,"usb":usb_check(manifest,target,args.outdir,manifest["verified_pairs"],report),
    }
    try:
        result["preservation"] = verify_preservation(old,new,replaced_copper=allowed)
    except AssertionError as error:
        result["preservation"] = str(error)
    (args.outdir/"verification.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
