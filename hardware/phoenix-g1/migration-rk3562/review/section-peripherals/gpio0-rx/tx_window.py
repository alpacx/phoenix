"""Straight J3.25 launches inside the delegated J3 window on the reloaded RX coupon."""
from collections import Counter
import pcbnew as k
from delta import ROOT, board, digest, point, terminal, uid, xy, save_json

b=k.LoadBoard(str(board("coupon")))
p=terminal(b,"J3.25")
rect=k.BOX2I(point((67.0,-0.2)),point((4.2,6.3)))
layers=(k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu)
obs=[]
for t in [*b.GetPads(),*b.GetTracks()]:
    if t.GetNetname()==p.GetNetname() or not rect.Intersects(t.GetBoundingBox()):
        continue
    gap=170000 if isinstance(t,k.PAD) and t.GetParentFootprint().GetReference()=="J3" else 200000
    for layer in layers:
        if t.IsOnLayer(layer):
            obs.append((t.GetEffectiveShape(layer),layer,gap,uid(t),t.GetNetname()))
neighbors=[terminal(b,name).GetEffectiveShape(k.F_Cu) for name in ("J3.23","J3.27")]
screened=0
remaining=[]
blockers=Counter()
for x in range(68125,70076,5):
    for y in range(925,4976,5):
        screened+=1
        at=k.VECTOR2I(x*1000,y*1000)
        line=k.SHAPE_SEGMENT(p.GetPosition(),at,200000)
        if any(s.Collide(line,169999) for s in neighbors):
            continue
        hits={(u,n) for s,l,g,u,n in obs if s.Collide(at,225000+g-1)
              or (l==k.F_Cu and s.Collide(line,g-1))}
        if not hits:
            remaining.append(xy(at))
        elif len(hits)==1:
            blockers.update(hits)
save_json(ROOT/"tx-window.json",dict(source_sha256=digest(board("coupon")),
    pad=uid(p),pad_xy_mm=xy(p.GetPosition()),window_mm=[[67.7,.5],[70.5,5.4]],
    nominal_projection_radius_mm=.425,grid_um=5,centers_tested=screened,eligible_xy_mm=remaining,
    single_blockers=[dict(uuid=u,net=n,centers=v) for (u,n),v in sorted(blockers.items())]))
