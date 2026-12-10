"""Prepare the native fixed-copper screen with UART terminals and width cases."""
from pathlib import Path
import shutil
import sys


tools, scratch = map(Path, sys.argv[1:])
source = (tools / "screen_exp_sda_soc.py").read_text()
header = """root = Path(__file__).parent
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
emmc = q.GetNetname()
factory = sys.argv[2] == "nominal"
host_relief = ground_vias = ground_relief = fixed_only = False
mux = service = ground_ball = u3_first = cpu_enable = ldo = display = xtal = False
reset_ctrl = dir_cap = mux_aon = wifi_terminal = pmic_terminal = False
gpio_case = None
protected_ids = set()
assert sys.argv[2] in ("nominal", "diagnostic")
edge = b.GetBoardEdgesBoundingBox()
"""
footer = """data = run()
data['source_pad_uuid'] = q.m_Uuid.AsString()
data['source_xy_mm'] = [x / 1e6 for x in center]
data['net'] = q.GetNetname()
print(json.dumps(data, sort_keys=True), flush=True)
os._exit(0)
"""
start = source.index("root=Path(__file__)")
end = source.index("layers=[", start)
source = source[:start] + header + source[end:]
source = source[:source.index("d=run();")] + footer
source = source.replace(
    "front_termination=emmc=='SOC_EMMC_CLK' and '--front-termination' in sys.argv",
    "front_termination=False",
)
source = source.replace(
    "queue=[(0,pt) for pt in starts]",
    "starts=[pt for pt in starts if q.GetEffectiveShape(surface).Collide(v(pt),0)]\n"
    "    xmin,xmax,ymin,ymax=center[0],center[0],center[1],center[1]\n"
    "    queue=[(0,pt) for pt in starts]",
)
source = source.replace(
    "far=max(far,math.dist(at,center))",
    "far=max(far,math.dist(at,center))\n"
    "        xmin,xmax,ymin,ymax=min(xmin,at[0]),max(xmax,at[0]),min(ymin,at[1]),max(ymax,at[1])",
)
source = source.replace(
    "blockers=set();stuck=set()",
    "blockers=set();stuck=set()\n"
    "        if not (edge.GetLeft()+475000 <= at[0] <= edge.GetRight()-475000 and "
    "edge.GetTop()+475000 <= at[1] <= edge.GetBottom()-475000):blockers.add('board bounds')",
)
source = source.replace(
    "t.SetStart(v(at));t.SetEnd(v(end));sh=t.GetEffectiveShape(surface)",
    "margin=250000+t.GetWidth()/2\n"
    "            if not (edge.GetLeft()+margin <= end[0] <= edge.GetRight()-margin and "
    "edge.GetTop()+margin <= end[1] <= edge.GetBottom()-margin):continue\n"
    "            t.SetStart(v(at));t.SetEnd(v(end));sh=t.GetEffectiveShape(surface)",
)
source = source.replace("return dict(parent_sha256", "return dict(reachable_xy_nm=[xmin,ymin,xmax,ymax],parent_sha256")
source = source.replace("pin=f.GetReference()+'.'+q.GetNumber() if factory or display or xtal else 'U6.11' if mux_dir else 'U6.12' if mux else 'U1.L3' if gpio_case is not None else 'U4.31' if ldo else 'R1002.1' if cpu_enable else 'U1.AE15'", "pin=sys.argv[1]")
(scratch / "uart_fixed.py").write_text(source)
shutil.copyfile(tools / "pcb_bounds.py", scratch / "pcb_bounds.py")
