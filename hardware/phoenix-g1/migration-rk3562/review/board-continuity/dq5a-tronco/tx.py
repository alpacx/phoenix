"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
plan=read(W/'route.json')
p=ROOT/plan['source']/NAME
q=ROOT/plan['stage']/NAME
a,b=load(p),load(q)
F,B,I1,I2,I3,I4=pcb.F_Cu,pcb.B_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu
layers=[F,I1,I2,I3,I4,B]
all_layers=[F,I1,I2,I3,I4,B]
# The shortened LCD_DC route on In4 is part of the inherited projections.
ref_layer={F:I1,I2:I1,I3:I4,B:I4,I4:I1}
name=b.GetLayerName
def via(t):
    return isinstance(t,pcb.PCB_VIA)
def route_layer(o):
    if isinstance(o,pcb.PAD):
        l,=[side for side in (F,B) if o.IsOnLayer(side)]
        return l
    return o.GetLayer()
def geom(t):
    if via(t):
        return dict(net=t.GetNetname(),at=xy(t.GetPosition()),diameter=t.GetWidth(F)/1e6,
                    drill=t.GetDrillValue()/1e6,flashed=[name(l) for l in all_layers if t.FlashLayer(l)])
    return dict(net=t.GetNetname(),start=xy(t.GetStart()),end=xy(t.GetEnd()),layer=name(t.GetLayer()),width=t.GetWidth()/1e6)
def position(f):
    return dict(ref=f.GetReference(),value=f.GetValue(),site=xy(f.GetPosition()),
                layer=name(f.GetLayer()),degrees=f.GetOrientationDegrees(),
                pads={uid(x):[x.GetNumber(),x.GetNetname(),xy(x.GetPosition())] for x in f.Pads()})
def edits(old,new,desc):
    return {i:dict(before=desc(old[i]) if i in old else None,after=desc(new[i]) if i in new else None)
            for i in sorted(old.keys() | new.keys()) if i not in old or i not in new or desc(old[i])!=desc(new[i])}
old,new=({uid(t):t for t in br.GetTracks()} for br in (a,b))
fa,fb=({uid(f):f for f in br.GetFootprints()} for br in (a,b))
assert fa.keys()==fb.keys()
changes,poses=edits(old,new,geom),edits(fa,fb,position)
refs={v['after']['ref'] for v in poses.values()}
nets=set((row['after'] or row['before'])['net'] for row in changes.values())
for row in poses.values():
    for step in row.values():nets.update(pad[1] for pad in step['pads'].values())
assert {uid(t):t.GetNetname() for t in a.GetPads()}=={uid(t):t.GetNetname() for t in b.GetPads()}
assert all(fa[i].GetValue()==fb[i].GetValue() for i in fa)
changed=[new[k] for k in changes if k in new]
pads=[x for i in poses for x in fb[i].Pads()]
barrels=[t for t in new.values() if via(t)]
# including when a native aperture also contains a neighbouring signal.
def radius(t,l):
    return max(t.GetDrillValue()/2e6+.2505,t.GetWidth(l)/2e6+.2005 if t.FlashLayer(l) else 0)
def own_disk(t,l):
    # KiCad plots 24-sided circumscribed antipads. Reserve 10 nm for integer rounding.
    r=radius(t,l)/math.cos(math.pi/24)+.00001
    x,y=xy(t.GetPosition())
    path=pcb.SHAPE_LINE_CHAIN()
    for j in range(24):
        phi=(j+.5)*math.pi/12
        path.Append(vec((x+r*math.cos(phi),y+r*math.sin(phi))))
    path.SetClosed(True)
    poly=pcb.SHAPE_POLY_SET()
    poly.AddOutline(path)
    return poly
def tx1(board):
    line,=[v for v in board.GetTracks() if uid(v).startswith('95abe245')]
    hole,=[v for v in board.GetTracks() if uid(v).startswith('93c6bc30')]
    assert line.GetNetname()==hole.GetNetname()=='USB_TX1_N' and line.GetLayer()==B
    assert geom(line)==geom(old[uid(line)]) and geom(hole)==geom(old[uid(hole)])
    assert tuple(hole.GetPosition())==(10415000,17060000) and hole.GetDrillValue()==200000 and not hole.FlashLayer(I4)
    plane=reference(board,I4)
    def clipped():
        cut=shadow(line,B)
        cut.BooleanSubtract(plane)
        outside=pcb.SHAPE_POLY_SET(cut)
        outside.BooleanSubtract(own_disk(hole,I4))
        assert not outside.Area()
        return cut
    cut=clipped()
    plane.Unfracture()
    flat=clipped()
    assert flat.OutlineCount()==1
    pts=flat.COutline(0)
    return cut,flat.Area()/1e6,{tuple(pts.CPoint(j)) for j in range(pts.PointCount())}
original,area0,vertices0=tx1(a)
def measure_tx1(board):
    result,area1,vertices1=tx1(board)
    delta=pcb.SHAPE_POLY_SET(result)
    delta.BooleanSubtract(original)
    print('raw_delta_um2',delta.Area()/1e6,'flat_um2',area0,area1,'vertices',sorted(vertices0^vertices1))
measure_tx1(b)
measure_tx1(load(ROOT/'overlay'/NAME))
