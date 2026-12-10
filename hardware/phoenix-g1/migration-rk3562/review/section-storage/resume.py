"""Private C8001 placement coupons. Run with the parent project replay assets."""
from collections import Counter
import json
import shutil
import sys

import pcbnew as pcb

# replay.py uses the same scratch-root argument and provides the parent checks.
import replay as base

poses = {
    'rotate-north': (30.10, 13.15, 90),
    'rotate-south': (30.10, 13.85, 270),
    'rotate-west': (29.80, 13.55, 0),
    'south-return': (30.40, 13.65, 180),
    'south-inset': (30.425, 13.575, 180),
    'east-return': (30.30, 13.50, 0),
}
board_name = base.source.name


def prepare():
    for name, (x, y, angle) in poses.items():
        directory = base.root / name
        directory.mkdir()
        for filename in ('fp-lib-table', 'phy-joint.kicad_pro', 'phy-joint.kicad_dru'):
            shutil.copyfile(base.root / filename, directory / filename)
        board = base.load(base.source)
        cap = board.FindFootprintByReference('C8001')
        stub = next(item for item in board.GetTracks() if base.uid(item) == base.stub_id)

        def state():
            return {
                'footprint': base.uid(cap), 'center': base.xy(cap.GetPosition()),
                'side': board.GetLayerName(cap.GetLayer()),
                'orientation': cap.GetOrientationDegrees(),
                'pads': [base.geometry(board, cap.FindPadByNumber(n)) for n in ('1', '2')],
                'ground_stub': base.geometry(board, stub),
            }

        before = state()
        cap.SetOrientationDegrees(angle)
        cap.SetPosition(base.point(x, y))
        stub.SetStart(cap.FindPadByNumber('2').GetPosition())
        base.write(directory / 'placement.json', {'before': before, 'after': state()})
        pcb.SaveBoard(str(directory / board_name), board)


def combine(name):
    directory = base.root / (name + '-usb')
    directory.mkdir()
    usb = base.root / 'usb'
    for filename in ('fp-lib-table', 'phy-joint.kicad_pro', 'phy-joint.kicad_dru'):
        shutil.copyfile(usb / filename, directory / filename)
    base.write_combined_layout(base.source, base.root / name / board_name,
                               usb / board_name, directory / board_name)


def verify():
    fresh = base.read(base.root / 'fresh.json')
    assert base.signatures(fresh) == base.signatures(base.read(base.root / 'drc.json'))
    assert sum(base.signatures(fresh).values()) == 121
    manifest = base.read(base.layout / 'layout-c1612-r1503.json')
    assert base.sha(base.source) == manifest['sha256']
    pairs = manifest['verified_pairs']
    assert len(pairs) == 921
    assert len(fresh['unconnected_items']) == 287
    assert sum(base.select(row) for row in fresh['unconnected_items']) == 19
    parent_board = base.load(base.source)
    returns = [('C8001.2', 'U8001.' + p.GetNumber())
               for p in parent_board.FindFootprintByReference('U8001').Pads()
               if p.GetNetname() == 'GND']
    vcc = [('U8001.E6', endpoint) for endpoint in
           ('C8007.1', 'C8008.1', 'C8009.1', 'R8007.2', 'U8001.F5', 'U8001.J10', 'U8001.K9')]
    vccq = [('C8003.1', endpoint) for endpoint in ('U8001.M4', 'U8001.N4', 'U8001.P3', 'U8001.P5')]
    results = {}
    for name in (*poses, 'south-return-usb', 'south-inset-usb'):
        combined = name.endswith('-usb')
        directory = base.root / name
        candidate = directory / board_name
        parent = base.root / 'usb' / board_name if combined else base.source
        report = base.read(directory / 'drc.json')
        current = base.signatures(report)
        baseline = base.signatures(fresh)
        board = base.load(candidate)
        before, after = (base.records(path.read_text()) for path in (parent, candidate))
        assert before.keys() == after.keys()
        changed = sorted(key for key in before if before[key] != after[key])
        assert changed == sorted((base.capacitor_id, base.stub_id)), (name, changed)
        record = {
            'changed_uuids': changed, 'sha256': base.sha(candidate),
            'new_DRC': sorted((current - baseline).elements()),
            'removed_DRC': sorted((baseline - current).elements()),
            'opens': len(report['unconnected_items']),
            'storage_opens': sum(base.select(row) for row in report['unconnected_items']),
            'open_counts_equal': Counter(map(base.net, fresh['unconnected_items'])) ==
                                 Counter(map(base.net, report['unconnected_items'])),
            'prior_pairs': base.retained(board, pairs),
            'vcc_pairs': base.retained(board, vcc),
            'vccq_pairs': base.retained(board, vccq),
            'reset': base.retained(board, [('U8001.K5', 'R8003.2')]),
            'capacitor_returns': sorted(pair for pair in returns if base.retained(board, [pair])),
            'ground_planes_equal': base.plane(board) == base.plane(base.load(parent)),
        }
        if combined:
            base.check_connectivity(board, pairs)
            record['usb_pairs'] = 4
        else:
            record['placement'] = base.read(directory / 'placement.json')
        if name in ('south-inset', 'south-inset-usb'):
            assert current == baseline and record['open_counts_equal']
            assert record['ground_planes_equal'] and record['storage_opens'] == 19
            assert record['prior_pairs'] == 921 and record['reset'] == 1
            assert record['vcc_pairs'] == 7 and record['vccq_pairs'] == 4
            assert len(record['capacitor_returns']) == 8
        results[name] = record
    print(json.dumps(results, indent=2, sort_keys=True))


if sys.argv[1] == 'combine':
    combine(sys.argv[3])
else:
    {'prepare': prepare, 'verify': verify}[sys.argv[1]]()
