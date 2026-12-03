"""Find the best point clearance on selected cross-sections of the local B.Cu corridor."""
import json
import sys
import pcbnew as pcb

board=pcb.LoadBoard(sys.argv[1])
layer=pcb.B_Cu
area=pcb.BOX2I(pcb.VECTOR2I(72500000,21200000),pcb.VECTOR2I(1800000,1500000))
obstacles=[]
for t in [*board.GetTracks(),*(q for f in board.GetFootprints() for q in f.Pads())]:
    if not t.IsOnLayer(layer) or not t.GetBoundingBox().Intersects(area) or t.GetNetname()=='CHASSIS':
        continue
    if isinstance(t,pcb.PAD) and not t.FlashLayer(layer):
        continue
    label=(f'{t.GetParentFootprint().GetReference()}.{t.GetNumber()}' if isinstance(t,pcb.PAD)
           else t.m_Uuid.AsString())
    obstacles.append((label,t.GetEffectiveShape(layer)))
test=pcb.PCB_VIA(board)
test.SetWidth(200000)
test.SetDrill(0)
rows=[]
for y in range(21650000,22200001,25000):
    best=(-1,None,[])
    for x in range(73250000,73550001,1000):
        test.SetPosition(pcb.VECTOR2I(x,y))
        shape=test.GetEffectiveShape(layer)
        def hits(gap):
            return [label for label,other in obstacles if shape.Collide(other,gap)]
        if hits(0):
            continue
        low,high=0,350000
        while low<high:
            mid=(low+high)//2
            if hits(mid):
                high=mid
            else:
                low=mid+1
        if low>best[0]:
            best=(low,x,hits(low))
    rows.append(dict(y_nm=y, best_clearance_nm=best[0],x_nm=best[1],nearest=best[2]))
print(json.dumps(rows,indent=2))
