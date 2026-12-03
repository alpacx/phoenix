"""Find relocated 3V3_PHY front branches with both adjacent launches reachable."""
import json,math,sys
import pcbnew as pcb
from all_front import front_reach

board=pcb.LoadBoard(sys.argv[1])
phy=board.FindFootprintByReference('U5')
layer=pcb.F_Cu
ids=('b6007f8d','2ce8bea9','b7938c83','a227a760','2446eb45','e93c9c92')
removed=[t for t in board.GetTracks() if t.m_Uuid.AsString().startswith(ids)]
assert len(removed)==len(ids)
for t in removed:board.Remove(t)
net='+3V3_PHY'
zone=pcb.BOX2I(pcb.VECTOR2I(59600000,32400000),pcb.VECTOR2I(1900000,1900000))
obstacles=[o.GetEffectiveShape(layer) for o in
    [*board.GetTracks(),*(q for f in board.GetFootprints() for q in f.Pads())]
    if o.GetNetname()!=net and o.IsOnLayer(layer) and o.GetBoundingBox().Intersects(zone)]
end=(60100000,33900000)
def make(a,b):
    s=pcb.PCB_TRACK(board)
    s.SetLayer(layer)
    s.SetWidth(300000)
    s.SetStart(pcb.VECTOR2I(*a))
    s.SetEnd(pcb.VECTOR2I(*b))
    s.SetNetCode(board.GetNetcodeFromNetname(net))
    return s
candidates=[]
for x in (60300000,60450000,60600000,60750000,60900000):
    for y in (32800000,32860000,32950000):
        a=(x,y)
        for bend_x in range(60000000,60900001,50000):
            for bend_y in range(33100000,33600001,50000):
                mid=(bend_x,bend_y)
                tracks=[make(a,mid),make(mid,end)]
                if any(t.GetEffectiveShape(layer).Collide(other,200000) for t in tracks for other in obstacles):
                    continue
                clear_pad=phy.FindPadByNumber('40').GetEffectiveShape(layer)
                if not clear_pad.Collide(tracks[0].GetEffectiveShape(layer),0):
                    continue
                candidates.append((a,mid,end))
if len(sys.argv)<=2:
    print(json.dumps(dict(clear=len(candidates),
                          rightmost=sorted(candidates,key=lambda chain: -chain[1][0])[:20])),flush=True)
else:
    choices=[]
    for target_y in (33100000,33300000,33500000):
        for target_x in (60200000,60750000):
            subset=[chain for chain in candidates if chain[1]==(target_x,target_y)]
            if subset:
                choices.append(min(subset,key=lambda c:math.dist(c[0],(60300000,32860000))))
    i=int(sys.argv[2])
    if i>=len(choices):
        print('null')
        raise SystemExit
    chain=choices[i]
    tracks=[make(a,b) for a,b in zip(chain,chain[1:])]
    for t in tracks:board.Add(t)
    data=[front_reach(board,phy.FindPadByNumber(str(pin)),(57.5,30.5,65.,36.),.025,.35)
          for pin in (38,39)]
    pairs=[(math.dist(p,q),p,q) for p in data[0]['nearest_sites'] for q in data[1]['nearest_sites']]
    print(json.dumps(dict(chain=chain,result=data,maxdist=max(pairs) if pairs else None)),flush=True)
