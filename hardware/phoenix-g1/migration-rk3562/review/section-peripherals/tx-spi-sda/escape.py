"""Upper bounds for a continuation, including optimistic removal of every routed obstacle."""
import math
import pcbnew as k
from delta import ROOT, board, digest, key, point, save_json, terminal, uid, xy
from audit import bbox, load
from verify_gpio import rectangle
from route import CS_ID,CLK_ID,VIA,TX_SITE,WINDOW

def expanded(item,layer,margin):
    p=k.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(p,layer,margin,100,k.ERROR_INSIDE)
    return p

def screen(b,label,lo,hi):
    layers=(k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu)
    term=terminal(b,label)
    # First retain immutable pads only. Relax by one micron and allow any
    # F.Cu walk (no length bound), ignoring holes, keepouts and all planes.
    x,y=lo
    r,s=hi
    region=rectangle(lo,hi)
    centers=rectangle((x+.425,y+.425),(r-.425,s-.425))
    centers.BooleanSubtract(expanded(term,k.F_Cu,299000))
    box=region.BBox()
    box.Inflate(650000)
    objects=[t for t in [*b.GetPads(),*b.GetTracks()] if t.GetNetCode()!=term.GetNetCode() and box.Intersects(t.GetBoundingBox())]
    row=dict(uuid=uid(term),pad_center_mm=xy(term.GetPosition()),window_mm=[lo,hi],net=term.GetNetname())
    family={"I2C0_SDA","I2C0_SCL"} if label.startswith("U10.") else {"EXP_UART_RX","EXP_UART_TX"}
    def category(t):
        if isinstance(t,k.PAD):
            return "pads_only"
        if t.GetNetname() in family:
            return "fixed_board"
        if isinstance(t,k.PCB_VIA):
            return "foreign_vias_and_pads"
        return "all_except_bus_copper"
    for stage in ("pads_only","foreign_vias_and_pads","all_except_bus_copper","fixed_board"):
        obstacles=[]
        for t in sorted(objects,key=uid):
            if category(t)!=stage:
                continue
            ref=t.GetParentFootprint().GetReference() if isinstance(t,k.PAD) else ""
            gap=170000 if ref=="J3" else 76200 if ref=="U1" or t.GetNetname().startswith("LPDDR4_") else 200000
            area_before=centers.Area()
            for layer in layers:
                if t.IsOnLayer(layer):
                    centers.BooleanSubtract(expanded(t,layer,gap+224000))
            if centers.Area()<area_before and not isinstance(t,k.PAD):
                obstacles.append([uid(t),t.GetNetname(),xy(t.GetStart()),xy(t.GetEnd())])
            if t.IsOnLayer(k.F_Cu):
                region.BooleanSubtract(expanded(t,k.F_Cu,gap+99000))
        land=expanded(term,k.F_Cu,0)
        reach=k.SHAPE_POLY_SET()
        for i in range(region.OutlineCount()):
            connected=region.UnitSet(i)
            overlap=connected.CloneDropTriangulation()
            overlap.BooleanIntersection(land)
            if overlap.Area():
                reach.BooleanAdd(connected)
        viable=centers.CloneDropTriangulation()
        viable.BooleanIntersection(reach)
        row[stage]=dict(free_center_um2=centers.Area()/1e6,reachable_center_um2=viable.Area()/1e6,
                        center_blockers_in_uuid_order=obstacles,
                        front_reach_bbox_mm=bbox(reach),terminal_via_inside=viable.Contains(point(TX_SITE)))
    return row

def main():
    b=load(board("coupon"))
    rows={name:screen(b,name,*window) for name,window in {
        "U1.Y25":((47.8,22.2),(51,23.6)),"U1.Y26":((47.8,22.2),(51,23.6)),
        "U10.B1":((59.15,22.15),(66.8,23.5)),"U10.A3":((59.15,22.15),(66.8,23.5)),
        "J3.25":WINDOW}.items()}
    assert rows["J3.25"]["fixed_board"]["terminal_via_inside"]
    assert all(not r["fixed_board"]["reachable_center_um2"] for n,r in rows.items() if n!="J3.25")
    # Keep the original SDA through-hole: both In3 centerlines must cross the
    # cut from the lower wall through TX, SDA and on to the upper wall.
    original=load(board("base"))
    traces={uid(t):t for t in original.GetTracks()}
    sda=xy(traces[VIA].GetStart())
    tx=xy(next(t for t in b.GetTracks() if uid(t)==key("tx-j3-via")).GetStart())
    clearance=.20
    trace_radius=.10
    exclusion=.225+clearance+trace_radius
    bottom,top=WINDOW[0][1]+trace_radius,WINDOW[1][1]-trace_radius
    assert tx[1]-exclusion<bottom and sda[1]+exclusion>top
    assert all(xy(traces[t].GetStart())[0]<min(tx[0],sda[0]) and
               xy(traces[t].GetEnd())[0]>max(tx[0],sda[0]) for t in (CS_ID,CLK_ID))
    free=math.dist(tx,sda)-2*exclusion
    assert free<2*trace_radius+clearance
    save_json(ROOT/"escape.json",dict(coupon_sha256=digest(board("coupon")),screens=rows,
        spi_only_with_sda_fixed=dict(tx_sda_centers_mm=[tx,sda],spi_uuids=[CS_ID,CLK_ID],sda_uuid=VIA,
        centerline_window_y_mm=[bottom,top],exclusion_radius_mm=exclusion,
        free_cross_section_um=free*1000,required_center_spacing_um=400)))
if __name__=="__main__":
    main()
