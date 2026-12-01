import sys
import pcbnew as p
from pathlib import Path
src,dst=map(Path,sys.argv[1:])
b=p.LoadBoard(str(src))
v=lambda xy:p.VECTOR2I(*(round(n*1e6) for n in xy))
remove={'48a239b7','4d30df45','68e80f93','7fd6844b','c0fe9ed4',
        'cd7aab4a','caaee878','708e156f','62eef437','15580e60','6a86cbbe'}
removed=[t for t in b.GetTracks() if t.m_Uuid.AsString()[:8] in remove]
assert len(removed)==len(remove)
for t in removed:b.Remove(t)
def route(n,w,ps,layer):
 for a,z in zip(ps,ps[1:]):
  t=p.PCB_TRACK(b);t.SetStart(v(a));t.SetEnd(v(z));t.SetWidth(round(w*1e6));t.SetLayer(layer);t.SetNetCode(b.GetNetcodeFromNetname(n));b.Add(t)
f=b.FindFootprintByReference('C481');f.SetPosition(v((60.0,3.15)))
b.FindFootprintByReference('C425').SetPosition(v((59.45,3.15)))
route('GND',.3,[(59.52,3.15),(59.52,2.8)],p.B_Cu)
route('+3V3_SYS',.3,[(60.4,3.7),(60.48,3.15)],p.B_Cu)
route('+3V3_SYS',.3,[(58.8,4.3),(59.1,4.0),(60.48,4.0),(60.48,4.8),(59.9,5.4)],p.B_Cu)
route('+3V3_SYS',.2,[(59.9,5.4),(59.1,5.4)],p.B_Cu)
route('+1V8_SYS',.2,[(59.55,4.275),(59.70,4.275),(60.35,4.925),(60.35,4.95)],p.F_Cu)
route('PMIC_VDC',.2,[(59.65,5.15),(59.65,5.05),(59.35,4.75)],p.F_Cu)
route('PMIC_VDC',.2,[(59.35,4.75),(58.98,4.95),(58.61,5.32),(58.0,5.32),(57.49,6.0)],p.B_Cu)
via=p.PCB_VIA(b);via.SetPosition(v((59.35,4.75)));via.SetWidth(450000);via.SetDrill(200000);via.SetViaType(p.VIATYPE_THROUGH);via.SetLayerPair(p.F_Cu,p.B_Cu);via.SetNetCode(b.GetNetcodeFromNetname('PMIC_VDC'));b.Add(via)
p.ZONE_FILLER(b).Fill(b.Zones())
p.SaveBoard(str(dst),b)
