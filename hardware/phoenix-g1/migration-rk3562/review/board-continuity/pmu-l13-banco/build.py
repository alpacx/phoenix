"""Rebuild one routed stage directly on the official parent. Coordinates are in micrometres."""
import hashlib
import json
from pathlib import Path
import shutil
import pcbnew as k

W = Path('/work')
ROOT = W / 'hardware/phoenix-g1/migration-rk3562/review/board-continuity'
NAME = 'phy-joint.kicad_pcb'
recipe = json.loads((W / 'route.json').read_text())
src = ROOT / recipe['source'] / NAME
out = ROOT / recipe['stage']
assert src.parent != out and hashlib.sha256(src.read_bytes()).hexdigest() == recipe['sha256']
out.mkdir(exist_ok=True)
for f in ('phy-joint.kicad_pro', 'phy-joint.kicad_dru', 'fp-lib-table'):
    shutil.copyfile(src.parent/f, out/f)
b = k.LoadBoard(str(src))
layers = {'F': k.F_Cu, 'B': k.B_Cu, '2': k.In2_Cu, '3': k.In3_Cu, '1': k.In1_Cu, '4': k.In4_Cu}
tracks = {o.m_Uuid.AsString(): o for o in b.GetTracks()}
def pt(x,y):
    return k.VECTOR2I(round(x*1000),round(y*1000))
def identify(row):
    uid,net,kind,side,x,y,u,v,width,drill = row
    t = tracks[uid]
    assert not t.IsLocked() and t.GetNetname()==net
    assert t.GetStart()==pt(x,y) and t.GetEnd()==pt(u,v)
    if kind=='v':
        assert isinstance(t,k.PCB_VIA) and t.GetWidth(k.F_Cu)==round(width*1000) and t.GetDrillValue()==round(drill*1000)
    else:
        assert t.GetLayer()==layers[side] and t.GetWidth()==round(width*1000)
    return t
def endpoints(t,coords):
    x,y,u,v = coords
    if isinstance(t,k.PCB_VIA):
        assert (x,y)==(u,v)
        t.SetPosition(pt(x,y))
    else:
        assert (x,y)!=(u,v)
        t.SetStart(pt(x,y))
        t.SetEnd(pt(u,v))
for ref,delta in recipe['moves'].items():
    f = b.FindFootprintByReference(ref)
    assert f and not f.IsLocked()
    if ref in recipe.get('to_back', []):
        assert f.GetLayer() == k.F_Cu
        f.Flip(f.GetPosition(),k.FLIP_DIRECTION_TOP_BOTTOM)
        assert f.GetLayer() == k.B_Cu
    if ref in recipe['angles']:
        f.SetOrientationDegrees(recipe['angles'][ref])
    f.Move(pt(*delta))
for row in recipe['delete']:
    b.Delete(identify(row))
for old,coords in recipe['modify']:
    endpoints(identify(old),coords)
for row in recipe['add']:
    uid,net,kind,side,x,y,u,v,width,drill = row
    assert uid not in tracks
    if kind=='v':
        t = k.PCB_VIA(b)
        t.SetLayerPair(k.F_Cu,k.B_Cu)
        if side!='FB1234':
            t.Padstack().SetUnconnectedLayerMode(k.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
        t.SetDrill(round(drill*1000))
    else:
        t = k.PCB_TRACK(b)
        t.SetLayer(layers[side])
    t.SetWidth(round(width*1000))
    endpoints(t,(x,y,u,v))
    t.SetNet(b.FindNet(net))
    t.SetUuid(k.KIID(uid))
    b.Add(t)
    tracks[uid] = t
for prefix in recipe.get('unflash', []):
    t, = [t for uid,t in tracks.items() if uid.startswith(prefix)]
    assert isinstance(t,k.PCB_VIA) and not t.IsLocked()
    t.Padstack().SetUnconnectedLayerMode(k.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
assert k.SaveBoard(str(out/NAME),b)
print(out.name,hashlib.sha256((out/NAME).read_bytes()).hexdigest())
