"""Native DRC, complete pad partitions, return coverage and inverse replay."""
from collections import Counter
import json
import pcbnew as k
from audit import group, load, opens, partitions, plane, shape, sig
from delta import LAYOUT, NAME, PARENT, PROJECT, ROOT, board, digest, key, save_json, terminal, uid
from pose import GPIO_PADS, GPIO_VIA, SUPPLY
from resize import COUPON
from verify_gpio import areas, fixed, gpio_coverage, rectangle
from verify_layout_delta import check_connectivity, records, write_combined_layout

def read(path):
    return json.loads(path.read_text())

def main():
    parent = load(board("parent"))
    base = load(board("coupon"))
    selector = PROJECT/"usb-current-selector"
    control = ROOT/"rail-usb"/NAME
    write_combined_layout(LAYOUT/"runs/pmic-image-ldo-c468"/NAME, board("parent"), selector/NAME, control)
    expected_parts = partitions(load(control))
    pairs = read(LAYOUT/"layout-c1612-r1503.json")["verified_pairs"]
    ref = read(LAYOUT/"runs/c1612-r1503/drc.json")
    original = Counter(map(sig,ref["violations"]))
    expected_open = opens(ref)
    assert len(pairs)==921 and len(expected_parts)==900
    assert digest(board("parent"))==PARENT and digest(board("coupon"))==COUPON
    assert digest(board("undo"))==COUPON
    base_records = records(board("coupon").read_text())
    known_rx = ("via_dangling","warning",((key("via"),68.5,2.835),))
    report = {}
    for stage in ("parent","coupon","reduced","undo"):
        path = board(stage)
        b = load(path)
        rb = read(path.parent/"drc.json")
        assert rb["ignored_checks"]==ref["ignored_checks"] and rb["included_severities"]==ref["included_severities"]
        drc = Counter(map(sig,rb["violations"]))
        parts = partitions(b)
        assert opens(rb)==expected_open
        assert drc == (original if stage=="parent" else original + Counter([known_rx]))
        row = dict(sha256=digest(path),partitions=len(parts),opens=sum(expected_open.values()),
                   open_nets=len(expected_open),drc=sum(drc.values()),
                   added_drc_vs_parent=list((drc-original).elements()),lost_drc_vs_parent=[])
        if stage != "parent":
            assert parts==expected_parts
            assert fixed(path)==fixed(board("coupon"))
            items=records(path.read_text())
            assert items.keys()==base_records.keys()
            changed = sorted(u for u in items if items[u]!=base_records[u])
            assert changed == ([GPIO_VIA] if stage=="reduced" else [])
            for ext in (".kicad_dru",".kicad_pro"):
                assert digest(path.with_suffix(ext))==digest(board("coupon").with_suffix(ext))
            check_connectivity(b,pairs)
            for pins in (GPIO_PADS,SUPPLY):
                connected = group(b,terminal(b,pins[0]))
                assert all(uid(terminal(b,p)) in connected for p in pins)
            assert GPIO_VIA in group(b,terminal(b,"J3.27"))
            launch=next(t for t in b.GetTracks() if uid(t)==key("via"))
            assert launch.FlashLayer(k.B_Cu) and uid(launch) in group(b,terminal(b,"J3.26"))
            assert uid(terminal(b,"U1.Y25")) not in group(b,terminal(b,"J3.26"))
            row.update(changed_vs_coupon=changed,layout_pairs=921,usb_pairs=4,partitions_lost=[],
                       partitions_gained=[],gpio0=GPIO_PADS,addon_5v=SUPPLY,rx_back_access=uid(launch))
        row["gpio0_in2_without_in1_um2"] = gpio_coverage(b)["total_in2_without_in1_um2"]
        report[stage] = row
    reduced=load(board("reduced"))
    coverage=report["reduced"]["gpio0_in2_without_in1_um2"]
    assert coverage <= 446016.513 and coverage < report["parent"]["gpio0_in2_without_in1_um2"]
    delta=areas(base,reduced,"reduced")
    rx_track=next(t for t in reduced.GetTracks() if uid(t)==key("rx"))
    lost=plane(base,k.In1_Cu)
    lost.BooleanSubtract(plane(reduced,k.In1_Cu))
    lost.BooleanIntersection(shape(rx_track))
    assert not lost.Area()
    delta["In1.Cu"]["rx_additional_track_loss_um2"]=lost.Area()/1e6
    for layer in (k.In1_Cu,k.In4_Cu):
        xor=plane(base,layer)
        xor.BooleanXor(plane(reduced,layer))
        xor.BooleanSubtract(rectangle((68.60,1.75),(69.20,2.35)))
        delta[reduced.GetLayerName(layer)]["refill_xor_outside_explicit_via_window_um2"]=xor.Area()/1e6
    assert sum(original.values())==121 and len(expected_open)==189 and sum(expected_open.values())==287
    save_json(ROOT/"verification.json",dict(stages=report,returns=delta,per_net_parent=expected_open,
              gpio0_recovery_um2=report["coupon"]["gpio0_in2_without_in1_um2"]-coverage))
    save_json(ROOT/"preimages-pth.json",{s:read(ROOT/s/"before.json") for s in ("reduced","undo")})

if __name__=="__main__":
    main()
