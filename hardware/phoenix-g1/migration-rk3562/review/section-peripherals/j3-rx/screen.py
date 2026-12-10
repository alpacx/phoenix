"""Read-only straight-launch screen on the refilled rail, at 5 um spacing."""
import math
import pcbnew as k
from delta import ROOT, board, point, terminal, xy, uid, save_json, RX
b=k.LoadBoard(str(board("rail")))
start=terminal(b,"J3.26").GetPosition()
near=k.BOX2I(point((66.1,1.8)),point((4.6,3.1)))
pads=[p for p in b.GetPads() if p.GetNetname()!=RX and p.GetBoundingBox().Intersects(near)]
tracks=[t for t in b.GetTracks() if t.GetNetname()!=RX and t.GetBoundingBox().Intersects(near)]
layers=[k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu]
obstacles=[]
for t in [*pads,*tracks]:
    for layer in layers:
        if not t.IsOnLayer(layer):
            continue
        s=t.GetEffectiveShape(layer)
        clearance=170000 if isinstance(t,k.PAD) and t.GetParentFootprint().GetReference()=="J3" else 200000
        # A PTH must also clear alien lands by 250 um from the drill.
        obstacles.append((s,clearance,layer,uid(t)))
feasible=[]
# Effective shapes of both immediately adjacent connector lands limit
# straight launches near the source. Screen them first across the entire box.
neighbors=[terminal(b,label).GetEffectiveShape(k.F_Cu) for label in ("J3.24","J3.28")]
tested=0
for x in range(66925,69876,5):
    for y in range(2625,4076,5):
        tested+=1
        end=k.VECTOR2I(x*1000,y*1000)
        line=k.SHAPE_SEGMENT(start,end,200000)
        if any(s.Collide(line,169999) for s in neighbors):
            continue
        if any(s.Collide(end,225000+clear-1) or
               (l==k.F_Cu and s.Collide(line,clear-1)) for s,clear,l,_ in obstacles):
            continue
        feasible.append((x/1000,y/1000))
ordered=sorted(feasible,key=lambda p:math.dist(p,(68.9,2.05)),reverse=True)
save_json(ROOT/"screen.json",dict(step_um=5,tested=tested,eligible_count=len(ordered),
         eligible_xy_mm=ordered,method="Copper and lands only, no assumption of plane continuity"))
