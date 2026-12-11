"""Close the mux side of TX1 on the front and preserve the AON-ready connection."""
from math import dist,sqrt
from uuid import NAMESPACE_URL,uuid5
from merge_u8 import *
from dm import vec
from finish import export,holes
from measure_return import stroke

P_ROUTE=[(18.4,18.8),(18.4,18.38),(19.195,17.585),(19.4,17.585)]
N_END=round(18.8+sum(dist(a,b) for a,b in zip(P_ROUTE,P_ROUTE[1:]))-.207*(sqrt(2)-1),6)
N_ROUTE=[(18.8,18.8),(19.007,18.593),(N_END,18.593)]
CONTROL=[(20.175,16.125),(20.175,16.38),(20.81,17.015),(21.72,17.015),(22.10,17.395),(22.10,19.125),(21.0,20.225),(20.275,20.225)]
ORIGINAL='b82dca55-802c-4055-8f85-09de1f0f71cf'
ROUTES={'AON_READY':CONTROL,'MUX_TX1_P':P_ROUTE,'MUX_TX1_N':N_ROUTE}
def key(net,i):return str(uuid5(NAMESPACE_URL,f'phoenix/board-continuity/mux-tx1/{net}/{i}'))
def build():
    before=W/'u8-tx2'/NAME
    assert sha(before)=='3b4fc78cbb59acf1bf6795742dc8a6feb6a5b5636b50e3c00b05978ac42818da'
    path=project('mux-tx1')
    b=load(before)
    old=next(t for t in b.GetTracks() if uid(t)==ORIGINAL)
    assert xy(old.GetStart())==CONTROL[0] and xy(old.GetEnd())==(20.175,19.875) and old.GetNetname()=='AON_READY' and old.GetWidth()==200000
    b.Delete(old)
    for k in ('7df0a791-056f-4fb6-b22d-e89f6aa37a48','846ce3d1-d3bc-40eb-a60d-56b5180becea'):
        turn=next(t for t in b.GetTracks() if uid(t)==k)
        assert turn.GetNetname()=='AON_READY' and turn.GetWidth()==200000
        b.Delete(turn)
    for ref,route in [('C601',P_ROUTE),('C602',N_ROUTE)]:
        cap=b.FindFootprintByReference(ref)
        cap.Flip(cap.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
        cap.SetOrientationDegrees(0)
        x,y=route[-1]
        cap.SetPosition(vec((x+.48,y)))
        assert xy(cap.FindPadByNumber('1').GetPosition())==route[-1]
    for net,route in ROUTES.items():
        for i,(a,z) in enumerate(zip(route,route[1:])):
            t=pcb.PCB_TRACK(b)
            t.SetStart(vec(a));t.SetEnd(vec(z))
            t.SetLayer(pcb.F_Cu);t.SetWidth(200000)
            t.SetNet(b.FindNet(net));t.SetUuid(pcb.KIID(key(net,i)))
            b.Add(t)
    pcb.ZONE_FILLER(b).Fill(b.Zones())
    pcb.SaveBoard(str(path),b)
    return path

if __name__=='__main__':
    print(build())
