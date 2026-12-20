"""Reapply one reviewed net-by-net edit to a copy of the registered board."""
import hashlib, json, shutil
import pcbnew as k
from uuid import uuid5,NAMESPACE_URL
from pathlib import Path
w=Path('/work');root=w/'hardware/phoenix-g1/migration-rk3562/review/board-continuity'
recipe=json.loads((w/'route.json').read_text())
p=root/recipe['source']/'phy-joint.kicad_pcb'
assert hashlib.sha256(p.read_bytes()).hexdigest()==recipe['sha256']
q=root/recipe['stage']/p.name
assert p!=q
q.parent.mkdir(exist_ok=True)
for nm in ['fp-lib-table','phy-joint.kicad_dru','phy-joint.kicad_pro']:
 shutil.copyfile(p.parent/nm,q.parent/nm)
b=k.LoadBoard(str(p))
def pt(p):return k.VECTOR2I(*(round(n*1000) for n in p))
def add(o,tag,n):
 o.SetUuid(k.KIID(str(uuid5(NAMESPACE_URL,'phoenix/rk3562/'+recipe['stage']+'/'+tag))))
 o.SetNet(b.FindNet(n));b.Add(o)
def lookup(key,n):
 o=ids[key]
 assert not o.IsLocked() and o.GetNetname()==n
 return o
items=list(b.GetTracks())
ids={t.m_Uuid.AsString():t for t in items}
layers=[k.F_Cu,k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu,k.B_Cu]
for i,(act,*args) in enumerate(json.loads((w/'actions.json').read_text())):
 tag=str(i)
 if act=="ends":
  key,n,x,y=args
  obj=lookup(key,n);assert not isinstance(obj,k.PCB_VIA)
  obj.SetStart(pt(x));obj.SetEnd(pt(y))
 elif act=='functional':
  key,n,ls=args
  o=lookup(key,n);assert isinstance(o,k.PCB_VIA)
  o.Padstack().SetUnconnectedLayerMode(k.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END if 0 in ls and 5 in ls else k.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
 elif act=='move':
  key,n,xy=args
  o=lookup(key,n);assert isinstance(o,k.PCB_VIA)
  o.SetPosition(pt(xy))
 elif act=='place':
  ref,x,y,ang=args
  f=b.FindFootprintByReference(ref)
  assert f and not f.IsLocked()
  if ang!=None:f.SetOrientationDegrees(ang)
  f.SetPosition(pt((x,y)))
 elif act=='via':
  n,xy,ls,diam,drill=args
  t=k.PCB_VIA(b);t.SetViaType(k.VIATYPE_THROUGH)
  t.SetPosition(pt(xy));t.SetWidth(round(diam*1000));t.SetDrill(round(drill*1000))
  t.SetLayerPair(k.F_Cu,k.B_Cu)
  if len(ls)<len(layers):
   mode=k.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END if 0 in ls and 5 in ls else k.UNCONNECTED_LAYER_MODE_REMOVE_ALL
   t.Padstack().SetUnconnectedLayerMode(mode)
  add(t,tag,n)
 elif act=='track':
  n,l,width,points=args
  for m,(a,z) in enumerate(zip(points,points[1:])):
   t=k.PCB_TRACK(b);t.SetLayer(layers[l]);t.SetStart(pt(a));t.SetEnd(pt(z))
   t.SetWidth(round(width*1000));add(t,tag+'/'+str(m),n)
 else:raise ValueError(act)
b.BuildConnectivity();k.ZONE_FILLER(b).Fill(b.Zones())
assert k.SaveBoard(str(q),b)
# Keep the original silkscreen endpoints. At -167.4 degrees the KiCad
# round trip alone otherwise displaces these two points by one nanometre.
def body(text):
 tag='(uuid "8773cfbc-8c93-40f1-a28b-77f3bb2c35a0")'
 assert text.count(tag)==1
 k=text.index(tag)
 return text[text.rindex('\n\t(footprint',0,k):text.index('\n\t)',k)]
raw=q.read_text()
original,written=body(p.read_text()),body(raw)
restored=written.replace('(end 0.261252 0.734998)','(end 0.261252 0.734999)').replace('(start -0.261252 -0.734998)','(start -0.261252 -0.734999)')
assert restored==original
q.write_text(raw.replace(written,restored))
# Keep the two original F.SilkS points on the tilted 0402 capacitor.
# Saving the adopted parent in KiCad increments the local y ordinates by 1 nm.
def preserve_0402(text):
 def land(src):
  tag='(uuid "54e663b8-ef1e-4533-b18b-0836d533e3f6")'
  assert src.count(tag)==1
  i=src.index(tag)
  return src[src.rindex('\n\t(footprint',0,i):src.index('\n\t)',i)]
 original=land(p.read_text())
 saved=land(text)
 corrected=saved.replace('(end 0.107836 -0.360002)','(end 0.107836 -0.360001)').replace('(start -0.107836 0.360002)','(start -0.107836 0.360001)')
 assert corrected==original
 return text.replace(saved,corrected)
q.write_text(preserve_0402(q.read_text()))
# Normalise 1 nm Fab polygon rounding on the two unchanged tilted parts.
text=q.read_text()
for i,original,rounded in [
('385edb05-0f8f-40af-ba02-e779422e85eb',
 '(xy 0.500001 -0.249999) (xy 0.500001 0.25) (xy -0.500001 0.249999) (xy -0.500001 -0.25)',
 '(xy 0.500001 -0.249999) (xy 0.500002 0.25) (xy -0.500001 0.249999) (xy -0.500002 -0.25)'),
('f6e1db3f-4c12-45b7-8503-5032c911e06f',
 '(xy 0.524999 0.27) (xy -0.525 0.27) (xy -0.524999 -0.27) (xy 0.525 -0.27)',
 '(xy 0.524998 0.27) (xy -0.525 0.27) (xy -0.524998 -0.27) (xy 0.525 -0.27)')]:
 def block(s):
  j=s.index('(uuid "'+i+'")')
  return s[s.rindex('\n\t(footprint',0,j):s.index('\n\t)',j)]
 raw=block(text)
 before=block(p.read_text())
 assert raw.count(rounded)==1 and raw.replace(rounded,original)==before
 text=text.replace(raw,before)
q.write_text(text)
print('final',hashlib.sha256(q.read_bytes()).hexdigest())
