"""Reload pad islands, exact DRC multisets, copper UUIDs, plane fills and rule files."""
from collections import Counter
import pcbnew as k
from delta import LAYOUT, PROJECT, ROOT, NAME, PARENT, board, digest, key, save_json, terminal, uid, point
from audit import bbox, group, load, opens, partitions, plane, shape, sig
from verify_gpio import fixed, gpio_coverage, read, rectangle
from verify_layout_delta import check_connectivity, records, write_combined_layout
from route_cs import BASE, CS, SOURCE, SPLIT, TAGS, WINDOW, PADS, PATH

def signatures(raw):
    return Counter(map(sig, raw["violations"]))

def copper(items):
    result = k.SHAPE_POLY_SET()
    for t in items:
        result.BooleanAdd(shape(t))
    return result

def verify():
    assert digest(board("parent")) == PARENT and digest(board("base")) == BASE
    raw_parent = read(ROOT/"parent/drc.json")
    archived = read(LAYOUT/"runs/c1612-r1503/drc.json")
    assert signatures(raw_parent)==signatures(archived) and opens(raw_parent)==opens(archived)
    raw_base = read(ROOT/"base/drc.json")
    before = load(board("base"))
    before_traces = {uid(t):t for t in before.GetTracks()}
    selector = PROJECT/"usb-current-selector"
    control = ROOT/"rail-usb"/NAME
    write_combined_layout(LAYOUT/"runs/pmic-image-ldo-c468"/NAME, board("parent"), selector/NAME, control)
    expected_parts = partitions(load(control))
    assert partitions(before)==expected_parts
    pairs = read(LAYOUT/"layout-c1612-r1503.json")["verified_pairs"]
    assert len(pairs)==921 and len(expected_parts)==900
    expected_warnings = [("via_dangling","warning",((key(tag),68.5,y),))
                         for tag,y in (("via",2.835),("tx-j3-via",.495))]
    assert signatures(raw_base)==signatures(raw_parent)+Counter(expected_warnings)
    assert opens(raw_base)==opens(raw_parent)
    source_records = records(board("base").read_text())
    labels = {uid(p):p.GetParentFootprint().GetReference()+"."+p.GetNumber() for p in before.GetPads()}
    named = lambda parts: sorted(sorted(labels[u] for u in g) for g in parts)
    summary = {}
    for stage in ("base","gap","candidate","undo","shoulders","undo2"):
        b = load(board(stage))
        raw = read(ROOT/stage/"drc.json")
        assert all(raw[x]==raw_base[x]==raw_parent[x] for x in ("included_severities","ignored_checks"))
        s = signatures(raw)
        extra = sorted((s-signatures(raw_base)).elements())
        missing = sorted((signatures(raw_base)-s).elements())
        parts = partitions(b)
        lost, gained = named(expected_parts-parts), named(parts-expected_parts)
        membership = {labels[u]:g for g in parts for u in g}
        def island(label):
            return membership["R1104.1" if label=="U14.2" else label]
        failed = [p for p in pairs if island(p[0])!=island(p[1])]
        check_connectivity(b,[p for p in pairs if p not in failed])
        if stage=="gap":
            assert lost==[sorted(PADS[:3])] and gained==sorted([[PADS[0]],sorted(PADS[1:3])])
            assert opens(raw)==opens(raw_base)+Counter({CS:1})
            assert not missing and [v[0] for v in extra]==["track_dangling"]*2
        else:
            assert not (lost or gained or failed or extra or missing)
            assert opens(raw)==opens(raw_base)
        # Compare every original record, including non-signal items, and project settings.
        assert fixed(board(stage))==fixed(board("base"))
        for ext in (".kicad_pro",".kicad_dru"):
            assert digest(board(stage).with_suffix(ext))==digest(board("base").with_suffix(ext))
        current = records(board(stage).read_text())
        delta = {"gap":[TAGS[-1]],"candidate":TAGS,"shoulders":[TAGS[1],TAGS[3],*SPLIT]}.get(stage,[])
        added = {key(tag) for tag in delta}
        assert current.keys()-source_records.keys()==added
        assert source_records.keys()-current.keys()==({SOURCE} if delta else set())
        assert all(current[u]==source_records[u] for u in current.keys() & source_records.keys())
        tracks = {uid(t):t for t in b.GetTracks()}
        for pin,tag in (("J3.26","via"),("J3.25","tx-j3-via")):
            via = tracks[key(tag)]
            assert via.FlashLayer(k.B_Cu) and uid(via) in group(b,terminal(b,pin))
        assert island("J3.31")==island("U1.AE16")
        assert island("J3.25")!=island("U1.Y26") and island("J3.26")!=island("U1.Y25")
        planes = {}
        for layer in (k.In1_Cu,k.In4_Cu):
            diff = plane(before,layer)
            diff.BooleanXor(plane(b,layer))
            planes[b.GetLayerName(layer)] = diff.Area()/1e6
            assert not diff.Area()
        geometries = [tracks[u] for u in sorted(added)]
        for t in geometries:
            assert (t.GetNetname(), t.GetWidth(), t.GetLayer())==(CS,200000,k.In3_Cu)
        uncovered = copper(geometries)
        uncovered.BooleanSubtract(plane(b,k.In4_Cu))
        assert not uncovered.Area()
        outside = copper(geometries)
        if delta:
            outside.BooleanXor(shape(before_traces[SOURCE]))
        # Exact round sweep (= center segment plus radius disk). The straight tail
        # is common to both geometries, including at the intermediate cut.
        # KiCad's ERROR_OUTSIDE tessellation can extend up to 100 nm past a true cap.
        bounds = bbox(outside)
        outside.BooleanSubtract(rectangle(*WINDOW))
        if delta:
            common_tail = tracks[key(TAGS[-1])]
            assert [common_tail.GetStart(),common_tail.GetEnd()]==[point(PATH[-2]),point(PATH[-1])]
            varying_points = [point(PATH[0]),point(PATH[-2])]
            for t in geometries:
                if uid(t)!=key(TAGS[-1]):
                    varying_points.extend((t.GetStart(),t.GetEnd()))
            for v in varying_points:
                assert 61900000<=v.x-100000 and v.x+100000<=67350000
                assert 350000<=v.y-100000 and v.y+100000<=910000
        coverage = gpio_coverage(b)["total_in2_without_in1_um2"]
        assert abs(coverage-428587.865637)<.00001
        summary[stage]=dict(sha256=digest(board(stage)),groups=len(parts),lost=lost,gained=gained,
            opens=sum(opens(raw).values()),open_nets=len(opens(raw)),drc=s.total() if hasattr(s,"total") else sum(s.values()),
            drc_added=extra,drc_missing=missing,failed_pairs=failed,passed_pairs=len(pairs)-len(failed),
            usb_pairs=4,back_access=["J3.25","J3.26"],plane_xor_um2=planes,new_cs0_without_in4_um2=0,
            tessellated_xor_bounds_mm=bounds,tessellated_excess_um2=outside.Area()/1e6,cs0_xor_outside_window_um2=0,gpio0_in2_without_in1_um2=coverage,
            removed=sorted(source_records.keys()-current.keys()),added=sorted(added))
    for stage in ("undo","undo2"):
        assert digest(board(stage))==BASE
    save_json(ROOT/"checks.json", dict(adopted_parent=PARENT,base_minus_parent_drc=expected_warnings,stages=summary))

if __name__=="__main__":
    verify()
