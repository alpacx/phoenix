"""Reload the native DRC stages and compare pad islands, signatures and copper by UUID."""
from collections import Counter
import math
import sys
import pcbnew as k
from route import BASE, CS, CLK, SDA, TX, MOBILE, VIA, PADS, WINDOW, SDA_SITE, TX_SITE
from delta import board, ROOT, LAYOUT, PROJECT, NAME, PARENT, digest, key, uid, xy, point, terminal, save_json
from audit import bbox, group, load, opens, partitions, plane, shape, sig
from verify_gpio import fixed, read, rectangle
from verify_layout_delta import check_connectivity, records, write_combined_layout

def traces(b):
    return {uid(t):t for t in b.GetTracks()}

def union(items):
    result=k.SHAPE_POLY_SET()
    for t in items:
        result.BooleanAdd(shape(t))
    return result

def returns(source,b,without_terminal):
    # Compare complete track widths. External tails of the two long SPI records are fixed copper too.
    refs={k.F_Cu:k.In1_Cu,k.In2_Cu:k.In1_Cu,k.In1_Cu:k.In4_Cu,k.B_Cu:k.In4_Cu,
          k.In3_Cu:k.In4_Cu,k.In4_Cu:k.In1_Cu}
    result={}
    old_items=traces(source)
    for layer in (k.In1_Cu,k.In4_Cu):
        old,new=plane(source,layer),plane(b,layer)
        reference_without_terminal=plane(without_terminal,layer)
        lost=old.CloneDropTriangulation()
        lost.BooleanSubtract(new)
        diff=old.CloneDropTriangulation()
        diff.BooleanXor(new)
        beyond=diff.CloneDropTriangulation()
        beyond.BooleanSubtract(rectangle(*WINDOW))
        hits=[]
        moved=[]
        count=0
        for ident,t in sorted(traces(b).items()):
            if isinstance(t,k.PCB_VIA) or refs[t.GetLayer()]!=layer:
                continue
            if ident in old_items or ident in {key("tx-j3-"+tag+"0") for tag in ("left-cs","right-cs","left-clk")}:
                count+=1
                if lost.OutlineCount() and lost.BBox().Intersects(t.GetBoundingBox()):
                    void=shape(t)
                    void.BooleanIntersection(lost)
                    if void.Area():
                        hits.append([ident,t.GetNetname(),void.Area()/1e6])
            if ident not in old_items:
                void=shape(t)
                void.BooleanSubtract(new)
                total=void.Area()/1e6
                max_radius=None
                if total and t.GetNetname() in (SDA,TX):
                    center=SDA_SITE if t.GetNetname()==SDA else TX_SITE
                    vertices=[void.Outline(i).CPoint(j) for i in range(void.OutlineCount())
                              for j in range(void.Outline(i).PointCount())]
                    max_radius=max(math.dist(xy(v),center)*1000 for v in vertices)
                    # Bound the terminal component geometrically and show it was fully
                    # covered on the actual reload without this plated transition.
                    assert max_radius<430
                    void.BooleanSubtract(reference_without_terminal)
                moved.append([ident,t.GetNetname(),total,void.Area()/1e6,max_radius])
        result[b.GetLayerName(layer)]=dict(fixed_tracks=count,additional_loss_under_fixed_um2=hits,
            new_segments_uuid_net_void_um2_outside_own_void_um2_max_radius_um=moved,plane_loss_um2=lost.Area()/1e6,
            plane_xor_um2=diff.Area()/1e6,xor_outside_window_um2=beyond.Area()/1e6)
    return result

def verify(stage):
    base=load(board("base"))
    assert digest(board("base"))==BASE and digest(board("parent"))==PARENT
    path=board(stage)
    b=load(path)
    original=read(ROOT/"parent/drc.json")
    old=read(ROOT/"base/drc.json")
    actual=read(path.parent/"drc.json")
    source=read(LAYOUT/"runs/c1612-r1503/drc.json")
    signatures=lambda r:Counter(map(sig,r["violations"]))
    assert signatures(original)==signatures(source) and opens(original)==opens(source)
    assert opens(old)==opens(original) and signatures(old)==signatures(original)+Counter([
        ("via_dangling","warning",((key("via"),68.5,2.835),))])
    assert old["included_severities"]==actual["included_severities"] and old["ignored_checks"]==actual["ignored_checks"]
    selector=PROJECT/"usb-current-selector"
    control=ROOT/"rail-usb"/NAME
    write_combined_layout(LAYOUT/"runs/pmic-image-ldo-c468"/NAME,board("parent"),selector/NAME,control)
    before=partitions(load(control))
    assert before==partitions(base)
    after=partitions(b)
    names={uid(p):p.GetParentFootprint().GetReference()+"."+p.GetNumber() for p in b.GetPads()}
    named=lambda gs:sorted(sorted(names[u] for u in g) for g in gs)
    pairs=read(LAYOUT/"layout-c1612-r1503.json")["verified_pairs"]
    membership={u:g for g in after for u in g}
    def island(p):
        return membership[uid(terminal(b,"R1104.1" if p=="U14.2" else p))]
    failed=[p for p in pairs if island(p[0])!=island(p[1])]
    check_connectivity(b,[p for p in pairs if p not in failed])
    assert len(pairs)==921
    assert fixed(path)==fixed(board("base"))
    for ext in (".kicad_dru",".kicad_pro"):
        assert digest(path.with_suffix(ext))==digest(board("base").with_suffix(ext))
    a,z=records(board("base").read_text()),records(path.read_text())
    added_ids=z.keys()-a.keys()
    touched={u for u in a if a.get(u)!=z.get(u)}
    assert touched<=MOBILE.keys()
    tt=traces(b)
    via_access={}
    for label,tag in (("J3.26","via"),("J3.25","tx-j3-via")):
        ident=key(tag)
        via_access[label]=ident in tt and tt[ident].FlashLayer(k.B_Cu) and ident in group(b,terminal(b,label))
    r=dict(stage=stage,sha256=digest(path),partitions=len(after),partition_lost=named(before-after),
           partition_gained=named(after-before),open_items=sum(opens(actual).values()),open_nets=len(opens(actual)),
           opens_added=opens(actual)-opens(old),opens_removed=opens(old)-opens(actual),
           drc=sum(signatures(actual).values()),added=list((signatures(actual)-signatures(old)).elements()),
           removed=list((signatures(old)-signatures(actual)).elements()),failed_layout_pairs=failed,
           layout_pairs_passed=len(pairs)-len(failed),usb_pairs_passed=4,back_access=via_access,
           changed_or_removed_base_uuids=sorted(touched),added_uuids=sorted(z.keys()-a.keys()))
    if stage in ("pose","coupon"):
        predecessor="base" if stage=="pose" else "pose"
        r["returns"]=returns(load(board(predecessor)),b,load(board("gap" if stage=="pose" else "pose")))
        for layer in r["returns"].values():
            assert all(row[3]==0 for row in layer["new_segments_uuid_net_void_um2_outside_own_void_um2_max_radius_um"])
            if stage=="coupon":
                assert not layer["additional_loss_under_fixed_um2"]
        # Native width and per-layer copper union: long fixed tails may change UUID only.
        window=rectangle(*WINDOW)
        for net in (CS,CLK,SDA,TX):
            for lyr in (k.In3_Cu,k.F_Cu,k.B_Cu):
                polys=[]
                for sample in (base,b):
                    changed=[t for t in sample.GetTracks() if t.GetNetname()==net and not isinstance(t,k.PCB_VIA)
                             and t.GetLayer()==lyr and (uid(t) in touched or uid(t) in added_ids)]
                    assert all(t.GetWidth()==200000 for t in changed)
                    polys.append(union(changed))
                polys[0].BooleanXor(polys[1])
                polys[0].BooleanSubtract(window)
                assert polys[0].Area()==0,(net,lyr,bbox(polys[0]))
        for center in (SDA_SITE,TX_SITE):
            assert all(WINDOW[0][i]<=v-.425 and v+.425<=WINDOW[1][i] for i,v in enumerate(center))
    save_json(path.parent/"checks.json",r)
    assert via_access["J3.26"]
    if stage in ("pose","coupon","undo"):
        assert after==before and not failed and opens(actual)==opens(old)
        expected=signatures(old).copy()
        if stage=="coupon":
            expected.update([("via_dangling","warning",((key("tx-j3-via"),*TX_SITE),))])
            assert via_access["J3.25"]
        assert signatures(actual)==expected
    if stage=="gap":
        assert opens(actual)==opens(old)+Counter({CS:1,CLK:1,SDA:1})
        assert named(before-after)==sorted([sorted(PADS[:3]),sorted(PADS[3:5]),sorted(PADS[5:8])])
    if stage=="undo":
        assert digest(path)==BASE
    return r

if __name__=="__main__":
    verify(sys.argv[1])
