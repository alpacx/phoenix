"""Measure the exact local CHASSIS pinch on loaded KiCad coupon copper."""
import json
import sys
import pcbnew as pcb

base,candidate=(pcb.LoadBoard(x) for x in sys.argv[1:3])
layer=pcb.B_Cu
base_ids={t.m_Uuid.AsString() for t in base.GetTracks()}
tracks=[t for t in candidate.GetTracks() if t.m_Uuid.AsString() not in base_ids]
assert all(t.GetNetname()=='CHASSIS' and t.GetLayer()==layer and t.GetWidth()==200000 for t in tracks)
obstacles=[]
for t in [*candidate.GetTracks(),*(q for f in candidate.GetFootprints() for q in f.Pads())]:
    if not t.IsOnLayer(layer) or t.GetNetname()=='CHASSIS':
        continue
    if isinstance(t,pcb.PAD) and not t.FlashLayer(layer):
        continue
    label=(f'{t.GetParentFootprint().GetReference()}.{t.GetNumber()}' if isinstance(t,pcb.PAD)
           else t.m_Uuid.AsString())
    obstacles.append((label,t))
rows=[]
for track in tracks:
    shape=track.GetEffectiveShape(layer)
    bbox=track.GetBoundingBox()
    bbox.Inflate(230000)
    for label,item in obstacles:
        if not bbox.Intersects(item.GetBoundingBox()):
            continue
        obstacle=item.GetEffectiveShape(layer)
        if not shape.Collide(obstacle,230000):
            continue
        low,high=0,230000
        while low<high:
            mid=(low+high)//2
            if shape.Collide(obstacle,mid):
                high=mid
            else:
                low=mid+1
        rows.append(dict(object=label,net=item.GetNetname(),uuid=item.m_Uuid.AsString(),
                         gap_mm=low/1e6,start_nm=tuple(track.GetStart()),end_nm=tuple(track.GetEnd())))
print(json.dumps(sorted(rows,key=lambda row:row['gap_mm']),indent=2))
