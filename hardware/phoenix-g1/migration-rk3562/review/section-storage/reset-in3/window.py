"""Which physical groups can possibly be joined with new copper confined to the box?"""
from collections import defaultdict
import sys

import pcbnew as pcb

import access as exp
import coupon
import replay as cad

def classify(name):
    board=cad.load(exp.path(name))
    drc=cad.read(cad.root/'drc.json') # stable parent ratsnest witnesses
    opens=[v for v in drc['unconnected_items'] if cad.select(v)]
    nets={cad.net(v) for v in opens}
    items=[t for t in board.GetTracks()]
    pads=[p for f in board.GetFootprints() for p in f.Pads()]
    ids={cad.uid(item):item for item in items+pads}
    conn=board.GetConnectivity()
    def members(item):
        group={cad.uid(i) for i in conn.GetConnectedItems(item) if isinstance(i,pcb.PAD)}
        if isinstance(item,pcb.PAD):
            group.add(cad.uid(item))
        return sorted(group)
    x,y,x2,y2=exp.window
    box=pcb.BOX2I(cad.point(x,y),cad.point(x2-x,y2-y))
    local=defaultdict(set)
    # Bounding boxes on every copper layer intentionally overestimate access.
    for item in items+pads:
        if item.GetNetname() in nets and item.GetBoundingBox().Intersects(box):
            local[item.GetNetname()].update(members(item))
    # This also excludes an unlisted pairing of islands on a net with multiple
    # ratsnest edges, even if those islands are not adjacent in the DRC tree.
    for net,accessible in local.items():
        partitions={tuple(members(ids[k])) for k in accessible}
        assert len(partitions)<=1,net
    rows=[]
    for row in opens:
        net=cad.net(row)
        ends=[]
        for endpoint in row['items']:
            group=members(ids[endpoint['uuid']])
            ends.append({'drc':endpoint,'pads':len(group),'touches_window_upper_bound':
                         bool(set(group)&local[net])})
        assert len(ends)==2 and not all(e['touches_window_upper_bound'] for e in ends)
        rows.append(dict(net=net,endpoints=ends))
    # Both GND planes are in the main ground island; the three open eMMC pads are singletons.
    for pin in ('C4','N2','N5'):
        land=cad.pad(board,'U8001.'+pin)
        assert members(land)==[cad.uid(land)] and not land.GetBoundingBox().Intersects(box)
    cad.write(exp.path(name).with_name('window.json'),rows)
if __name__=='__main__':
    classify(sys.argv[3])
