"""Recompute the nominal U1 via/stencil process screen from CAM evidence."""
import argparse
from collections import Counter
import json
import math
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cam_summary",type=Path)
    parser.add_argument("native_inventory",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    summary = json.loads(args.cam_summary.read_text())
    native = json.loads(args.native_inventory.read_text())
    assert summary["pcb_sha256"] == native["sha256"]
    u1 = summary["packages"]["U1"]
    aperture = u1["land_cu_mask_paste_mm"]["mask"]
    vias = {row["uuid"]:row for row in native["vias"]}
    overlaps = u1["courtyard_drill_aperture_overlaps"]
    assert len(overlaps) == 36
    rows = []
    for case in overlaps:
        pad, = case["intersecting_mask_flashes"]
        uuid = case["drill_owner"]["uuid"]
        via = vias[uuid]
        distance = math.dist(case["xy_mm"],pad["xy_mm"])
        contact_limit = (case["drill_diameter_mm"]+aperture)/2
        assert distance < contact_limit and pad["net"]==via["net"] and case["face"]=="F"
        rows.append({
            "land":f'U1.{pad["pad"]}',"land_xy_mm":pad["xy_mm"],"net":via["net"],
            "via_uuid":uuid,"via_native_xy_mm":via["xy_mm"],"via_excellon_xy_mm":case["xy_mm"],
            "via_cu_diameters_mm":via["flashed_sizes_mm"],"drill_mm":case["drill_diameter_mm"],
            "center_distance_mm":round(distance,6),
            "delta_to_tangent_mm":round(contact_limit-distance,6),
            "delta_for_hypothetical_margin_020_mm":round(contact_limit+.020-distance,6),
            "delta_for_hypothetical_margin_075_mm":round(contact_limit+.075-distance,6),
            "overlap_mm2":case["paste_overlap_mm2"],
        })
    def bounds(name):
        values = [row[name] for row in rows]
        return [min(values),max(values)]
    data = {
        "pcb_sha256":summary["pcb_sha256"],"geometry_rows":rows,
        "center_distance_histogram_mm":dict(Counter(str(row["center_distance_mm"]) for row in rows)),
        "delta_to_tangent_range_mm":bounds("delta_to_tangent_mm"),
        "delta_with_hypothetical_margin_020_range_mm":bounds("delta_for_hypothetical_margin_020_mm"),
        "delta_with_hypothetical_margin_075_range_mm":bounds("delta_for_hypothetical_margin_075_mm"),
        "stencil_foil_max_for_area_ratio_066_mm":round(aperture/(4*.66),6),
        "stencil_foil_max_if_diameter_is_003_less_mm":round((aperture-.003)/(4*.66),6),
        "stencil_foil_max_if_each_edge_is_003_less_mm":round((aperture-.006)/(4*.66),6),
        "stencil_aperture_for_100um_foil_mm":round(4*.100*.66,6),
        "min_mask_to_foreign_copper_mm":u1["minima"]["mask_to_foreign_copper"]["distance_mm"],
        "nominal_090mm_mask_clearance_deficit_mm":round(
            .090-u1["minima"]["mask_to_foreign_copper"]["distance_mm"],6),
    }
    args.output.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
