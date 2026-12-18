"""Conservative copper-edge checks on the already reloaded diagnostic copy.
Distances to tracks, drilled pads and board drawing only. Does not qualify HDI."""
from n5 import *
from pathlib import Path
src=Path(__file__).resolve().parents[1]
p=src/'studio-hdi/phy-joint.kicad_pcb'
assert sha(p)==read(src/'verifica-hdi.json')['replay']
board=k.LoadBoard(str(p))
v=next(t for t in board.GetTracks()if uid(t)==via_id)
for l in L[-2:]:
 shape=v.GetEffectiveShape(l)
 tracks=[t for t in board.GetTracks()if t.IsOnLayer(l)and uid(t)!=via_id]
 for label,objects,limit in [
   ('via-GND',[x for x in tracks if type(x)==k.PCB_VIA and x.GetNetname()=='GND'],130000),
   ('via-other',[x for x in tracks if type(x)==k.PCB_VIA and x.GetNetname()!='GND'],240000),
   ('track-other',[x for x in tracks if type(x)==k.PCB_TRACK and x.GetNetname()!='GND'],152400),
   ('pad-other',[x for x in board.GetPads()if x.IsOnLayer(l)and x.GetNetname()!='GND'],0),
   ('edge',[x for x in board.GetDrawings()if x.GetLayer()==k.Edge_Cuts],350000)]:
  d,i=min((shape.GetClearance(x.GetEffectiveShape(k.Edge_Cuts if label=='edge'else l)),uid(x))for x in objects)
  print(board.GetLayerName(l),label,d,i)
  assert d>=limit
  if l==L[-1]and label=='track-other':assert i=='bded5af3-3225-4c00-bbc4-65f413d9eed6'and d>=200000
