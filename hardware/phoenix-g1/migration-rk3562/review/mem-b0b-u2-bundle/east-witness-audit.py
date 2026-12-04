"""Measure full-width return and exact nominal coupling on the native refill."""
import json
import math
from pathlib import Path
import sys

import pcbnew as p

from bundle import GUARD, N, P, REFERENCE, uid, xy
from replay import segment_width
from sections import polysets, ref_at

SAMPLE = .0125
PAIR = N,P


def sample_segment(a,b,width):
    length = math.dist(a,b)
    count = math.ceil(length/SAMPLE)
    normal = [(a[1]-b[1])/length,(b[0]-a[0])/length]
    for i in range(count):
        t = (i+.5)/count
        center = [u+(v-u)*t for u,v in zip(a,b)]
        edge = [[v+offset*k for v,k in zip(center,normal)]
                for offset in (-width/2,-width/4,0,width/4,width/2)]
        yield center,edge,length/count


def return_audit(board, raw, net):
    route = raw["routes"][net]
    via_xy, = [a[1:] for a,b in zip(route,route[1:]) if a[0]!=b[0]]
    planes = {l:polysets(board,l) for l in REFERENCE.values()}
    vias = [item for item in board.GetTracks() if isinstance(item,p.PCB_VIA)
            and item.GetNetname() not in ("GND",net)
            and math.dist(via_xy,xy(item.GetPosition())) < 3.5]
    failing = {}
    totals = {"length_mm":0.,"fully_supported_mm":0.,"only_inside_own_guard_mm":0.,
              "void_outside_own_guard_mm":0.,"void_inside_own_with_other_via_near_mm":0.}
    rows = []
    for index,(a,b) in enumerate(zip(route,route[1:])):
        layer = a[0]
        if layer!=b[0] or a[1:]==b[1:]:
            continue
        width = segment_width(raw,net,index,layer)
        tally = {key:0. for key in totals}
        for center,edge,weight in sample_segment(a[1:],b[1:],width):
            tally["length_mm"] += weight
            holes = [point for point in edge if not ref_at(planes[REFERENCE[layer]],point)]
            if not holes:
                tally["fully_supported_mm"] += weight
                continue
            causes = [item for item in vias if any(
                math.dist(point,xy(item.GetPosition()))<=p.ToMM(item.GetWidth(layer))/2+.20
                for point in holes)]
            for item in causes:
                item_data = failing.setdefault(uid(item),{"net":item.GetNetname(),
                    "xy_mm":xy(item.GetPosition()),"near_missing_samples_mm":0.})
                item_data["near_missing_samples_mm"] += weight
            if any(math.dist(point,via_xy)>GUARD for point in holes):
                tally["void_outside_own_guard_mm"] += weight
            elif causes:
                tally["void_inside_own_with_other_via_near_mm"] += weight
            else:
                tally["only_inside_own_guard_mm"] += weight
        for key,value in tally.items():
            totals[key] += value
        rows.append({"layer":board.GetLayerName(layer),"from_mm":a[1:],"to_mm":b[1:],
                     "width_mm":width,**{key:round(value,6) for key,value in tally.items()}})
    for value in failing.values():
        value["near_missing_samples_mm"] = round(value["near_missing_samples_mm"],6)
    return {"via_xy_mm":via_xy,"total":{key:round(value,6) for key,value in totals.items()},
            "parts":rows,"near_foreign_vias":failing}


def exact_pair(audit):
    def sign(v):
        return 0 if abs(v)<1e-10 else math.copysign(1,v)
    results = []
    for a in audit[N]["parts"]:
        for b in audit[P]["parts"]:
            if a["layer"]!=b["layer"] or a["layer"]=="F.Cu" or a["width_mm"]!=.2 or b["width_mm"]!=.2:
                continue
            if abs(a["from_mm"][1]-a["to_mm"][1])>1e-8 or abs(b["from_mm"][1]-b["to_mm"][1])>1e-8:
                continue
            if abs(abs(a["from_mm"][1]-b["from_mm"][1])-.40)>1e-8:
                continue
            if sign(a["to_mm"][0]-a["from_mm"][0])!=sign(b["to_mm"][0]-b["from_mm"][0]):
                continue
            lower = max(min(a["from_mm"][0],a["to_mm"][0]),min(b["from_mm"][0],b["to_mm"][0]))
            upper = min(max(a["from_mm"][0],a["to_mm"][0]),max(b["from_mm"][0],b["to_mm"][0]))
            if upper > lower:
                results.append({"layer":a["layer"],"span_x_mm":[lower,upper],
                                "center_y_mm":[a["from_mm"][1],b["from_mm"][1]],
                                "span_mm":round(upper-lower,6)})
    return sorted(results,key=lambda row:-row["span_mm"])


def main():
    geom, pcb, output = map(Path,sys.argv[1:])
    raw=json.loads(geom.read_text())
    board=p.LoadBoard(str(pcb))
    for net,path in raw["routes"].items():
        path[0][1:] = raw["launches"][net]["pad_xy"]
    audits={net:return_audit(board,raw,net) for net in PAIR}
    coupled=exact_pair(audits)
    for row in coupled:
        layer=board.GetLayerID(row["layer"])
        plane=polysets(board,REFERENCE[layer])
        projected={net:0. for net in PAIR}
        for net,y in zip(PAIR,row["center_y_mm"]):
            x0,x1=row["span_x_mm"]
            for _,edge,weight in sample_segment((x0,y),(x1,y),.2):
                if all(ref_at(plane,point) for point in edge):
                    projected[net]+=weight
        row["width_supported_by_refilled_ground_mm"]={key:round(value,6) for key,value in projected.items()}
    result={"returns":audits,"coupling_exact":coupled,
            "total_xy_skew_mm":round(abs(audits[N]["total"]["length_mm"]-
                                         audits[P]["total"]["length_mm"]),6)}
    output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main()
