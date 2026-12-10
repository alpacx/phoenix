"""Enumerate accessible physical islands, including copper connected to remote pads."""
from collections import defaultdict
import json
from pathlib import Path
import sys
import pcbnew as pcb

from coupon import NAME, WINDOW, key, inventory
from coupon_verify import counts

root=Path(sys.argv[1])
baseline=json.loads((root/'evidence.json').read_text())
opens=counts(json.loads((root/'fresh.json').read_text()))
nets=sorted(set(baseline['dedicated_pad_groups']) & opens.keys())
result={}
for stage in ('parent','launch'):
    board=pcb.LoadBoard(str((root if stage=='parent' else root/stage)/NAME))
    board.BuildConnectivity()
    local=inventory(board)
    conn=board.GetConnectivity()
    seen=set()
    groups=defaultdict(list)
    for pad in board.GetPads():
        net=pad.GetNetname()
        if net not in nets or key(pad) in seen:
            continue
        members={key(obj):obj for obj in conn.GetConnectedItems(pad)}
        members[key(pad)]=pad
        # These USB signal islands have no zone copper.
        assert not any(isinstance(obj,pcb.ZONE) for obj in members.values())
        pads=[obj for obj in members.values() if isinstance(obj,pcb.PAD)]
        seen.update(key(obj) for obj in pads)
        groups[net].append(dict(pads=sorted(obj.GetParentFootprint().GetReference()+'.'+obj.GetNumber() for obj in pads),
            local_objects=sorted(members.keys() & local.keys())))
    result[stage]={net:dict(open_items=opens[net],islands=sorted(rows,key=lambda g:g['pads']),
        islands_intersecting_window=sum(bool(g['local_objects']) for g in rows)) for net,rows in sorted(groups.items())}
    assert all(len(rows)-1==opens[net] for net,rows in groups.items())
print(json.dumps(dict(window_mm=WINDOW,stages=result),indent=2,sort_keys=True))
