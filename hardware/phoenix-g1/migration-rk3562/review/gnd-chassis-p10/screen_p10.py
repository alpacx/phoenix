#!/usr/bin/env python3
"""Read or generate the local P10 coupon, with offline geometric screening."""
from bisect import bisect_right
from collections import defaultdict
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys
import uuid

EXPERIMENTS = Path("hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel")
EXPECTED = "dc7fbeb486fe8db6358663bd47525a5f36d613aa9aaecd767cd7f02f0dedc6c0"
LAYERS = ["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
SOURCE, TARGET = (72.35,14.28), (75.64,12.26)
BOUNDS = (70,80,9,16)
NET = "CHASSIS"
THRESHOLD = .2
HOLE_THRESHOLD = .25
TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+')


def tree(data):
    stack = []
    for match in TOKEN.finditer(data):
        value = match[0]
        if value == "(":
            stack.append([])
        elif value == ")":
            node = stack.pop()
            if not stack:
                return node
            stack[-1].append(node)
        else:
            stack[-1].append(json.loads(value) if value.startswith('"') else value)
    raise ValueError("Incomplete S-expression")


def children(node,key):
    return [child for child in node if isinstance(child,list) and child[0] == key]


def item(node,key,default=None):
    rows = children(node,key)
    return rows[0][1:] if rows else default


def scalar(node,key):
    value = item(node,key)
    return value[0] if value else None


def point(node,key):
    return tuple(map(float,item(node,key)[:2]))


def prop(node,key):
    return next(row[2] for row in children(node,"property") if row[1] == key)


def distance(xy,a,b):
    dx,dy = b[0]-a[0], b[1]-a[1]
    d = dx*dx+dy*dy
    t = ((xy[0]-a[0])*dx+(xy[1]-a[1])*dy)/d if d else 0
    t = max(0,min(1,t))
    return math.dist(xy,(a[0]+t*dx,a[1]+t*dy))


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def segment_distance(a,b,c,d):
    if (cross(a,b,c)*cross(a,b,d) < 0 and cross(c,d,a)*cross(c,d,b) < 0):
        return 0.
    return min(distance(a,c,d),distance(b,c,d),distance(c,a,b),distance(d,a,b))


def local(a,b,r):
    x0,x1,y0,y1 = BOUNDS
    return (max(a[0],b[0])+r >= x0-3 and min(a[0],b[0])-r <= x1+3 and
            max(a[1],b[1])+r >= y0-3 and min(a[1],b[1])-r <= y1+3)


def obstacles(board):
    obj = defaultdict(list)

    def add(layers,a,b,radius,label,net,is_hole=False):
        if local(a,b,radius) or net == "ETH_CENTER_TAP":
            for layer in layers:
                obj[layer].append((a,b,radius,label,net,is_hole))

    for fp in children(board,"footprint"):
        reference = prop(fp,"Reference")
        x,y = point(fp,"at")
        angle = math.radians(float((item(fp,"at")+["0"])[2]))
        for pad in children(fp,"pad"):
            px,py = point(pad,"at")
            xy = (round(x+math.cos(angle)*px+math.sin(angle)*py,6),
                  round(y-math.sin(angle)*px+math.cos(angle)*py,6))
            layers = item(pad,"layers")
            layers = LAYERS if "*.Cu" in layers else [l for l in layers if l in LAYERS]
            size = point(pad,"size")
            if not local(xy,xy,math.hypot(*size)/2) and scalar(pad,"net") != "ETH_CENTER_TAP":
                continue
            assert not item(pad,"offset") and not item(pad,"padstack")
            shape = pad[3]
            assert shape in {"circle","oval","roundrect","rect"}
            radius = size[0]/2 if shape == "circle" else math.hypot(*size)/2
            label = f"{reference}.{pad[1]}@{xy}"
            net = scalar(pad,"net")
            if pad[2] != "np_thru_hole":
                add(layers,xy,xy,radius,label,net)
            drill = item(pad,"drill")
            if drill:
                assert len(drill) == 1
                add(LAYERS,xy,xy,float(drill[0])/2,label+" bore",net,True)
    for t in children(board,"segment"):
        add([scalar(t,"layer")],point(t,"start"),point(t,"end"),float(scalar(t,"width"))/2,
            scalar(t,"uuid"),scalar(t,"net"))
    for v in children(board,"via"):
        a = point(v,"at")
        r = float(scalar(v,"size"))/2
        if not local(a,a,r):
            continue
        assert item(v,"layers") == ["F.Cu","B.Cu"]
        add(LAYERS,a,a,r,scalar(v,"uuid"),scalar(v,"net"))
        add(LAYERS,a,a,float(scalar(v,"drill"))/2,scalar(v,"uuid")+" bore",scalar(v,"net"),True)
    for arc in children(board,"arc"):
        a,b = point(arc,"start"),point(arc,"end")
        mid = point(arc,"mid")
        # Any nearby curved track needs explicit treatment before accepting the model.
        assert not local(a,b,math.dist(a,mid)+math.dist(mid,b)+float(scalar(arc,"width"))/2)
    assert not [x for x in board if isinstance(x,list)
                and x[0].startswith("gr_") and scalar(x,"layer") in LAYERS]
    return obj


def clearance(path,width,items):
    minimum = {}
    for c,d,r,label,net,is_hole in items:
        if net == NET:
            continue
        gap = min(segment_distance(a,b,c,d) for a,b in itertools.pairwise(path))-width/2-r
        key = "hole" if is_hole else (net or "unassigned copper")
        if key not in minimum or gap < minimum[key][0]:
            minimum[key] = (gap,label)
    return minimum


def acceptable(path,width,layer,objects):
    r = width/2
    x0,x1,y0,y1 = BOUNDS
    if not all(x0+r <= x <= x1-r and y0+r <= y <= y1-r for x,y in path):
        return False
    return all(gap+1e-8 >= (HOLE_THRESHOLD if key == "hole" else THRESHOLD)
               for key,(gap,_) in clearance(path,width,objects[layer]).items())


def plane_edges(board):
    planes = defaultdict(list)
    for zone in children(board,"zone"):
        if item(zone,"keepout"):
            pts = [tuple(map(float,p[1:])) for p in item(children(zone,"polygon")[0],"pts")]
            assert max(p[1] for p in pts) < BOUNDS[2] or min(p[1] for p in pts) > BOUNDS[3] or max(p[0] for p in pts) < BOUNDS[0] or min(p[0] for p in pts) > BOUNDS[1]
        for poly in children(zone,"filled_polygon"):
            assert scalar(zone,"net") == "GND" and scalar(poly,"layer") in ("In1.Cu","In4.Cu")
            pts = [tuple(map(float,p[1:])) for p in item(poly,"pts")]
            planes[scalar(poly,"layer")].append(list(zip(pts,pts[1:]+pts[:1])))
    return planes


def overlap(path,width,planes,step):
    x0 = min(p[0] for p in path)-width/2
    x1 = max(p[0] for p in path)+width/2
    y0 = min(p[1] for p in path)-width/2
    y1 = max(p[1] for p in path)+width/2
    nx,ny = math.ceil((x1-x0)/step),math.ceil((y1-y0)/step)
    hits = {layer:0 for layer in planes}
    total = 0
    reduced = {layer:[[edge for edge in polygon
                        if max(edge[0][1],edge[1][1]) >= y0 and min(edge[0][1],edge[1][1]) <= y1]
                       for polygon in groups] for layer,groups in planes.items()}
    for j in range(ny):
        y = y0+(j+.5)*step
        crossings = {layer:[sorted(px+(qx-px)*(y-py)/(qy-py)
                                  for (px,py),(qx,qy) in polygon if (py>y)!=(qy>y))
                            for polygon in groups] for layer,groups in reduced.items()}
        for i in range(nx):
            x = x0+(i+.5)*step
            if min(distance((x,y),a,b) for a,b in itertools.pairwise(path)) > width/2:
                continue
            total += 1
            for layer, rows in crossings.items():
                if any(bisect_right(row,x)%2 for row in rows):
                    hits[layer] += 1
    return {"track_mm2":round(total*step*step,6),
            **{layer:round(n*step*step,6) for layer,n in hits.items()}}


def crossing(a,b,c,d,first_width,second_width):
    """For crossing rectilinear strips, give exact common area if caps are remote."""
    ux,uy = b[0]-a[0], b[1]-a[1]
    vx,vy = d[0]-c[0], d[1]-c[1]
    first_length,second_length = math.hypot(ux,uy),math.hypot(vx,vy)
    det = ux*vy-uy*vx
    t = ((c[0]-a[0])*vy-(c[1]-a[1])*vx)/det
    u = ((c[0]-a[0])*uy-(c[1]-a[1])*ux)/det
    assert 0 < t < 1 and 0 < u < 1
    sine = abs(det)/(first_length*second_length)
    guard = (first_width+second_width)/(2*sine)
    # This conservative guard excludes the ends of either strip.
    assert min(t,1-t)*first_length > guard and min(u,1-u)*second_length > guard
    return (a[0]+t*ux,a[1]+t*uy), math.degrees(math.asin(min(sine,1))), first_width*second_width/sine


def describe(name,path,width,layer,objects,planes):
    print(name,layer,width,path,"length_mm",round(sum(math.dist(a,b) for a,b in itertools.pairwise(path)),6),
          "passes_same_layer",acceptable(path,width,layer,objects))
    for other_layer in LAYERS:
        distances = clearance(path,width,objects[other_layer])
        selected = [(key,round(gap,6),label) for key,(gap,label) in sorted(distances.items(),key=lambda entry:entry[1])
                    if gap < 2 or key in ("GND","ETH_CENTER_TAP","hole")]
        print("  projection",other_layer,selected)
    mounting = min((min(distance(a,c,d) for c,d in itertools.pairwise(path))-width/2-r,label)
                   for a,_,r,label,net,is_hole in objects[layer]
                   if is_hole and net is None and label.startswith("J2.@"))
    print("  J2 NPTH distance",round(mounting[0],6),mounting[1])
    for step in (.025,.01,.005):
        print("  area step",step,overlap(path,width,planes,step))


def write_coupon(source,data,board,path,width,layer,out):
    added = []
    for a,b in itertools.pairwise(path):
        uid = uuid.uuid5(uuid.NAMESPACE_URL,f"phoenix-gnd-chassis-p10:{EXPECTED}:{layer}:{width}:{a}:{b}")
        added.append(
            f'\t(segment\n'
            f'\t\t(start {a[0]} {a[1]})\n'
            f'\t\t(end {b[0]} {b[1]})\n'
            f'\t\t(width {width})\n'
            f'\t\t(layer "{layer}")\n'
            f'\t\t(net "{NET}")\n'
            f'\t\t(uuid "{uid}")\n'
            f'\t)'
        )
    end = data.rfind(")")
    candidate = data[:end]+"\n".join(added)+"\n"+data[end:]
    out.write_text(candidate)
    loaded = tree(out.read_text())
    assert loaded[:-len(added)] == board
    saved = loaded[-len(added):]
    assert all(t[0]=="segment" and scalar(t,"net")==NET and scalar(t,"layer")==layer for t in saved)
    assert [(point(t,"start"),point(t,"end")) for t in saved] == list(itertools.pairwise(path))
    assert not any(scalar(t,"net")==NET for t in children(board,"segment"))
    for suffix in (".kicad_pro",".kicad_dru"):
        out.with_suffix(suffix).write_bytes(source.with_suffix(suffix).read_bytes())
    print("candidate",out.name,hashlib.sha256(out.read_bytes()).hexdigest(),
          "segment_uuid", [scalar(t,"uuid") for t in saved])


def main():
    exp = Path(sys.argv[1]) / EXPERIMENTS
    meta = json.loads((exp/"layout-eth-cfg-ext.json").read_text())
    source = exp / meta["board"]
    data = source.read_bytes()
    assert hashlib.sha256(data).hexdigest() == meta["sha256"] == EXPECTED
    data = data.decode()
    board = tree(data)
    for pad in children(next(fp for fp in children(board,"footprint") if prop(fp,"Reference")=="J2"),"pad"):
        if pad[1] in ("P10","SHIELD0"):
            assert scalar(pad,"net") == NET and "*.Cu" in item(pad,"layers")
    objects = obstacles(board)
    planes = plane_edges(board)
    routes = {
        "direct": [SOURCE,TARGET],
        "north": [SOURCE,(71.9,13.4),(71.9,11.8),(72.65,11.05),(74.45,11.05),TARGET],
        "east": [SOURCE,(74.5,14.28),(75.64,13.14),TARGET],
    }
    viable = []
    for name,path in routes.items():
        for layer in ("F.Cu","B.Cu"):
            for width in (.2,.4,1.):
                on_layer = clearance(path,width,objects[layer])
                ok = acceptable(path,width,layer,objects)
                if ok:
                    viable.append((name,path,width,layer))
                print("trial",name,layer,width,ok, sorted(on_layer.items(),key=lambda row:row[1])[:2])
    assert viable
    selected = next(row for row in viable if row[0]=="direct" and row[3]=="F.Cu" and row[2]==.4)
    for name,path,width,layer in (selected,("north",routes["north"],.4,"F.Cu"),
                                 ("east",routes["east"],.4,"F.Cu")):
        describe(name,path,width,layer,objects,planes)
    for layer, uid in (("In3.Cu","0a5a39f1-96c8-4838-ace2-402caf9551d4"),
                       ("B.Cu","b3e86b5b-dbd5-44cb-a8f3-4e3552f35965")):
        (a,b,radius,_,net,_), = [row for row in objects[layer] if row[3] == uid]
        p,angle,area = crossing(SOURCE,TARGET,a,b,.4,radius*2)
        print("direct projected crossing",layer,net,tuple(round(x,6) for x in p),
              f"acute_angle_deg={angle:.6f}",f"area_mm2={area:.6f}")
    for width in (.2,1.):
        print("direct sensitivity",width,overlap(routes["direct"],width,planes,.005))
    _,path,width,layer = selected
    write_coupon(source,data,board,path,width,layer,Path(sys.argv[2]))


if __name__ == "__main__":
    main()
