"""Private HDI coupon on a duplicate of 4L. Never opens a shared PCB for writing."""
from prova4k import *
root=Path(__file__).resolve().parents[1]
p4=root.parent/'phase4l-87'
parent=p4/'pulito'/pcb.name
assert sha(parent)=='2a5c53a33a4a930a0797dc812887ef4fafe25f8e2410fe0718c4e24f81dd86f8'
assert k.GetBuildVersion()=='10.0.7'
replay4g.u=root
via_id=str(uuid5(NAMESPACE_URL,'phoenix/rk3562/5a/N5'))
def micro(board,xy):
 v=k.PCB_VIA(board)
 v.SetViaType(k.VIATYPE_MICROVIA);v.SetLayerPair(L[4],L[5])
 v.SetWidth(300000);v.SetDrill(100000);v.SetPosition(k.VECTOR2I(*xy))
 v.SetNet(board.FindNet('GND'))
 v.SetFillingMode(k.FILLING_MODE_FILLED);v.SetCappingMode(k.CAPPING_MODE_CAPPED)
 v.SetBackTentingMode(k.TENTING_MODE_TENTED)
 board.Add(v)
 return v
def apply_copy5(path,xy,refill=True):
 assert root in path.resolve().parents and sha(path)==sha(parent)
 board=k.LoadBoard(str(path))
 v=micro(board,xy)
 temp=path.with_name('micro.kicad_pcb')
 k.SaveBoard(str(temp),board)
 text=path.read_text()
 rec=replay4g.records(temp.read_text())[uid(v)].replace(uid(v),via_id)
 last=text.rindex(')')
 path.write_text(text[:last]+rec+text[last:])
 if refill:replay4g.fill(path)
 return rec
def inspect5(path):
 board=k.LoadBoard(str(path));board.BuildConnectivity()
 v=next(t for t in board.GetTracks()if uid(t)==via_id)
 pad=board.FindFootprintByReference('U8001').FindPadByNumber('N5')
 assert uid(v)==via_id and v.GetViaType()==k.VIATYPE_MICROVIA
 assert v.GetDrillValue()==100000 and all(v.GetWidth(l)==300000 for l in L[4:])
 assert v.GetFillingMode()==k.FILLING_MODE_FILLED and v.GetCappingMode()==k.CAPPING_MODE_CAPPED
 assert v.GetBackTentingMode()==k.TENTING_MODE_TENTED
 assert v.GetNetname()==pad.GetNetname()=='GND'
 assert pad.GetSolderMaskExpansion(k.B_Mask)==0 and tuple(pad.GetSize())==(250000,250000)
 contacts=[i for i,l in enumerate(L)if board.GetConnectivity().IsConnectedOnLayer(v,l)]
 active=[i for i,l in enumerate(L)if v.IsOnLayer(l)]
 group={uid(r)for r in board.GetConnectivity().GetConnectedItems(pad)}
 return dict(position=list(v.GetPosition()),pad=list(pad.GetPosition()),active=active,contacts=contacts,pad_connected=via_id in group,group=len(group))
def study():
 with tempfile.TemporaryDirectory(dir=root)as td:
  rt=Path(td)
  for sub in ('experiments','kicad'):(rt/sub).symlink_to(m/sub,target_is_directory=True)
  orig=scratch(rt,'ref');shutil.copyfile(parent,orig)
  baseline=drc(orig)
  for tag,xy in [('test',(36776581,6210238)),('replay',(36760581,6225238))]:
   file=scratch(rt,tag);shutil.copyfile(parent,file)
   rec=apply_copy5(file,xy);raw=drc(file)
   print(tag,rec,inspect5(file),stats(baseline)-stats(raw),flush=True)
   plus=signs(raw)-signs(baseline)
   print([r for r in raw['violations']if any(it['uuid']==via_id for it in r['items'])][:3],list(plus)[:3],flush=True)
if __name__=='__main__':study()
