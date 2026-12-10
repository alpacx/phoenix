"""Enumerate the parent's disconnected pad groups independently of ratsnest endpoint choice."""
from collections import defaultdict
import json
from audit import load, opens, partitions
from delta import PARENT, ROOT, board, digest, save_json, uid, xy

b=load(board("parent"))
assert digest(board("parent"))==PARENT
counts=opens(json.loads((ROOT/"parent/drc.json").read_text()))
pad_by_id={uid(p):p for p in b.GetPads()}
by_net=defaultdict(list)
for island in sorted(partitions(b)):
    pads=[pad_by_id[u] for u in island]
    net=pads[0].GetNetname()
    assert all(p.GetNetname()==net for p in pads)
    if net in counts:
        by_net[net].append([[p.GetParentFootprint().GetReference()+"."+p.GetNumber(),
                             uid(p),xy(p.GetPosition())] for p in pads])
assert set(by_net)==set(counts)
assert all(len(by_net[n])==v+1 for n,v in counts.items())
save_json(ROOT/"parent-groups.json",dict(parent_sha256=PARENT,pad_fields=["pad","uuid","xy_mm"],
          open_joins=sum(counts.values()),groups_by_net=by_net))
