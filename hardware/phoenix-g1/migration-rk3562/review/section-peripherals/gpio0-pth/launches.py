"""Read-only continuous polygon screen; empty permissive center region rules out a launch."""
import pcbnew as k
from audit import bbox
from delta import ROOT, board, digest, point, save_json, terminal, uid, xy
from resize import LAYERS
from verify_gpio import rectangle

# Connector, UART source (intersection with the server corridor), slow bus source.
WINDOWS = {"J3.26": (67.7,.5,70.5,5.4), "J3.25": (67.7,.5,70.5,5.4), "U1.Y25": (47.8,22.2,51.,23.6),
           "U1.Y26": (47.8,22.2,51.,23.6), "U10.B1": (59.15,22.15,66.8,23.5),
           "U10.A3": (59.15,22.15,66.8,23.5)}
b = k.LoadBoard(str(board("reduced")))

def polygon(item, layer, margin):
    p = k.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(p, layer, margin, 100, k.ERROR_INSIDE)
    return p

def screen(name, width):
    x,y,r,s = WINDOWS[name]
    allowed = rectangle((x,y),(r,s))
    # Antipad projection Ø0.850. Deliberately allow unrestricted F.Cu travel
    # right up to the window boundary and ignore holes/zones in this upper bound.
    sites = rectangle((x+.425,y+.425),(r-.425,s-.425))
    p = terminal(b,name)
    land = polygon(p,k.F_Cu,0)
    near = allowed.BBox()
    near.Inflate(650000)
    objects = [t for t in [*b.GetPads(), *b.GetTracks()] if near.Intersects(t.GetBoundingBox())]
    single = k.SHAPE_POLY_SET()  # Centers covered by exactly one routed object.
    mobile_shapes = {}
    sites.BooleanSubtract(polygon(p,k.F_Cu,225000+75000-1000))
    for t in sorted(objects, key=uid):
        if t.GetNetCode() == p.GetNetCode():
            continue
        ref = t.GetParentFootprint().GetReference() if isinstance(t,k.PAD) else ""
        gap = 170000 if ref=="J3" else 76200 if ref=="U1" or t.GetNetname().startswith("LPDDR4_") else 200000
        # A small relaxation prevents polygon approximation at a tangent from
        # excluding a nominally legal point. No acceptance on this model alone.
        if t.IsOnLayer(k.F_Cu):
            allowed.BooleanSubtract(polygon(t,k.F_Cu,gap+width//2-1000))
        copper = k.SHAPE_POLY_SET()
        for layer in LAYERS:
            if t.IsOnLayer(layer):
                copper.BooleanAdd(polygon(t,layer,gap+225000-1000))
        single.BooleanSubtract(copper)
        if not isinstance(t,k.PAD):
            exposed = sites.CloneDropTriangulation()
            exposed.BooleanIntersection(copper)
            single.BooleanAdd(exposed)
            mobile_shapes[uid(t)] = (t,copper)
        sites.BooleanSubtract(copper)
    reach = k.SHAPE_POLY_SET()
    for i in range(allowed.OutlineCount()):
        region = allowed.UnitSet(i)
        overlap = region.CloneDropTriangulation()
        overlap.BooleanIntersection(land)
        if overlap.Area():
            reach.BooleanAdd(region)
    # A virtual omission only. Filter out zero-area boundary artifacts (<1 µm²).
    single_obstacles = []
    for ident,(item,copper) in mobile_shapes.items():
        area = single.CloneDropTriangulation()
        area.BooleanIntersection(copper)
        if area.Area() < 1e6:
            continue
        coords = bbox(area)
        area.BooleanIntersection(reach)
        single_obstacles.append(dict(uuid=ident,net=item.GetNetname(),layer=item.GetLayerName(),
            start_mm=xy(item.GetStart()),end_mm=xy(item.GetEnd()),free_center_bbox_mm=coords,
            accessible_with_unchanged_front_um2=area.Area()/1e6))
    bare = sites.Area()/1e6
    sites.BooleanIntersection(reach)
    if name == "J3.26":
        assert sites.Contains(point((68.5,2.835)))
    else:
        assert not sites.Area()
    return dict(pad=name,uuid=uid(p),xy_mm=xy(p.GetPosition()),net=p.GetNetname(),
                width_mm=width/1e6,window_mm=WINDOWS[name],single_copper_obstacles=single_obstacles,reachable_front_bbox_mm=bbox(reach),
                free_pth_center_area_um2=bare,reachable_pth_center_area_um2=sites.Area()/1e6,
                reachable_pth_bbox_mm=bbox(sites))

rows=[screen(p,w) for p in WINDOWS for w in ((200000,76200) if p.startswith(("J3","U1.")) else (200000,))]
save_json(ROOT/"launches.json",dict(source_sha256=digest(board("reduced")),rows=rows))
