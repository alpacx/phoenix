"""Check local rear radio passive placements with bounded straight and 45-degree paths."""
from pathlib import Path
import math, sys, json
import pcbnew as p
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from pcb_bounds import inflated_box
b=p.LoadBoard(sys.argv[1]); b.BuildConnectivity()
ref,pin,railref,railnum = sys.argv[2:6]
f=b.FindFootprintByReference(ref); layer=p.B_Cu
q=b.FindFootprintByReference("U25").FindPadByNumber(pin); loc=q.GetPosition()
rail=b.FindFootprintByReference(railref).FindPadByNumber(railnum)
parts=[f.FindPadByNumber(x) for x in ("1", "2")]
old_tracks=[t for t in b.GetConnectivity().GetConnectedTracks(parts[1]) if not isinstance(t,p.PCB_VIA)]
if f.GetLayer()!=layer: f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT)
a,z=parts
assert a.GetNetCode()==q.GetNetCode()
assert z.GetNetCode()==rail.GetNetCode()
def within(o):
    return inflated_box(o,9000000).Contains(loc)
others=[other for other in b.GetFootprints() if other.GetReference()!=ref and within(other)]
courts=[o.GetCourtyard(layer).BBox() for o in others if o.GetLayer()==layer]
released={t.m_Uuid.AsString() for t in old_tracks}
objects=[o for o in [*b.GetTracks(),*(pad for other in others for pad in other.Pads())]
         if o.IsOnLayer(layer) and within(o) and o.m_Uuid.AsString() not in released]
shapes=[(o.GetNetCode(),o.GetEffectiveShape(layer),o.GetBoundingBox()) for o in objects]
holes=[(o.GetNetCode(),o.GetEffectiveHoleShape(),o.GetBoundingBox()) for o in objects if isinstance(o,p.PCB_VIA) or isinstance(o,p.PAD) and o.HasHole()]
def free(o, extra=()):
    sh=o.GetEffectiveShape(layer); n=o.GetNetCode(); bbox=inflated_box(o,250000)
    return not any(other!=n and bbox.Intersects(box) and sh.Collide(s,clear) for rs,clear in ((shapes,201000),(holes,250000),(extra,201000)) for other,s,box in rs)
def line(u,v,net,w):
    t=p.PCB_TRACK(b);t.SetLayer(layer);t.SetWidth(w);t.SetNetCode(net);t.SetStart(u);t.SetEnd(v);return t
def paths(u,v,net,w,limit):
    d=v-u; run=min(abs(d.x),abs(d.y))
    diag=p.VECTOR2I(int(math.copysign(run,d.x)),int(math.copysign(run,d.y)))
    for x in (u+diag,v-diag):
        seg=[line(s,t,net,w) for s,t in ((u,x),(x,v)) if s!=t]
        if 0<sum(t.GetLength() for t in seg)<=limit:
            yield seg
def obstacle(items):
    return [(o.GetNetCode(),o.GetEffectiveShape(layer),o.GetBoundingBox()) for o in items]
near=[]
for o in b.GetConnectivity().GetConnectedItems(rail):
    if not o.IsOnLayer(layer) or not within(o) or o.m_Uuid.AsString() in released:
        continue
    if isinstance(o,p.PCB_VIA) or isinstance(o,p.PAD):
        if isinstance(o,p.PAD) and o.GetParentFootprint().GetReference()==ref: continue
        near.append((o.GetPosition(),o.m_Uuid.AsString()))
    elif isinstance(o,p.PCB_TRACK):
        for k in range(5):
            a0, z0 = o.GetStart(), o.GetEnd()
            v = p.VECTOR2I(round(a0.x+(z0.x-a0.x)*k/4), round(a0.y+(z0.y-a0.y)*k/4))
            near.append((v,o.m_Uuid.AsString()))
opts=[];stats=[0,0,0]
box=q.GetBoundingBox(layer)
toes=[loc]
for x in (box.GetX()+40000,loc.x,box.GetRight()-40000):
    for y in (box.GetY()+40000,loc.y,box.GetBottom()-40000):
        v=p.VECTOR2I(x,y)
        if q.GetEffectiveShape(layer).Collide(v,0):
            toes.append(v)
for angle in range(0,360,15):
    f.SetOrientationDegrees(angle)
    for dx in range(-48,49):
        for dy in range(-48,49):
            pos=loc+p.VECTOR2I(dx*125000,dy*125000); f.SetPosition(pos)
            if any(f.GetCourtyard(layer).BBox().Intersects(c) for c in courts):continue
            stats[0]+=1
            if not free(a) or not free(z): continue
            stats[1]+=1
            for seq in (path for toe in toes for path in paths(toe,a.GetPosition(),q.GetNetCode(),200000,3500000)):
                if not all(free(t,obstacle([z])) for t in seq):continue
                stats[2]+=1
                for sink,uid in near:
                    if math.dist(tuple(sink),tuple(z.GetPosition()))>5500000: continue
                    for supply in paths(z.GetPosition(),sink,rail.GetNetCode(),250000,6000000):
                        if all(free(t,obstacle([a,*seq])) for t in supply):
                            lines=lambda ss: [[list(t.GetStart()),list(t.GetEnd())] for t in ss]
                            opts.append((sum(t.GetLength() for t in seq+supply),angle,list(pos),lines(seq),lines(supply),uid))
                break
print(json.dumps(dict(ref=ref,pin=pin,old_tracks=[t.m_Uuid.AsString() for t in old_tracks],courtyard_clear=stats[0],copper_clear=stats[1],signal_paths=stats[2],candidates=len(opts),top=sorted(opts)[:20])),flush=True)
