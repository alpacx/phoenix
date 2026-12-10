"""Compare complete physical pad partitions on the replayed STORAGE controls."""
import json

from replay import load, read, root, sha, signatures, source, uid


def groups(path):
    board = load(path)
    conn = board.GetConnectivity()
    pending = {uid(p): p for fp in board.GetFootprints() for p in fp.Pads()}
    partitions = set()
    while pending:
        key, pad = pending.popitem()
        group = {key}
        for item in conn.GetConnectedItems(pad):
            key = uid(item)
            if key in pending:
                pending.pop(key)
                group.add(key)
        partitions.add(tuple(sorted(group)))
    return partitions


fresh = read(root / 'fresh.json')
baseline = signatures(fresh)
cases = (
    ('south-inset', source, fresh),
    ('south-inset-usb', root / 'usb' / source.name, read(root / 'usb/drc.json')),
)
result = {}
for name, parent, parent_drc in cases:
    candidate = root / name / source.name
    drc = read(candidate.with_name('drc.json'))
    before, after = groups(parent), groups(candidate)
    old_drc, new_drc = signatures(parent_drc), signatures(drc)
    assert before == after and old_drc == new_drc == baseline
    result[name] = {
        'candidate_sha256': sha(candidate), 'reference_sha256': sha(parent),
        'physical_pad_groups': len(after), 'multi_pad_groups': sum(len(g) > 1 for g in after),
        'lost_groups': len(before - after), 'new_groups': len(after - before),
        'drc_signatures': sum(new_drc.values()), 'opens': len(drc['unconnected_items']),
    }
print(json.dumps(result, indent=2, sort_keys=True))
