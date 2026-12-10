"""Re-run the prior GPIO0 return limit and the physical RX and +5V_ADDON checks."""
import math
import pcbnew as k
from delta import CENTER, ROOT, board, digest, key, point, save_json, uid, xy, terminal
from audit import group, load, plane, shape
from verify_gpio import gpio_coverage
from pose import GPIO_PADS, GPIO_VIA, SUPPLY

def main():
    report={}
    for stage in ("base","pose","coupon","undo"):
        b=load(board(stage))
        by_id={uid(t):t for t in b.GetTracks()}
        for pins in (GPIO_PADS,SUPPLY):
            ids=group(b,terminal(b,pins[0]))
            assert all(uid(terminal(b,p)) in ids for p in pins)
        assert GPIO_VIA in group(b,terminal(b,"J3.27"))
        via=by_id[GPIO_VIA]
        assert via.GetPosition()==point((68.9,2.05)) and via.GetDrillValue()==200000
        assert all(via.GetWidth(l)==500000 for l in (k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu))
        rx=shape(by_id[key("rx")])
        rx.BooleanSubtract(plane(b,k.In1_Cu))
        area=rx.Area()/1e6
        max_radius=max(math.dist(xy(rx.Outline(i).CPoint(j)),CENTER)*1000 for i in range(rx.OutlineCount())
                       for j in range(rx.Outline(i).PointCount()))
        assert max_radius<=450
        assert key("via") in group(b,terminal(b,"J3.26")) and by_id[key("via")].FlashLayer(k.B_Cu)
        for pin,head in (("U1.Y25","J3.26"),("U1.Y26","J3.25")):
            assert uid(terminal(b,pin)) not in group(b,terminal(b,head))
        coverage=gpio_coverage(b)["total_in2_without_in1_um2"]
        assert coverage<=431152.665
        report[stage]=dict(sha256=digest(board(stage)),gpio0_in2_without_in1_um2=coverage,
            gpio0_pads_connected=GPIO_PADS,addon_5v_pads_connected=SUPPLY,rx_void_um2=area,rx_void_max_radius_um=max_radius)
    assert all(r["rx_void_um2"]==report["base"]["rx_void_um2"] for r in report.values())
    save_json(ROOT/"inherited.json",report)

if __name__=="__main__":
    main()
