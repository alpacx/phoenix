"""Reload each native board, including a separate USB control and the inverse delta."""
from collections import Counter
import json
import re
import pcbnew as k
from delta import (KEY, ROOT, RX, LAYOUT, PROJECT, PATH, NAME, CENTER, key, uid,
                   terminal, save_json, digest, board, PARENT, point, xy)
from verify_layout_delta import check_connectivity, records, write_combined_layout

def sig(item):
    return (item["type"],item["severity"],tuple(sorted((i["uuid"],i["pos"]["x"],i["pos"]["y"])
            for i in item["items"])))
def opens(report):
    return Counter(re.search(r"\[([^\]]+)\]",r["items"][0]["description"])[1]
                   for r in report["unconnected_items"])
def load(path):
    b=k.LoadBoard(str(path))
    b.BuildConnectivity()
    return b
def group(b,p):
    return {uid(i) for i in b.GetConnectivity().GetConnectedItems(p)} | {uid(p)}
def partitions(b):
    pending={uid(p):p for p in b.GetPads()}
    parts=set()
    while pending:
        p=next(iter(pending.values()))
        g=tuple(sorted(group(b,p) & pending.keys()))
        parts.add(g)
        for u in g:
            del pending[u]
    return parts
def plane(b,l):
    poly=k.SHAPE_POLY_SET()
    for z in b.Zones():
        if z.GetNetname()=="GND" and z.IsOnLayer(l):
            poly.BooleanAdd(z.GetFilledPolysList(l))
    return poly
def shape(t):
    poly=k.SHAPE_POLY_SET()
    t.TransformShapeToPolygon(poly,t.GetLayer(),0,100,k.ERROR_OUTSIDE)
    return poly
def bbox(p):
    box=p.BBox()
    return [[box.GetLeft()/1e6,box.GetTop()/1e6],[box.GetRight()/1e6,box.GetBottom()/1e6]] if p.OutlineCount() else []
def reference(a,b,center=CENTER):
    refs={k.F_Cu:k.In1_Cu,k.In2_Cu:k.In1_Cu,k.In3_Cu:k.In4_Cu,k.B_Cu:k.In4_Cu}
    result={}
    radius=425000 # 225 um land radius plus 200 um nominal plane clearance
    disk=k.SHAPE_POLY_SET()
    k.SHAPE_CIRCLE(point(center),radius).TransformToPolygon(disk,10,k.ERROR_INSIDE)
    large_disk=k.SHAPE_POLY_SET()
    k.SHAPE_CIRCLE(point(center),450000).TransformToPolygon(large_disk,10,k.ERROR_OUTSIDE)
    for l in (k.In1_Cu,k.In4_Cu):
        old,new=plane(a,l),plane(b,l)
        lost=old.CloneDropTriangulation()
        lost.BooleanSubtract(new)
        change=old.CloneDropTriangulation()
        change.BooleanXor(new)
        rows=[]
        for t in b.GetTracks():
            if isinstance(t,k.PCB_VIA) or refs.get(t.GetLayer())!=l:
                continue
            added=uid(t) in [key("rx")]+[key("rail-"+str(i)) for i in range(7)]
            if not added and (not lost.OutlineCount() or not lost.BBox().Intersects(t.GetBoundingBox())):
                continue
            poly=shape(t)
            if added:
                poly.BooleanSubtract(new)
            else:
                poly.BooleanIntersection(lost)
            if not poly.Area():
                continue
            total=poly.Area()/1e6
            outer=poly.CloneDropTriangulation()
            outer.BooleanSubtract(large_disk)
            poly.BooleanSubtract(disk)
            rows.append(dict(uuid=uid(t),net=t.GetNetname(),layer=t.GetLayerName(),
                             new=added,outside_450um_um2=round(outer.Area()/1e6,3),unreferenced_um2=round(total,3),
                             outside_nominal_antipad_um2=round(poly.Area()/1e6,3)))
        outside=change.CloneDropTriangulation()
        window=k.SHAPE_POLY_SET()
        window.NewOutline()
        for v in [(66.7,2.4),(70.1,2.4),(70.1,4.3),(66.7,4.3)]:
            window.Append(point(v))
        outside.BooleanSubtract(window)
        result[b.GetLayerName(l)]=dict(xor_outside_window_um2=round(outside.Area()/1e6,3),old_contours=old.OutlineCount(),new_contours=new.OutlineCount(),
                xor_bounds_mm=bbox(change),xor_um2=round(change.Area()/1e6,3),
                loss_um2=round(lost.Area()/1e6,3),tracks=sorted(rows,key=lambda x:x["uuid"]))
    return result

def main():
    manifest=json.loads((LAYOUT/"layout-c1612-r1503.json").read_text())
    baseline=json.loads((LAYOUT/"runs/c1612-r1503/drc.json").read_text())
    base_sig=Counter(map(sig,baseline["violations"]))
    parent=load(board("parent"))
    pg=partitions(parent)
    orig=records(board("parent").read_text())
    selector=PROJECT/"usb-current-selector"
    usbbase=ROOT/"usb-control"/NAME
    usbbase.parent.mkdir(exist_ok=True)
    for ext in ("kicad_pro","kicad_dru"):
        usbbase.with_suffix("."+ext).write_bytes(board("usb").with_suffix("."+ext).read_bytes())
    write_combined_layout(LAYOUT/"runs/pmic-image-ldo-c468"/NAME,board("parent"),selector/NAME,usbbase)
    uc=load(usbbase)
    check_connectivity(uc,manifest["verified_pairs"])
    save_json(ROOT/"open-nets.json",opens(baseline))
    layout_pairs=manifest["verified_pairs"]
    labels={uid(p):p.GetParentFootprint().GetReference()+"."+p.GetNumber() for p in parent.GetPads()}
    summary={}
    for stage in ("parent","cut","rail","rx","usb","rail-usb","rollback"):
        with_usb=stage in ("rail-usb","usb")
        b=load(board(stage))
        raw=json.loads((ROOT/stage/"drc.json").read_text())
        signatures=Counter(map(sig,raw["violations"]))
        extra=list((signatures-base_sig).elements())
        missing=list((base_sig-signatures).elements())
        parts=partitions(b)
        prior=partitions(uc) if with_usb else pg
        names=lambda gs: sorted(sorted(labels.get(u,u) for u in g) for g in gs)
        curr=records(board(stage).read_text())
        base=records(usbbase.read_text()) if with_usb else orig
        rm,ad=sorted(base.keys()-curr.keys()),sorted(curr.keys()-base.keys())
        changed=sorted(u for u in base.keys() & curr.keys() if curr[u]!=base[u])
        assert not changed
        ids=([key("rail-"+str(i)) for i in range(7)] if stage in ("rail","rx","usb","rail-usb") else [])
        if stage in ("rx","usb"):
            ids += [key("rx"),key("via")]
        assert ad==sorted(ids) and rm==([KEY] if stage in ("cut","rail","rx","usb","rail-usb") else [])
        if stage!="cut":
            assert parts==prior and opens(raw)==opens(baseline) and not missing
        if stage=="cut":
            jp=tuple(sorted(uid(terminal(b,"J3."+str(i))) for i in range(1,9)))
            supply=tuple(sorted(uid(terminal(b,i)) for i in ("C8102.1","U8101.5")))
            assert parts-prior=={jp,supply} and prior-parts=={tuple(sorted(jp+supply))}
            assert opens(raw)==opens(baseline)+Counter({"+5V_ADDON":1})
            assert not missing and len(extra)==2 and all(r[0]=="track_dangling" for r in extra)
        if stage in ("rx","usb"):
            assert extra==[("via_dangling","warning",((key("via"),68.5,2.835),))]
            via=next(t for t in b.GetTracks() if uid(t)==key("via"))
            assert via.FlashLayer(k.B_Cu) and via.IsOnLayer(k.B_Cu)
            assert uid(via) in group(b,terminal(b,"J3.26"))
            assert uid(terminal(b,"U1.Y25")) not in group(b,terminal(b,"J3.26"))
        elif stage!="cut":
            assert not extra
        if with_usb:
            check_connectivity(b,layout_pairs)
        pairs_lost=[]
        if not with_usb:
            membership={u:i for i,g in enumerate(parts) for u in g}
            for first,second in layout_pairs:
                if membership[uid(terminal(b,second))]!=membership[uid(terminal(b,first))]:
                    pairs_lost.append([first,second])
            assert stage=="cut" or not pairs_lost
        summary[stage]=dict(sha256=digest(board(stage)),groups=len(parts),lost_partitions=names(prior-parts),
            new_partitions=names(parts-prior),drc_total=sum(signatures.values()),extra=extra,missing=missing,
            open_joins=sum(opens(raw).values()),open_nets=len(opens(raw)),layout_pairs_checked=len(layout_pairs),
            failed_layout_pairs=pairs_lost,usb_pairs_checked=4 if with_usb else 0,
            removed=rm,added=ad)
        if stage in ("rail","rx","usb","rail-usb"):
            summary[stage]["reference"]=reference(uc if with_usb else parent,b)
    assert all(not v["tracks"] and not v["xor_um2"] for stage in ("rail","rail-usb")
               for v in summary[stage]["reference"].values())
    assert digest(board("rollback"))==PARENT
    save_json(ROOT/"verification.json",summary)

if __name__=="__main__":
    main()
