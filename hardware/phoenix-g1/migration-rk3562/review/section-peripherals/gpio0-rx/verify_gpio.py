"""Refill has already been saved. All connectivity and polygon tests reload from disk."""
import hashlib
import json
import re
from collections import Counter
import pcbnew as k
from audit import bbox, group, load, opens, partitions, plane, shape, sig
from delta import (ROOT, PROJECT, LAYOUT, NAME, PARENT, board, digest, key, point,
                   save_json, terminal, uid)
from pose import BASE, CENTER, GPIO, GPIO_PADS, GPIO_VIA, OLD, POSE, SUPPLY, TAGS, WINDOW
from verify_layout_delta import check_connectivity, records, write_combined_layout

def read(path):
    return json.loads(path.read_text())

def rectangle(lo,hi):
    p=k.SHAPE_POLY_SET()
    p.NewOutline()
    for corner in (lo,(hi[0],lo[1]),hi,(lo[0],hi[1])):
        p.Append(point(corner))
    return p

def areas(before,after,stage):
    refs={k.F_Cu:k.In1_Cu,k.In2_Cu:k.In1_Cu,k.In3_Cu:k.In4_Cu,k.B_Cu:k.In4_Cu, k.In1_Cu:k.In4_Cu, k.In4_Cu:k.In1_Cu}
    tracks=[t for t in after.GetTracks() if not isinstance(t,k.PCB_VIA)]
    report={}
    for layer in (k.In1_Cu,k.In4_Cu):
        old,new=plane(before,layer),plane(after,layer)
        lost=old.CloneDropTriangulation()
        lost.BooleanSubtract(new)
        diff=old.CloneDropTriangulation()
        diff.BooleanXor(new)
        outside=diff.CloneDropTriangulation()
        outside.BooleanSubtract(rectangle((66.7,2.4),(70.1,4.3)))
        inherited=[t for t in tracks if refs[t.GetLayer()]==layer and uid(t)!=key("rx")]
        failures=[]
        terminal_void={}
        gpio={}
        for t in tracks:
            if refs[t.GetLayer()]!=layer:
                continue
            if uid(t)==key("rx") or uid(t) in [key(tag) for tag in TAGS]:
                void=shape(t)
                void.BooleanSubtract(new)
                if uid(t)==key("rx"):
                    disk=k.SHAPE_POLY_SET()
                    k.SHAPE_CIRCLE(point(CENTER),450000).TransformToPolygon(disk,10,k.ERROR_OUTSIDE)
                    terminal_void["total_um2"]=void.Area()/1e6
                    void.BooleanSubtract(disk)
                    terminal_void["outside_radius_450um_um2"]=void.Area()/1e6
                    assert not void.Area()
                    continue
                gpio[uid(t)]=void.Area()/1e6
            if lost.OutlineCount() and lost.BBox().Intersects(t.GetBoundingBox()):
                under=shape(t)
                under.BooleanIntersection(lost)
                if under.Area():
                    failures.append([uid(t),under.Area()/1e6])
        assert not failures
        if stage=="gpio":
            assert not diff.Area()
        report[after.GetLayerName(layer)]=dict(tracks_checked=len(inherited),additional_track_loss_um2=0,
            full_width_gpio_void_um2=gpio,rx_terminal_void=terminal_void,
            plane_xor_um2=diff.Area()/1e6,xor_outside_historical_window_um2=outside.Area()/1e6,
            plane_lost_um2=lost.Area()/1e6,xor_bounds_mm=bbox(diff))
    return report

def gpio_coverage(b):
    # Count the projected footprint of the complete In2 net once at overlapping joints.
    ground=plane(b,k.In1_Cu)
    whole=k.SHAPE_POLY_SET()
    required=k.SHAPE_POLY_SET()
    for t in sorted(b.GetTracks(),key=uid):
        if isinstance(t,k.PCB_VIA) or t.GetLayer()!=k.In2_Cu or t.GetNetname()!=GPIO:
            continue
        whole.BooleanAdd(shape(t))
        if uid(t) not in OLD+[key(tag) for tag in TAGS]:
            inside=k.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(inside,k.In2_Cu,0,10,k.ERROR_INSIDE)
            required.BooleanAdd(inside)
    for position in POSE:
        disk=k.SHAPE_POLY_SET()
        k.SHAPE_CIRCLE(point(position),100000).TransformToPolygon(disk,10,k.ERROR_INSIDE)
        required.BooleanAdd(disk)
    whole.BooleanSubtract(ground)
    required.BooleanSubtract(ground)
    return dict(total_in2_without_in1_um2=whole.Area()/1e6,
                fixed_copper_plus_compulsory_disks_lower_bound_um2=required.Area()/1e6)

def fixed(path):
    copper=re.compile(r'^\t\((?:segment|via|arc)\b[^\n]*\n.*?^\t\)\n', re.M|re.S)
    fill=re.compile(r'^\t\t\(filled_polygon\b[^\n]*\n.*?^\t\t\)\n', re.M|re.S)
    return fill.sub("",copper.sub("",path.read_text()))

def main():
    raw=read(LAYOUT/"runs/c1612-r1503/drc.json")
    pairs=read(LAYOUT/"layout-c1612-r1503.json")["verified_pairs"]
    native=read(ROOT/"parent/drc.json")
    signatures=Counter(map(sig,raw["violations"]))
    open_nets=opens(raw)
    assert digest(board("parent"))==PARENT and digest(board("base"))==BASE
    assert signatures==Counter(map(sig,native["violations"])) and opens(native)==open_nets
    assert sum(signatures.values())==121 and len(pairs)==921
    assert (sum(open_nets.values()),len(open_nets))==(287,189)
    inv=read(ROOT/"inventory.json")
    assert inv["pcb_sha256"]==PARENT
    for entries in inv["groups"].values():
        counts=Counter(r["net"] for r in entries)
        assert all(open_nets[n]==count for n,count in counts.items())
    # Derive the USB comparator independently from the adopted parent.
    selector=PROJECT/"usb-current-selector"
    control=ROOT/"usb-parent"/NAME
    control.parent.mkdir(exist_ok=True)
    for ext in (".kicad_dru",".kicad_pro"):
        control.with_suffix(ext).write_bytes(board("base").with_suffix(ext).read_bytes())
    write_combined_layout(LAYOUT/"runs/pmic-image-ldo-c468"/NAME,board("parent"),selector/NAME,control)
    base=load(board("base"))
    original=partitions(load(control))
    assert partitions(base)==original and len(original)==900
    names={uid(p):p.GetParentFootprint().GetReference()+"."+p.GetNumber() for p in base.GetPads()}
    old_records=records(board("base").read_text())
    stable=fixed(board("base"))
    new_ids={key(t) for t in TAGS}
    gpio_set=tuple(sorted(uid(terminal(base,p)) for p in GPIO_PADS))
    assert gpio_set in original
    preimages={}
    summary={}
    for stage in ("base","gap","gpio","coupon","undo"):
        path=board(stage)
        b=load(path)
        rb=read(path.parent/"drc.json")
        assert rb["ignored_checks"]==native["ignored_checks"] and rb["included_severities"]==native["included_severities"]
        drc=Counter(map(sig,rb["violations"]))
        parts=partitions(b)
        missing=list((signatures-drc).elements())
        extra=list((drc-signatures).elements())
        lost=original-parts
        gained=parts-original
        expected_open=open_nets+Counter({GPIO:1}) if stage=="gap" else open_nets
        assert opens(rb)==expected_open and not missing
        assert fixed(path)==stable
        current=records(path.read_text())
        assert all(current[u]==old_records[u] for u in current.keys() & old_records.keys())
        removed=old_records.keys()-current.keys()
        added=current.keys()-old_records.keys()
        assert removed==(set(OLD) if stage in ("gap","gpio","coupon") else set())
        assert added==((new_ids if stage in ("gpio","coupon") else set()) |
                       ({key("rx"),key("via")} if stage=="coupon" else set()))
        traces={uid(t):t for t in b.GetTracks()}
        for ident in (removed|added)-{key("rx"),key("via")}:
            t=traces.get(ident) or next(t for t in base.GetTracks() if uid(t)==ident)
            box=t.GetBoundingBox()
            assert box.GetLeft()>=68090000 and box.GetRight()<=68660000
            assert box.GetTop()>=2060000 and box.GetBottom()<=2460000
        assert digest(path.with_suffix(".kicad_dru"))==digest(selector/"phy-joint.kicad_dru")
        assert read(path.with_suffix(".kicad_pro"))==read(board("base").with_suffix(".kicad_pro"))
        if stage=="gap":
            assert lost=={gpio_set} and len(gained)==2
            assert tuple([uid(terminal(b,"U1.K2"))]) in gained
            assert extra==[("track_dangling","warning",(("54574f9d-a1da-4ad9-9c64-27573845feed",68.15,2.4),))]
        else:
            assert not lost and not gained
            assert GPIO_VIA in group(b,terminal(b,"U1.K2"))
            assert extra==([("via_dangling","warning",((key("via"),68.5,2.835),))] if stage=="coupon" else [])
        assert all(uid(terminal(b,p)) in group(b,terminal(b,"C8102.1")) for p in SUPPLY)
        if stage=="coupon":
            conn=group(b,terminal(b,"J3.26"))
            assert key("via") in conn and traces[key("via")].FlashLayer(k.B_Cu)
            assert uid(terminal(b,"U1.Y25")) not in conn
        membership={u:i for i,g in enumerate(parts) for u in g}
        def component(label):
            name="R1104.1" if label=="U14.2" else label
            return membership[uid(terminal(b,name))]
        failures=[(a,z) for a,z in pairs if component(a)!=component(z)]
        check_connectivity(b,[pair for pair in pairs if tuple(pair) not in failures])
        assert stage=="gap" or not failures
        named=lambda gs: sorted(sorted(names[u] for u in g) for g in gs)
        row=dict(sha256=digest(path),partitions=len(parts),lost=named(lost),gained=named(gained),
            opens=sum(opens(rb).values()),nets=len(opens(rb)),drc=sum(drc.values()),extra=extra,missing=missing,
            layout_pairs=len(pairs),failed_pairs=failures,usb_passed=4,removed=sorted(removed),added=sorted(added))
        if stage in ("base","gpio","coupon"):
            row["gpio0_coverage"]=gpio_coverage(b)
        if stage in ("gpio","coupon"):
            row["return"]=areas(base if stage=="gpio" else load(board("gpio")),b,stage)
        if stage!="base":
            preimages[stage]=read(path.parent/"before.json")
        summary[stage]=row
    assert digest(board("undo"))==BASE
    save_json(ROOT/"preimages.json",preimages)
    save_json(ROOT/"verification-gpio.json",dict(adopted_sha256=PARENT,
        adopted_pad_groups=len(partitions(load(board("parent")))),per_net_parent=open_nets,
        fixed_records_sha256=hashlib.sha256(stable.encode()).hexdigest(),
        projected_window_mm=WINDOW,group_counts={g:len(v) for g,v in inv["groups"].items()},stages=summary))

if __name__=="__main__":
    main()
