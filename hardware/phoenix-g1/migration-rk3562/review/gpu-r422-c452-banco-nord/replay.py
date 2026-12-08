"""Run native KiCad replay on an archived private fixture, without changing its parent."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

LAYOUT = Path('hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel')
BASE = 'eth-cfg-ext-lcsc'
EXPECTED = {
    'east': ('f7c9f422a486380971b5068089eb8fe9d8c3ede4a43a3e89d807debc45d93cb0', 5),
    'west': ('a7dfac300b623d1bfda38b7a982eabd042417edad67fa39630cb825396e03c3c', 7),
}


def run_drc(directory, refill=False):
    flags = ['--refill-zones', '--save-board'] if refill else []
    output = 'refill-drc.json' if refill else 'drc.json'
    subprocess.run(['kicad-cli', 'pcb', 'drc', *flags, '--format', 'json',
                    '-o', str(directory / output), str(directory / 'phy-joint.kicad_pcb')],
                   check=True)


def replay(tree):
    here = Path(__file__).resolve().parent
    layout = tree / LAYOUT
    runs = layout / 'runs'
    selector = layout.parent / 'usb-current-selector'
    tools = selector.parents[2] / 'tools'
    subprocess.run([sys.executable, '-B', str(tools / 'test_drc_regression.py')], check=True)

    table = selector / 'fp-lib-table'
    # Rewrite the historical host prefix only in the private fixture.
    table.write_text(re.sub(r'/Users/[^/]+/Documents/Phoenix/hardware/',
                            str(tree / 'hardware') + '/', table.read_text()))
    control = runs / 'gpu-nord-control'
    shutil.copytree(runs / BASE, control)
    run_drc(control, refill=True)
    run_drc(control)

    verification = {}
    manifest = json.loads((layout / ('layout-' + BASE + '.json')).read_text())
    for name, (digest, expected_new_drc) in EXPECTED.items():
        subprocess.run([sys.executable, str(here / 'route.py'), str(tree), name], check=True)
        directory = runs / ('gpu-nord-' + name)
        run_drc(directory, refill=True)
        run_drc(directory)
        result = json.loads(subprocess.check_output(
            [sys.executable, str(here / 'audit.py'), str(tree), name], text=True))
        assert result['candidate_sha256'] == digest
        assert result['drc_preserved'] == 121 and len(result['new_drc']) == expected_new_drc
        assert not result['physical_isolation'] and not result['lost_drc']
        assert result['packing']['separable_example'] is None
        checkpoint = layout / ('layout-gpu-nord-' + name + '.json')
        candidate = dict(manifest, board=str((directory / 'phy-joint.kicad_pcb').relative_to(layout)),
                         sha256=digest, remaining_minimum_joins=288,
                         verified_pairs=manifest['verified_pairs'] + result['new_connections'])
        checkpoint.write_text(json.dumps(candidate))
        usb = directory / 'usb.json'
        subprocess.run([sys.executable, str(selector / 'verify_layout_delta.py'), str(checkpoint),
                        '--output', str(usb)], check=True)
        usb_result = json.loads(usb.read_text())
        result['usb'] = {key: usb_result[key] for key in ('validated_layout_pairs',
                         'validated_selector_pairs', 'remaining_minimum_joins', 'introduced_drc')}
        verification[name] = result

    # Both poses remove the exact same dedicated southern copper.
    assert verification['east']['delta']['removed'] == verification['west']['delta']['removed']
    removed = verification['east']['delta'].pop('removed')
    del verification['west']['delta']['removed']
    return {'parent_commit': '8894f646dd60b08faecc04e5af59b19eda833a2b',
            'removed_south': removed, 'poses': verification, 'eligible_net_closures': 0}


if __name__ == '__main__':
    fixture = Path(sys.argv[1]).resolve()
    target = Path(sys.argv[2])
    target.write_text(json.dumps(replay(fixture), indent=2) + '\n')
