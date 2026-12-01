from pathlib import Path
import sys
import pcbnew as p

src, dst = map(Path, sys.argv[1:])
board = p.LoadBoard(str(src))
remove = {'33992f54','65232a07','f3fb31e9','f80f7854','2be3a9f2','192c435f','b77df7c5','eba79ef5','b5978ee9'}
old = [t for t in board.GetTracks() if t.m_Uuid.AsString()[:8] in remove]
assert len(old) == len(remove)
for t in old:board.Remove(t)
def pt(xy):return p.VECTOR2I(*(round(n * 1e6) for n in xy))
def route(net, width, coords, layer=p.F_Cu):
 for a,z in zip(coords,coords[1:]):
  t=p.PCB_TRACK(board);t.SetLayer(layer);t.SetStart(pt(a));t.SetEnd(pt(z));t.SetWidth(round(width*1e6));t.SetNetCode(board.GetNetcodeFromNetname(net));board.Add(t)
def via(net,xy):
 t=p.PCB_VIA(board);t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetPosition(pt(xy));t.SetWidth(450000);t.SetDrill(200000);t.SetNetCode(board.GetNetcodeFromNetname(net));board.Add(t)
for ref,xy,angle in [('C463',(60.65,14.20),-90),('R432',(59.10,11.02),180)]:
 f=board.FindFootprintByReference(ref);f.Flip(f.GetPosition(),p.FLIP_DIRECTION_LEFT_RIGHT);f.SetPosition(pt(xy));f.SetOrientationDegrees(angle);print(ref,[(q.GetNumber(),tuple(q.GetPosition())) for q in f.Pads()])
route('VCCIO_ACODEC',.20,[(60.7,12.85),(60.7,13.04),(60.81,13.15),(60.81,13.60),(60.69,13.72),(60.65,13.72)])
route('GND',.20,[(60.65,14.68),(60.5,14.83),(60.5,15.10)])
via('GND',(60.5,15.1))
route('GND',.3,[(60.32,12.1),(60.0,11.78),(60.0,10.0)],p.B_Cu)
route('DDR_FB',.20,[(60.35,12.85),(60.35,13.2),(60.25,13.325)])
via('DDR_FB',(60.25,13.325))
route('DDR_FB',.20,[(60.25,13.325),(59.90,12.975),(59.90,11.20),(59.925,11.02)],p.B_Cu)
route('GND',.20,[(58.275,11.02),(58.275,10.50),(58.775,10.0),(59.0,10.0)],p.B_Cu)
p.ZONE_FILLER(board).Fill(board.Zones())
p.SaveBoard(str(dst),board)
