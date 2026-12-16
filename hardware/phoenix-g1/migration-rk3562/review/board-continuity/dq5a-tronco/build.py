import pcbnew as k
from itertools import groupby
b=k.LoadBoard('/work/hardware/phoenix-g1/migration-rk3562/review/board-continuity/dm0a-giro-est/phy-joint.kicad_pcb')
def pt(x,y):return k.VECTOR2I(round(x*1e6),round(y*1e6))
for t in b.GetTracks():
 if t.m_Uuid.AsString().startswith("d7baf347"):t.Padstack().SetUnconnectedLayerMode(k.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
 if t.m_Uuid.AsString().startswith("4ec7bfb5"):t.SetWidth(450000);t.SetDrill(200000)
 for x,y,X,Y in [(29.21,3.82,29.42,3.82),(35.757,15.834,35.71,15.722),(34.201039,16.702227,34.209,16.534),(33.676,16.970862,33.673,16.796),(33.95954,16.096237,33.987,15.962),(33.517,15.5821,33.36,15.50),(33.2,14.85,33.2,14.85),(33.915426,15.153747,33.87,15.04),(35.104555,17.683033,35.01,17.74)]:
  if t.GetStart()==pt(x,y):t.SetStart(pt(X,Y))
  if t.GetEnd()==pt(x,y):t.SetEnd(pt(X,Y))
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("96bd7550"))
u=t.Duplicate();u.SetUuid(k.KIID(str(__import__("uuid").uuid5(__import__("uuid").NAMESPACE_URL,t.m_Uuid.AsString()))));u.SetStart(pt(33.65,15.355));t.SetEnd(u.GetStart());b.Add(u)
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("b19924cb"))
u=t.Duplicate();u.SetUuid(k.KIID(str(__import__("uuid").uuid5(__import__("uuid").NAMESPACE_URL,t.m_Uuid.AsString()))));u.SetStart(pt(33.47,16.205));t.SetEnd(u.GetStart());b.Add(u)
def add(t):t.SetNet(b.FindNet('LPDDR4_DQ5_A'));t.SetUuid(k.KIID(str(__import__("uuid").uuid5(__import__("uuid").NAMESPACE_URL,"dq5-104-"+str(len(b.GetTracks()))))));b.Add(t)
v=k.PCB_VIA(b);v.SetPosition(pt(30.08,19.26));v.SetWidth(450000);v.SetDrill(200000);add(v)
for l,g in groupby(open('/work/pr'),lambda s:int(s.split()[0])):
 p=[pt(*map(float,s.split()[1:3])) for s in g]
 a=p[0]
 for i,z in enumerate(p[1:],1):
  if i<len(p)-1 and z-p[i-1]==p[i+1]-z:continue
  t=k.PCB_TRACK(b);t.SetStart(a);t.SetEnd(z);t.SetWidth(76200);t.SetLayer([6,8,0,2][l]);add(t);a=z
for t in list(b.GetTracks()):
 if t.m_Uuid.AsString().startswith("d522eecc"):t.SetWidth(450000);t.SetDrill(200000)
 for x,y,X,Y in [(34.15,17.5,34.225,17.335),(33.673,16.796,33.674,16.779),(34.209,16.534,34.21,16.537)]:
  if t.GetStart()==pt(x,y):t.SetStart(pt(X,Y))
  if t.GetEnd()==pt(x,y):t.SetEnd(pt(X,Y))
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("398d9e3f"))
u=t.Duplicate();u.SetUuid(k.KIID("930b8745-a894-46be-b06e-d179c17f32ab"));u.SetStart(pt(34.623,17.09));t.SetEnd(u.GetStart());b.Add(u)
for t in list(b.GetTracks()):
 for x,y,X,Y in [(33.674,16.779,31.87,16.34),(31.821,17.004,31.821,17.004),(31.95,16.675,32.43,16.66),(31.848718,16.586467,31.31,16.66),(32.807174,16.202494,31.55,15.61),(32.8,17,31.08,16.32),(32.7,17.1,31.08,17.19),(32.7,17.3,31.48,17.52),(32.6,17.4,31.735,17.82),(32.6,17.5,31.91,18.18)]:
  if t.GetStart()==pt(x,y):t.SetStart(pt(X,Y))
  if t.GetEnd()==pt(x,y):t.SetEnd(pt(X,Y))
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("6b15f2ed"))
u=t.Duplicate();u.SetUuid(k.KIID("930b8745-a894-46be-b06e-d179c17f32ac"));u.SetStart(pt(33.07,15.57));t.SetEnd(u.GetStart());b.Add(u)
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("29610abf"));t.Padstack().SetUnconnectedLayerMode(k.UNCONNECTED_LAYER_MODE_REMOVE_ALL)
for t in list(b.GetTracks()):
 for x,y,X,Y in [(31.87,16.34,31.87,16.970862),(31.821,17.004,31.83,16.37),(31.115,18.095,31.028,18.00),(31.95,16.675,31.95,16.675),(32.43,16.66,32.45,16.35),(31.31,16.66,31.31,16.09)]:
  if t.GetStart()==pt(x,y):t.SetStart(pt(X,Y))
  if t.GetEnd()==pt(x,y):t.SetEnd(pt(X,Y))
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("a16b61a2"))
u=t.Duplicate();u.SetUuid(k.KIID("930b8745-a894-46be-b06e-d179c17f32ad"));u.SetStart(pt(31.29,16.44));t.SetEnd(u.GetStart());b.Add(u)
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("29610abf"));t.SetWidth(450000);t.SetDrill(200000)
for t in list(b.GetTracks()):
 for x,y,X,Y in [(31.87,16.970862,31.964,16.970862),(31.29,16.44,32.245,16.21),(33.627527,16.285047,33.38,16.185),(49.944517,9.260762,49.39,9.25),(49.723191,9.79667,49.10,9.85),(48.487388,10.994343,48.62,10.94),(48.238485,11.558119,48.46,11.59)]:
  if t.GetStart()==pt(x,y):t.SetStart(pt(X,Y))
  if t.GetEnd()==pt(x,y):t.SetEnd(pt(X,Y))
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("930b8745") and t.GetNetname()=="LPDDR4_DQ15_B")
u=t.Duplicate();u.SetUuid(k.KIID("930b8745-a894-46be-b06e-d179c17f32ae"));u.SetStart(pt(32.24,16.46));t.SetEnd(u.GetStart());b.Add(u)
for t in list(b.GetTracks()):
 if t.GetStart()==pt(33.47,16.205):t.SetStart(pt(33.44,16.30))
 if t.GetEnd()==pt(33.47,16.205):t.SetEnd(pt(33.44,16.30))
for t in list(b.GetTracks()):
 for x,y,X,Y in [(31.31,16.09,31.71,16.37),(32.45,16.35,32.06,16.40)]:
  if t.GetStart()==pt(x,y):t.SetStart(pt(X,Y))
  if t.GetEnd()==pt(x,y):t.SetEnd(pt(X,Y))
for key,X,Y,end in [('3de93f15',31.08,16.755,'af'),('a411afed',31.28,17.355,'b0'),('cfd1a510',34.15,17.7,'b1')]:
 t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith(key))
 u=t.Duplicate();u.SetUuid(k.KIID("930b8745-a894-46be-b06e-d179c17f32"+end));u.SetStart(pt(X,Y));t.SetEnd(u.GetStart());b.Add(u)
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("14a78141"))
t=next(t for t in b.GetTracks() if t.m_Uuid.AsString().startswith("9b6ca162"))
u=t.Duplicate();u.SetUuid(k.KIID("930b8745-a894-46be-b06e-d179c17f32c0"));u.SetStart(pt(32.45,16.35));t.SetEnd(u.GetStart());b.Add(u)
for t in b.GetTracks():
 if t.GetNetname()=='+3V3_IO' and t.GetLayer()==k.In2_Cu:
  if t.GetEnd()==pt(65.9,7.55):
   assert t.GetStart()==pt(61.8,9.65)
   t.SetStart(pt(65.7,9.65));t.SetEnd(pt(65.51,7.64))
  elif t.GetStart()==pt(65.9,7.55):t.SetStart(pt(65.51,7.64))
k.ZONE_FILLER(b).Fill(b.Zones())
k.SaveBoard('/work/hardware/phoenix-g1/migration-rk3562/review/board-continuity/dq5a-tronco/phy-joint.kicad_pcb',b)
from pathlib import Path
import json,hashlib
w=Path('/work')
root=w/'hardware/phoenix-g1/migration-rk3562/review/board-continuity'
p=root/'dm0a-giro-est/phy-joint.kicad_pcb'
q=root/'dq5a-tronco/phy-joint.kicad_pcb'
def body(text):
 tag='(uuid "8773cfbc-8c93-40f1-a28b-77f3bb2c35a0")'
 assert text.count(tag)==1
 k=text.index(tag)
 return text[text.rindex('\n\t(footprint',0,k):text.index('\n\t)',k)]
raw=q.read_text()
original,written=body(p.read_text()),body(raw)
restored=written.replace('(end 0.261252 0.734998)','(end 0.261252 0.734999)').replace('(start -0.261252 -0.734998)','(start -0.261252 -0.734999)')
if any(act[0:2]==['place','C1606'] for act in json.loads((w/'actions.json').read_text())):
 import re
 def omit_pos(f):
  return re.sub(r'\(at [^()]+\)', '(at position)', f, count=1)
 assert omit_pos(restored)==omit_pos(original)
else:assert restored==original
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
print(hashlib.sha256(q.read_bytes()).hexdigest())
