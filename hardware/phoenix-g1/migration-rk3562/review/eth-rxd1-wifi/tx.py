import sys,json,pcbnew as p
from screen_eth_phy_escape_sites import front_reach

b=p.LoadBoard(sys.argv[1])
gnd,=[t for t in b.GetTracks() if t.m_Uuid.AsString().startswith('34504188')]
original=p.VECTOR2I(gnd.GetPosition().x,gnd.GetPosition().y)
out=[]
for dx,dy in [(0,0),(.15,0),(.25,0),(.35,0),(.30,.20),(.30,-.20),(0,.30),(0,-.30)]:
    gnd.SetPosition(original+p.VECTOR2I(p.FromMM(dx),p.FromMM(dy)))
    for guard in (.35,0):
        out.append(dict(offset_mm=[dx,dy],guard_mm=guard,launches={
             pin:front_reach(b,b.FindFootprintByReference('U5').FindPadByNumber(str(pin)),
             (64.9,28.8,68.6,32.0),.025,guard) for pin in range(15,21)}))
print(json.dumps(out))
