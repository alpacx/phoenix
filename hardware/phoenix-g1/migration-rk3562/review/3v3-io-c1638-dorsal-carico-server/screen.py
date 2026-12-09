"""Dry geometry screen, with no board write."""
import collections
import functools
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import pcbnew as p
from pcb_power_leg import barrel, ls, make, vec

source = Path(sys.argv[1])
digest = hashlib.sha256(source.read_bytes()).hexdigest()
assert digest == '4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2'
start = time.monotonic()
board = p.LoadBoard(str(source))
board.BuildConnectivity()
cap = board.FindFootprintByReference('C1638')
u1 = board.FindFootprintByReference('U1').FindPadByNumber('1M4')
uid = lambda item: item.m_Uuid.AsString()
old = '33d0e07b-c972-4dbf-be25-db3cc12dccab'
ground = (40700000, 23600000)
feed = (36025000, 25350000)
net = u1.GetNetCode()
gnd = cap.FindPadByNumber('2').GetNetCode()
xmin, xmax, ymin, ymax = 35700000, 41400000, 21800000, 25700000
step = int(sys.argv[2])
expanded_tap = '--survey-tap' in sys.argv
offsets = [(dx*step, dy*step) for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy]
def inside(pt, radius):
    return xmin+radius <= pt[0] <= xmax-radius and ymin+radius <= pt[1] <= ymax-radius

def screen(omit_cap=False):
    objects = [*board.GetTracks(), *(q for f in board.GetFootprints() for q in f.Pads())]
    near = p.BOX2I(vec((xmin-800000,ymin-800000)),vec((xmax-xmin+1600000,ymax-ymin+1600000)))
    objects = [
        o for o in objects
        if near.Intersects(o.GetBoundingBox()) and uid(o) != old
        and not (omit_cap and isinstance(o,p.PAD) and o.GetParentFootprint() == cap)
    ]
    tile = 400000
    index = collections.defaultdict(list)
    for o in objects:
        bb = o.GetBoundingBox()
        bb.Inflate(650000)
        shapes = {l:o.GetEffectiveShape(l) for l in ls if o.IsOnLayer(l)}
        pad = isinstance(o,p.PAD)
        hole = o.GetEffectiveHoleShape() if isinstance(o,p.PCB_VIA) or pad and o.GetDrillSize().x else None
        u1_pad = pad and o.GetParentFootprint().GetReference() == 'U1'
        for i in range(bb.GetLeft()//tile,bb.GetRight()//tile+1):
            for j in range(bb.GetTop()//tile,bb.GetBottom()//tile+1):
                index[i,j].append((o.GetNetCode(), shapes, hole, pad, u1_pad, uid(o)))
    zones = [*board.Zones(), *(z for f in board.GetFootprints() for z in f.Zones())]
    keep = {l:[z.Outline() for z in zones if z.IsOnLayer(l) and z.GetIsRuleArea() and z.GetDoNotAllowTracks()] for l in ls}
    via_keep = [z.Outline() for z in zones if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
    @functools.lru_cache(None)
    def free(layer, a, z, width, code):
        if not inside(a,width/2) or not inside(z,width/2):
            return False
        shape = make(board,a,z,width,code,layer).GetEffectiveShape(layer)
        for n, shapes, hole, _, cpu, _ in index[a[0]//tile,a[1]//tile]:
            if hole and shape.Collide(hole,250000) and n != code:
                return False
            if n != code and layer in shapes and shape.Collide(shapes[layer],76200 if cpu else 200000):
                return False
        return not any(shape.Collide(k,0) for k in keep[layer])
    def via_conflicts(at):
        v = barrel(board,at,net)
        shape, hole = v.GetEffectiveShape(p.F_Cu), v.GetEffectiveHoleShape()
        conflicts = []
        if not inside(at,225000):
            return ['scope']
        if any(shape.Collide(k,0) for k in via_keep):
            conflicts.append('via keepout')
        for n, shapes, h, pad, cpu, uuid in index[at[0]//tile,at[1]//tile]:
            if h and (hole.Collide(h,250000) or n != net and shape.Collide(h,250000)):
                conflicts.append((uuid,'hole'))
            for layer,s in shapes.items():
                if pad and shape.Collide(s,0):
                    conflicts.append((uuid,'via on land',board.GetLayerName(layer)))
                if n != net and (shape.Collide(s,76200 if cpu else 200000) or hole.Collide(s,250000)):
                    conflicts.append((uuid,'foreign copper',board.GetLayerName(layer)))
        return conflicts

    @functools.lru_cache(None)
    def site(at):
        return not via_conflicts(at)

    def flood(origin, layer, width, code, limit=lambda at:True):
        parent = {origin:None}
        todo = collections.deque([origin])
        while todo:
            a = todo.popleft()
            for dx,dy in offsets:
                z = a[0]+dx,a[1]+dy
                if z not in parent and limit(z) and free(layer,a,z,width,code):
                    parent[z] = a
                    todo.append(z)
        return parent

    def path(tree, at):
        points = []
        while at is not None:
            if len(points)>1 and (points[-1][0]-at[0])*(points[-2][1]-points[-1][1]) == (points[-1][1]-at[1])*(points[-2][0]-points[-1][0]):
                points.pop()
            points.append(at)
            at = tree[at]
        return points[::-1]

    back = tuple(cap.FindPadByNumber('1').GetPosition())
    raw_ground = tuple(cap.FindPadByNumber('2').GetPosition())
    tree = flood(back,p.B_Cu,250000,net)
    ret = flood(ground,p.B_Cu,300000,gnd)
    origin = tuple(u1.GetPosition())
    output = {'cap':tuple(cap.GetPosition()),'angle':cap.GetOrientationDegrees(),'B_nodes':len(tree),'arms':{}}
    def join(front,at,offset,layer,width,code):
        return min((z for z in front if math.dist(z,at)<=offset and free(layer,z,at,width,code)), key=lambda z: math.dist(at,z), default=None)
    g = join(ret,raw_ground,step*1.5,p.B_Cu,300000,gnd)
    output['ground'] = path(ret,g)+[raw_ground] if g else None
    for name, anchor, layer, width, limit in [
        ('load',origin,p.F_Cu,127000,lambda a:omit_cap or math.dist(a,origin)<=850000),
        ('feed',feed,p.In2_Cu,250000,lambda a: (omit_cap and expanded_tap and math.dist(a,feed)<=1500000) or (a[0]<=36500000 and math.dist(a,feed)<=650000))]:
        front = flood(anchor,layer,width,net,limit)
        legal = [a for a in front if site(a)]
        solutions = []
        for a in legal:
            z = join(tree,a,step*1.5,p.B_Cu,250000,net)
            if z is not None:
                outer = path(front,a)
                bottom = path(tree,z)+([a] if z != a else [])
                solutions.append((sum(math.dist(x,y) for segment in (outer,bottom) for x,y in zip(segment,segment[1:])),a,outer,bottom))
        closest = sorted(
            (len(set(row[0] if isinstance(row,tuple) else row for row in violations)), math.dist(a,anchor), a, violations)
            for a in front if inside(a,225000) and (violations := via_conflicts(a))
        )[:3]
        output['arms'][name] = dict(nodes=len(front),legal_vias=legal,shortest=sorted(solutions)[:8],closest=closest)
    return output

poses=[(40500000,23000000,0),(40150000,23600000,0),(39850000,23500000,0),(39500000,23100000,0),(39800000,23000000,90),(40000000,23800000,-90)]
rows=[]
for x,y,angle in poses:
    cap.SetOrientationDegrees(angle)
    cap.SetPosition(vec((x,y)))
    rows.append(screen())
cap.SetPosition(vec((100000000,100000000)))
rows.append(screen(omit_cap=True))
rows[-1]['optimistic_without_passive_copper'] = True
print(json.dumps(dict(parent=digest,grid_nm=step,expanded_optimistic_tap=expanded_tap,elapsed_seconds=round(time.monotonic()-start,3),poses=rows),indent=2))
