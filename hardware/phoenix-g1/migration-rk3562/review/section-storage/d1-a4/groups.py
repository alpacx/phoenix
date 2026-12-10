"""Enumerate the parent's 19 section edges, using physical pad sets across A/B."""
from collections import Counter, defaultdict
import hashlib
import sys
import pcbnew as pcb

import trial as t
import replay as cad

def classify(name):
    board=cad.load(t.path(name))
    items={cad.uid(o):o for o in t.objects(board)}
    connectivity=board.GetConnectivity()
    def partition(obj):
        group={cad.uid(p) for p in connectivity.GetConnectedItems(obj) if isinstance(p,pcb.PAD)}
        if isinstance(obj,pcb.PAD):
            group.add(cad.uid(obj))
        assert group
        return tuple(sorted(group))

    def digest(group):
        return hashlib.sha256(','.join(group).encode()).hexdigest()

    # Fixed witnesses from the fresh DRC on A survive both deltas. A new DRC
    # may report a different segment on the same physical island.
    witnesses=cad.read(cad.root/'parent-edges.json')
    x,y,x2,y2=t.WINDOW
    box=pcb.BOX2I(cad.point(x,y), cad.point(x2-x,y2-y))
    local=defaultdict(set)
    nets={cad.net(row) for row in witnesses}
    for obj in items.values():
        if obj.GetNetname() in nets and obj.GetBoundingBox().Intersects(box):
            local[obj.GetNetname()].add(partition(obj))
    assert all(len(s)<=1 for s in local.values())
    def edge(row):
        return (cad.net(row),tuple(sorted(digest(partition(items[i['uuid']])) for i in row['items'])))
    fresh=cad.read(t.path(name).with_name('drc.json'))
    assert Counter(map(edge,witnesses))==Counter(edge(r) for r in fresh['unconnected_items'] if cad.select(r))
    result=[]
    for row in witnesses:
        net=cad.net(row)
        ends=[]
        for i in row['items']:
            obj=items[i['uuid']]
            group=partition(obj)
            ends.append(dict(witness=i,group_sha256=digest(group),pads=len(group),
                             in_window=group in local[net]))
        assert not all(end['in_window'] for end in ends)
        result.append(dict(net=net,endpoints=ends,open_groups_in_window=len(local[net])))
    assert len(result)==19
    return result

if __name__=='__main__':
    a,b=map(classify,('A','B'))
    assert a==b
    cad.write(cad.root/'section-groups.json',a)
