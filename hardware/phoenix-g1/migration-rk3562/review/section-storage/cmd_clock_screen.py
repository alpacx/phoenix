"""Prepare the historical fixed-copper escape screen for the pinned STORAGE parent."""
from pathlib import Path
import shutil
import sys

project, scratch = map(Path, sys.argv[1:])
tools = project / 'hardware/phoenix-g1/tools'
source = (tools / 'screen_exp_sda_soc.py').read_text()
start = source.index('root=Path(__file__)')
end = source.index('layers=[', start)
source = source[:start] + '''
root = Path(__file__).parent
cp = json.loads((root / 'hardware/phoenix-g1/migration-rk3562/experiments/'
                 'phy-power-parallel/layout-c1612-r1503.json').read_text())
src = root / 'phy-joint.kicad_pcb'
assert hashlib.sha256(src.read_bytes()).hexdigest() == cp['sha256']
ref, number = sys.argv[1].split('.')
b = p.LoadBoard(str(src))
f = b.FindFootprintByReference(ref)
q = f.FindPadByNumber(number)
center = tuple(q.GetPosition())
v = lambda xy: p.VECTOR2I(*xy)
emmc = factory = q.GetNetname()
host_relief = ground_vias = ground_relief = fixed_only = False
mux = service = ground_ball = u3_first = cpu_enable = ldo = display = xtal = False
reset_ctrl = dir_cap = mux_aon = wifi_terminal = pmic_terminal = False
gpio_case = None
protected_ids = set()
''' + source[end:]
source = source[:source.index('d=run();')] + '''
data = run()
data['source_pad_uuid'] = q.m_Uuid.AsString()
data['source_xy_mm'] = [x / 1e6 for x in center]
data['net'] = q.GetNetname()
print(json.dumps(data, sort_keys=True), flush=True)
os._exit(0)
'''
(scratch / 'cmd_clock_fixed.py').write_text(source)
shutil.copyfile(tools / 'pcb_bounds.py', scratch / 'pcb_bounds.py')
