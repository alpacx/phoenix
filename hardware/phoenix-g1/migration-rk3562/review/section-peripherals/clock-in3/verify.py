"""Reload A, interrupted clock, B and inverse. Compare pad islands and plot inputs."""
from collections import Counter
import pcbnew as k
from clock import BASE, NET, PATH, SOURCE, TAGS
from delta import LAYOUT, NAME, PARENT, PROJECT, ROOT, board, digest, key, point, save_json, terminal, uid
from audit import group, load, opens, partitions, plane, shape
from verify_gpio import fixed, gpio_coverage, read
from verify_cs import signatures
from verify_layout_delta import check_connectivity, records, write_combined_layout
from escape import screen, WINDOW

def verify():
    before = load(board("base"))
    assert digest(board("base"))==BASE and digest(board("parent"))==PARENT
    a = read(ROOT/"base/drc.json")
    parent = read(ROOT/"parent/drc.json")
    archived = read(LAYOUT/"runs/c1612-r1503/drc.json")
    assert signatures(parent)==signatures(archived) and opens(parent)==opens(archived)==opens(a)
    uart_warnings = Counter(("via_dangling","warning",((key(tag),68.5,y),))
                            for tag,y in (("via",2.835),("tx-j3-via",.495)))
    assert signatures(a)==signatures(parent)+uart_warnings
    selector = PROJECT/"usb-current-selector"
    control = ROOT/"rail-usb"/NAME
    write_combined_layout(LAYOUT/"runs/pmic-image-ldo-c468"/NAME, board("parent"),selector/NAME,control)
    expected = partitions(load(control))
    pairs = read(LAYOUT/"layout-c1612-r1503.json")["verified_pairs"]
    assert len(pairs)==921 and len(expected)==900 and sum(signatures(a).values())==123
    original = records(board("base").read_text())
    labels = {uid(p):p.GetParentFootprint().GetReference()+"."+p.GetNumber() for p in before.GetPads()}
    def named(groups):
        return sorted(sorted(labels[u] for u in g) for g in groups)
    summary = {}
    for stage in ("base","gap","candidate","undo"):
        path = board(stage)
        b = load(path)
        raw = read(path.parent/"drc.json")
        for field in ("included_severities","ignored_checks","schematic_parity"):
            assert raw[field]==a[field]==parent[field]
        extra = sorted((signatures(raw)-signatures(a)).elements())
        assert not signatures(a)-signatures(raw)
        parts = partitions(b)
        split,joined = named(expected-parts),named(parts-expected)
        islands = {labels[u]:g for g in parts for u in g}
        def island(label):
            return islands["R1104.1" if label=="U14.2" else label]
        failed = [p for p in pairs if island(p[0])!=island(p[1])]
        check_connectivity(b,[p for p in pairs if p not in failed])
        if stage=="gap":
            assert split==[["J3.31","U1.AE16"]] and joined==[["J3.31"],["U1.AE16"]]
            assert opens(raw)==opens(a)+Counter({NET:1})
            assert [v[0] for v in extra]==["track_dangling"]*2
        else:
            assert not (split or joined or failed or extra) and opens(raw)==opens(a)
        assert island("J3.34")==island("U1.AG17")==island("R2103.1")
        traces = {uid(t):t for t in b.GetTracks()}
        for pin,tag,far in (("J3.25","tx-j3-via","U1.Y26"),("J3.26","via","U1.Y25")):
            via = traces[key(tag)]
            assert via.FlashLayer(k.B_Cu) and uid(via) in group(b,terminal(b,pin))
            assert island(pin)!=island(far)
        current = records(path.read_text())
        legs = {"gap":[0,4], "candidate":list(range(5))}.get(stage,[])
        added = {key(TAGS[i]) for i in legs}
        assert current.keys()-original.keys()==added
        assert original.keys()-current.keys()==({SOURCE} if legs else set())
        assert all(current[u]==original[u] for u in current.keys() & original.keys())
        assert fixed(path)==fixed(board("base"))
        for ext in (".kicad_pro",".kicad_dru"):
            assert digest(path.with_suffix(ext))==digest(board("base").with_suffix(ext))
        assert digest(path.parent/"fp-lib-table")==digest(board("base").parent/"fp-lib-table")
        planes = {}
        for layer in (k.In1_Cu,k.In4_Cu):
            diff = plane(before,layer)
            diff.BooleanXor(plane(b,layer))
            planes[b.GetLayerName(layer)] = diff.Area()/1e6
            assert not diff.Area()
        for i in legs:
            t = traces[key(TAGS[i])]
            assert (t.GetNetname(), t.GetWidth(), t.GetLayer())==(NET,200000,k.In3_Cu)
            assert [t.GetStart(),t.GetEnd()]==[point(PATH[i]),point(PATH[i+1])]
        active = [traces[u] for u in added] if legs else [traces[SOURCE]]
        for t in active:
            poly = shape(t)
            poly.BooleanSubtract(plane(b,k.In4_Cu))
            assert not poly.Area()
        # The exterior strokes (0,4) plus the old middle stroke are exactly A.
        # Their common area cancels. Only the two middle shapes need containment.
        if legs:
            for x,y in PATH[1:-1]:
                assert 66870000<=round(x*1e6)-100000<=round(x*1e6)+100000<=67390000
                assert 1090000<=round(y*1e6)-100000<=round(y*1e6)+100000<=1340000
        assert abs(gpio_coverage(b)["total_in2_without_in1_um2"]-428587.865637)<.00001
        summary[stage]=dict(sha256=digest(path),partitions=len(parts),split=split,resulting_groups=joined,
            open_joins=sum(opens(raw).values()),open_nets=len(opens(raw)),drc=sum(signatures(raw).values()),
            added_signatures=extra,absent_signatures=[],failed_pairs=failed,passed_pairs=len(pairs)-len(failed),
            usb_passed=4,plane_xor_um2=planes,clock_without_in4_um2=0,clock_xor_outside_window_um2=0,
            uart_back_access=["J3.25","J3.26"],added=sorted(added),removed=sorted(original.keys()-current.keys()))
        if stage in ("base","candidate"):
            folder = path.parent/"minimal"
            folder.mkdir(exist_ok=True)
            writer = k.EXCELLON_WRITER(b)
            writer.SetFormat(True)
            writer.SetOptions(False,True,k.VECTOR2I(0,0),True)
            writer.SetRouteModeForOvalHoles(True)
            assert writer.CreateDrillandMapFilesSet(str(folder),True,False)
            summary[stage]["minimal_drill_sha256"] = digest(folder/"phy-joint.drl")
            assert (folder/"phy-joint.drl").read_bytes()==(ROOT/"base/minimal/phy-joint.drl").read_bytes()
    assert digest(board("undo"))==BASE
    b = load(board("candidate"))
    windows = {"J3.25":WINDOW, "U1.Y25":((47.8,22.2),(51,23.6)), "U1.Y26":((47.8,22.2),(51,23.6)),
               "U10.B1":((59.15,22.15),(66.8,23.5)), "U10.A3":((59.15,22.15),(66.8,23.5))}
    access = {n:screen(b,n,*w)["fixed_board"] for n,w in windows.items()}
    assert access["J3.25"]["terminal_via_inside"]
    assert all(r["reachable_center_um2"]==0 for n,r in access.items() if n!="J3.25")
    save_json(ROOT/"checks.json",dict(adopted_parent=PARENT,source_drc_minus_adopted=sorted(uart_warnings),
        stages=summary,terminal_access=access,restored_net=NET))

if __name__=="__main__":
    verify()
