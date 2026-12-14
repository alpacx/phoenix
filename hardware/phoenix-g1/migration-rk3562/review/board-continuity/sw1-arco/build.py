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
import math
def pt(x,y):return k.VECTOR2I(x*1000,y*1000)
def uid(obj):
    return obj.m_Uuid.AsString()

def islands(board):
    conn = board.GetConnectivity()
    seen = set()
    groups = set()
    for pad in board.GetPads():
        if not pad.GetNetCode() or uid(pad) in seen:
            continue
        members = frozenset({uid(pad)} | {uid(o) for o in conn.GetConnectedItems(pad) if isinstance(o, pcb.PAD)})
        assert not members & seen
        groups.add(members)
        seen.update(members)
    return groups

pcb=k
b.BuildConnectivity()
before=islands(b)
for o in list(b.GetTracks()):
 if o.GetNetname()=="+3V3_SYS" and tuple(o.GetStart())==(55850000,9560000):
  b.Delete(o);continue
 for get,setter in [(o.GetStart,o.SetStart),(o.GetEnd,o.SetEnd)]:
  a=tuple(i//1000 for i in get())
  m={'EXP_GPIO0':{(55690,10020):(56200,10550)},'+3V3_SYS':{(55650,9550):(55010,9500),(55650,10800):(55010,10800),(55850,9700):(55650,9500),(55850,9560):(55650,9500)},'RESET_N':{(55930,9700):(56270,9700),(55930,10980):(56270,10980)},'VCCA_1V8':{(55330,11080):(55190,11080)}}.get(o.GetNetname(),{})
  if o.GetNetname()=="+3V3_SYS":m[(56520,10660)]=(56920,10660)
  if o.GetNetname()=="GND":m={(57480,10660):(57880,10660),(57330,10800):(57780,10800)}
  if a in m:setter(pt(*m[a]))
t=k.PCB_TRACK(b);t.SetLayer(k.F_Cu);t.SetWidth(200000);t.SetStart(pt(56140,10050));t.SetEnd(pt(55750,10185));t.SetNet(b.FindNet("PMIC_SW1"));t.SetUuid(k.KIID("abcde003-1234-4556-8789-012345678902"));b.Add(t)

t2=k.PCB_TRACK(b);t2.SetLayer(k.F_Cu);t2.SetWidth(200000);t2.SetStart(t.GetEnd());t2.SetEnd(pt(55700,10190));t2.SetNet(t.GetNet());t2.SetUuid(k.KIID("abcde003-1234-4556-8789-012345678903"));b.Add(t2)
v=k.PCB_VIA(b)
v.SetPosition(pt(55700,10190))
v.SetWidth(450000)
v.SetDrill(200000)
v.SetLayerPair(k.F_Cu,k.B_Cu)
v.SetNet(b.FindNet('PMIC_SW1'))
v.SetUuid(k.KIID('abcde003-1234-4556-8789-012345678901'))
b.Add(v)
import uuid
for o in list(b.GetTracks()):
 n=o.GetNetname()
 x,y=tuple(i//1000 for i in o.GetStart())
 mid={(55570,8350):[(55050,9740),(55050,10500)],(51780,14470):[(55100,11150),(55400,10790),(55680,10735),(55950,10685),(56120,10545),(56240,10340),(56300,9950)],(53000,12600):[(54600,11000),(55100,10030),(55800,9330)]}.get((x,y))
 if mid and n in ("VCCA_1V8",'EXP_SPI_CLK','EXP_SPI_CS0_N'):
  pts=[o.GetStart()]+[pt(*a) for a in mid]+[o.GetEnd()]
  for i,(a,c) in enumerate(zip(pts,pts[1:])):
   z=k.PCB_TRACK(b);z.SetLayer(o.GetLayer());z.SetNet(o.GetNet());z.SetWidth(o.GetWidth());z.SetStart(a);z.SetEnd(c)
   z.SetUuid(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,'sw1-dividi/'+n+str(i)))))
   b.Add(z)
  b.Delete(o)
b.FindFootprintByReference("C485").Move(pt(400,0))
for o in list(b.GetTracks()):
 if o.GetLayer()!=6:continue
 for get,put in [(o.GetStart,o.SetStart),(o.GetEnd,o.SetEnd)]:
  a=tuple(i//1000 for i in get())
  m={'EXP_GPIO0':{(56200,10550):(55500,9550)},'EXP_GPIO1':{(55470,9600):(55340,9090)},'+3V3_IO':{(59200,10650):(59200,11200),(61600,10650):(61100,11200)}}.get(o.GetNetname(),{})
  if a in m:put(pt(*m[a]))
pts=[(55700,10190),(56700,10190),(57700,10690),(60900,10690)]
for i,(a,c) in enumerate(zip(pts,pts[1:])):
 z=k.PCB_TRACK(b);z.SetLayer(6);z.SetNet(v.GetNet());z.SetWidth(300000);z.SetStart(pt(*a));z.SetEnd(pt(*c))
 z.SetUuid(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,'sw1-corsia/'+str(i)))))
 b.Add(z)
b.BuildConnectivity()
def line(net,w,pts):
 for i,(a,c) in enumerate(zip(pts,pts[1:])):
  z=k.PCB_TRACK(b);z.SetLayer(0 if a==(65300,11100) else 6);z.SetNet(b.FindNet(net));z.SetWidth(w*1000);z.SetStart(pt(*a));z.SetEnd(pt(*c))
  z.SetUuid(k.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,'giro/'+str(a)+str(c)))))
  b.Add(z)
for o in list(b.GetTracks()):
 if o.GetNetname()!='+3V3_IO' or o.GetLayer()!=6:continue
 a=tuple(i//1000 for i in o.GetStart())
 for get,put in [(o.GetStart,o.SetStart),(o.GetEnd,o.SetEnd)]:
  q=tuple(i//1000 for i in get())
  m={(61800,10800):(61800,11300),(62000,11050):(62000,11400),(62180,11280):(62500,11450),(62970,11630):(62970,11630)}
  if q in m:put(pt(*m[q]))
 if a in [(61100,11200),(61800,7200)]:b.Delete(o)
line('+3V3_IO',200,[(61100,11200),(61800,11300)])
line('+3V3_IO',200,[(61800,9650),(65900,7550)])
line('+3V3_IO',500,[(61800,7200),(61800,9650),(65700,9650),(66500,10500),(66500,11400),(65700,11900),(65100,11900),(64400,11350),(62970,11630)])
line('PMIC_SW1',300,[(60900,10690),(61300,10690),(62000,10450),(64400,10400),(65300,11100)])
u=k.PCB_VIA(b)
u.SetPosition(pt(65300,11100));u.SetWidth(450000);u.SetDrill(200000);u.SetLayerPair(k.F_Cu,k.B_Cu);u.SetNet(v.GetNet());u.SetUuid(k.KIID('abcde003-1234-4556-8789-012345678905'));b.Add(u)

line('PMIC_SW1',300,[(65300,11100),(65000,12100)])
for o in b.GetTracks():
 if o.GetNetname()=='+1V1_LPDDR4' and o.GetLayer()==8:
  for get,put in [(o.GetStart,o.SetStart),(o.GetEnd,o.SetEnd)]:
   x,y=get()
   if 63800000<x<66000000 and 11000000<y<12000000:put(k.VECTOR2I(x,int(y-min(1750000,(x-63800000)*1.32))))
for o in list(b.GetTracks()):
 if uid(o).startswith("e2c20c7b"):
  z=k.PCB_TRACK(b);z.SetLayer(8);z.SetWidth(o.GetWidth());z.SetNet(o.GetNet());z.SetEnd(o.GetEnd());z.SetStart(pt(64160,11367));o.SetEnd(z.GetStart());z.SetUuid(k.KIID("abcde003-1234-4556-8789-012345678906"));b.Add(z)
b.BuildConnectivity()
k.ZONE_FILLER(b).Fill(b.Zones())
assert k.SaveBoard(str(out/NAME),b)
