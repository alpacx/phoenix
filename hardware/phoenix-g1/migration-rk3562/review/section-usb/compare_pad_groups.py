"""Compare pad connectivity after reload on the parent and replayed copies."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import pcbnew


def pad_groups(path):
    board = pcbnew.LoadBoard(str(path))
    board.BuildConnectivity()
    connectivity = board.GetConnectivity()
    pads = {
        pad.m_Uuid.AsString(): (pad, f'{footprint.GetReference()}.{pad.GetNumber()}')
        for footprint in board.GetFootprints()
        for pad in footprint.Pads()
        if pad.GetNetCode() > 0
    }

    groups = defaultdict(list)
    visited = set()
    for uuid, (pad, _) in pads.items():
        if uuid in visited:
            continue
        members = {uuid}
        members.update(
            item.m_Uuid.AsString()
            for item in connectivity.GetConnectedItems(pad)
            if isinstance(item, pcbnew.PAD)
        )
        assert not members & visited, sorted(members & visited)
        assert all(pads[member][0].GetNetname() == pad.GetNetname() for member in members)
        visited.update(members)
        groups[pad.GetNetname()].append(tuple(sorted((pads[key][1], key) for key in members)))
    return {net: set(islands) for net, islands in groups.items()}


def compare(parent, candidate):
    changes = {}
    for net in sorted(parent.keys() | candidate.keys()):
        before = parent.get(net, set())
        after = candidate.get(net, set())
        if before == after:
            continue
        old_pads = {pad for group in before for pad in group}
        new_pads = {pad for group in after for pad in group}
        common = old_pads & new_pads
        common_before = {frozenset(group) & common for group in before} - {frozenset()}
        common_after = {frozenset(group) & common for group in after} - {frozenset()}
        changes[net] = {
            'parent_group_count': len(before),
            'candidate_group_count': len(after),
            'added_pads': sorted(new_pads - old_pads),
            'removed_pads': sorted(old_pads - new_pads),
            'common_pad_partition_preserved': common_before == common_after,
        }
    return changes


root = Path(sys.argv[1])
board_name = 'phy-joint.kicad_pcb'
parent = pad_groups(root / board_name)
result = {
    'parent_nets': len(parent),
    'parent_pad_groups': sum(map(len, parent.values())),
    'parent_pad_count': sum(len(island) for islands in parent.values() for island in islands),
    'changed_groups': {
        name: compare(parent, pad_groups(root / name / board_name))
        for name in ('refill', 'selector')
    },
}
print(json.dumps(result, indent=2, sort_keys=True))
