"""Screen an alternative supply for U5 from already-fed U3, with fixed project reserves."""
import pcbnew as p
from coupons import ROOT, record, save
from verify import island, load, pads, read, uid
from replay import compressed
from ground import connections
import ground

board = load(ROOT/'south-control/phy-joint.kicad_pcb')
items = {uid(t):t for t in board.GetTracks()}
ids = ['e0e1c60c-cd2a-48f7-a903-9509b8286041','b1c08b49-54db-4267-b902-9c080b700536']
parts=pads(board)
assert all(items[i].GetNetname()=='LPDDR4_DQ4_B' for i in ids)
assert all(uid(parts[n]) in island(board,parts['L403.2']) for n in ('U2.U3','U2.R5'))
assert uid(parts['U2.U5']) not in island(board,parts['L403.2'])
ground.WIN=(26300000,10950000,29080000,13400000)
box=p.BOX2I(p.VECTOR2I(*ground.WIN[:2]),p.VECTOR2I(2780000,2450000))
assert all(box.Contains(items[i].GetBoundingBox()) for i in ids)
assert all(not box.Intersects(p.BOX2I(p.VECTOR2I(a,b),p.VECTOR2I(c-a,d-b))) for a,b,c,d in ground.RESERVES.values())
markers=[r for r in read(ROOT/'baseline-fresh.json')['violations'] if
         any(i['uuid']==ids[1] for i in r['items'])]
class ClearanceView:
    # The connectivity graph always represents the unchanged combined control.
    # Only the indicated F.Cu obstacle geometries are omitted from this bound.
    def __init__(self, ignored):
        self.ignored=set(ignored)
    def __getattr__(self, name):
        return getattr(board,name)
    def GetTracks(self):
        return [t for i,t in items.items() if i not in self.ignored]

results=[]
for ignored in ([],ids[:1],ids):
    for guard in (0,25000):
        outcome=connections(ClearanceView(ignored),parts['U2.U5'],200000,6250,guard,supply='L403.2')
        outcome['path']=compressed(outcome['path']) if outcome['path'] else []
        results.append(dict(excluded_from_clearance_only=ignored,guard_nm=guard,**outcome))
save(ROOT/'south.json',dict(window_nm=ground.WIN,read_only=True,
    objects_before=sorted((record(board,t) for t in [*items.values(),*board.GetPads()] if box.Intersects(t.GetBoundingBox())),key=lambda v:v['uuid']),
    marker_for_via=markers,results=results))
