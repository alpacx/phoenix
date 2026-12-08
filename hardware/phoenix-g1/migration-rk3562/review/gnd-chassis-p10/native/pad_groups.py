from collections import defaultdict
import json
import sys
import pcbnew

def groups(path):
    board = pcbnew.LoadBoard(path)
    board.BuildConnectivity()
    connection = board.GetConnectivity()
    by_net = defaultdict(dict)
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            net = pad.GetNetname()
            if net:
                by_net[net][pad.m_Uuid.AsString()] = pad
    result = {}
    for net, pads in by_net.items():
        remaining = set(pads)
        sets = set()
        while remaining:
            key = min(remaining)
            members = {o.m_Uuid.AsString() for o in connection.GetConnectedItems(pads[key])}
            members = frozenset((members & pads.keys()) | {key})
            assert members <= remaining, (net, key)
            sets.add(tuple(sorted(members)))
            remaining -= members
        result[net] = sets
    return result

old, new = map(groups, sys.argv[1:3])
print(json.dumps({
    "nets_before_after": [len(old), len(new)],
    "changed": {net: {"before_only": sorted(old[net]-new[net]), "after_only": sorted(new[net]-old[net])}
                for net in sorted(old) if old[net] != new[net]},
}, indent=2))
